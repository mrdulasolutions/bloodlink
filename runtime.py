"""Policy and verification boundary for the Blood CLI and agent server."""

import asyncio
import fcntl
import json
import os
import re
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

import adapter
import registry

STATE = Path(__file__).resolve().parent / ".local"
READS = ("inspect", "mentra", "status")


def now():
    return datetime.now(UTC).isoformat()


def load(key):
    path = STATE / f"{key}.json"
    return json.loads(path.read_text()) if path.exists() else {}


def save(key, value):
    with tempfile.NamedTemporaryFile(mode="w", dir=STATE, delete=False) as f:
        json.dump(value, f, allow_nan=False)
    os.replace(f.name, STATE / f"{key}.json")


def permissions():
    grant = load("grant")
    if grant.get("expires", 0) <= time.time():
        return {"active": False}
    return {"active": True, **grant}


def require():
    grant = permissions()
    if not grant["active"]:
        raise PermissionError(
            "Run ./bloodlink approve ADDRESS locally for 1 hour of Mentra telemetry"
        )
    return grant["address"]


def verdict(action, reading):
    if action == "mentra":
        pct = reading.get("battery_percent")
        mv = reading.get("millivolts")
        return (
            type(pct) is int and 0 <= pct <= 100 and type(mv) is int and 0 < mv < 6000
        )
    if action == "status":
        return (
            type(reading.get("ready")) is bool
            and "charging" in reading
            and type(reading["charging"]) in (bool, type(None))
        )
    return False


def evaluate(profile):
    caps = {c["action"]: c for c in profile["capabilities"] if c["action"]}
    results = {}
    for name in ("mentra", "status"):
        c = caps.get(name, {})
        reading = c.get("evidence", {})
        passed = c.get("state") == "verified" and verdict(name, reading)
        results[name] = {
            "passed": passed,
            "checked_at": now(),
            "detail": json.dumps(reading)
            if passed
            else c.get("error", "Missing or invalid measurement"),
        }
    return results


async def read(action, address):
    if require() != address or action not in READS:
        raise PermissionError("Device grant changed")
    os.environ["BLOODLINK_MENTRA"] = address
    data = await adapter.run(action)
    if data["address"].upper() != address or require() != address:
        raise PermissionError("Device grant changed or mismatched")
    return data


def prepare(profile):
    """Seed an isolated development workspace with curated SDK citations once."""
    import workflow

    slug = "mentra-live"
    root = STATE / "sdk"
    path = workflow.workspace(root, slug)
    if not path.exists():
        workflow.scaffold(slug, root=root)
    research = json.loads(
        Path(__file__).with_name("catalog").joinpath("mentra-research.json").read_text()
    )
    existing = workflow.notes(path)
    for item in profile["capabilities"]:
        key = item["id"]
        if key in research and key not in existing:
            row = research[key]
            workflow.record(slug, key, row["source"], row["finding"], root=root)


async def operate(action):
    if action == "devices":
        return await adapter.run("devices")
    address = require()
    if action in ("mentra", "status"):
        result = await read(action, address)
        if not verdict(action, result):
            raise ValueError("Invalid adapter result")
        return result
    if action not in ("inspect", "verify", "loop"):
        raise ValueError("Unknown action")
    manifest = registry.get_adapter("mentra-live")
    if manifest["origin"] != "builtin" or not set(READS).issubset(manifest["actions"]):
        raise ValueError("Incompatible manifest")
    attempts = []
    for _ in range(2 if action == "loop" else 1):
        try:
            profile = await read("inspect", address)
        except (TimeoutError, OSError, adapter.BleakError) as exc:
            if isinstance(exc, PermissionError) or action != "loop" or attempts:
                raise
            attempts.append({"error": type(exc).__name__})
            await asyncio.sleep(1)
            continue
        results = evaluate(profile)
        attempts.append(results)
        passed = all(row["passed"] for row in results.values())
        report = {
            "passed": passed,
            "results": results,
            "attempts": attempts,
            "manifest_sha256": manifest["sha256"],
        }
        save("snapshot", {"profile": profile, "report": report})
        if passed:
            break
    if action == "inspect":
        return profile
    if action == "loop":
        import workflow

        prepare(profile)
        report["workflow"] = workflow.plan(profile, results, root=STATE / "sdk")
    return report


def dispatch(action, arg=None):
    STATE.mkdir(mode=0o700, exist_ok=True)
    if action == "approve":
        if not re.fullmatch(
            r"(?:[\da-fA-F]{2}:){5}[\da-fA-F]{2}", arg or "", flags=re.ASCII
        ):
            raise ValueError("Supply the exact Bluetooth address shown by devices")
        save(
            "grant",
            {
                "address": arg.upper(),
                "expires": int(time.time()) + 3600,
                "actions": list(READS),
            },
        )
        return permissions()
    if action == "revoke":
        save("grant", {})
        return permissions()
    if action == "permissions":
        return permissions()
    if action == "registry":
        return registry.list_adapters()
    if action in ("workflow", "profile"):
        import workflow

        snapshot = load("snapshot")
        profile = snapshot.get("profile")
        if profile and profile["address"].upper() != permissions().get("address"):
            profile = None
        if action == "profile":
            if not profile:
                raise ValueError(
                    "No current grant with matching saved profile. Run inspect first."
                )
            return profile
        return workflow.plan(
            profile,
            snapshot["report"]["results"] if profile else {},
            root=STATE / "sdk",
        )
    with (STATE / "ble.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("BLE busy; retry after current call") from exc
        return asyncio.run(operate(action))


if __name__ == "__main__":
    try:
        value = dispatch(*sys.argv[1:])
        print(json.dumps(value, allow_nan=False))
    except (
        ValueError,
        RuntimeError,
        OSError,
        adapter.BleakError,
        KeyError,
        ImportError,
    ) as exc:
        print("Error:", type(exc).__name__, str(exc))
