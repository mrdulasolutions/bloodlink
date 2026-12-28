"""One bounded, read-only adapter operation per process."""

import asyncio
import json
import os
import sys

from bleak import BleakScanner
from bleak.exc import BleakError

import mentra


async def run(action):
    if action not in ("devices", "mentra", "status", "inspect"):
        raise ValueError("Unsupported operation")
    target = os.getenv("BLOODLINK_MENTRA", "")
    glasses = [
        d
        for d in await BleakScanner.discover(timeout=6)
        if mentra.match(d.name) and (not target or target.lower() == d.address.lower())
    ]
    if action == "devices":
        return {"mentra_ble": [{"name": d.name, "address": d.address} for d in glasses]}
    if len(glasses) != 1:
        raise ValueError(
            f"Expected one advertising Mentra Live, found {len(glasses)}. Check power or set BLOODLINK_MENTRA to a BLE address."
        )
    device = glasses[0]
    return {
        "device": device.name,
        "address": device.address,
        "transport": "BLE",
        **await mentra.probe(device, action),
    }


if __name__ == "__main__":
    try:
        print(json.dumps(asyncio.run(run(sys.argv[1]))))
    except (BleakError, OSError, ValueError, RuntimeError) as exc:
        print("Error:", type(exc).__name__, str(exc))
