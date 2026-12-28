"""Local-only SDK and registry commands for BloodLink."""

import argparse
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import registry as reg
import workflow

ROOT = Path(__file__).resolve().parent
REPO = "mrdulasolutions/bloodlink-registry"
URL = f"https://github.com/{REPO}.git"
PIN = "54622ac8928875e7ff27bbc35c399e7eceb185e36e42cedcb1d3552f4f86ff74"
REV = "2a37114a0b0d5c1a35c230547b9d45a84af078db"
CACHE = ROOT / ".local" / "snapshots"


def run(*cmd, cwd=None):
    r = subprocess.run(
        cmd,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        text=True,
        capture_output=True,
        check=False,
        timeout=45,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GH_PROMPT_DISABLED": "1"},
    )
    if r.returncode:
        raise ValueError(f"{cmd[0]} {cmd[1]} failed: {r.stderr.strip()[:500]}")
    return r.stdout.strip()


def snapshot():
    selector = CACHE / "current"
    if not selector.exists():
        return ROOT / "snapshot", PIN
    pin = selector.read_text().strip()
    if not re.fullmatch("[a-f0-9]{64}", pin):
        raise ValueError("Invalid local catalog selection")
    return CACHE / pin, pin


def update(revision, digest):
    if not re.fullmatch("[a-f0-9]{40}", revision) or not re.fullmatch(
        "[a-f0-9]{64}", digest
    ):
        raise ValueError("Use a full Git commit and index SHA-256")
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as temp:
        work = Path(temp)
        run("git", "clone", "--quiet", "--no-checkout", URL, str(work / "source"))
        run(
            "git",
            "restore",
            "--source",
            revision,
            "--worktree",
            "--",
            "catalog",
            cwd=work / "source",
        )
        catalog = work / "source" / "catalog"
        if catalog.is_symlink():
            raise ValueError("Invalid catalog directory")
        rows = reg.search(catalog, digest)
        target = CACHE / digest
        if not target.exists():
            stage = work / "verified"
            stage.mkdir()
            for key in ["index", *(r["id"] for r in rows)]:
                shutil.copyfile(catalog / f"{key}.json", stage / f"{key}.json")
            stage.rename(target)
        reg.search(target, digest)
        (work / "current").write_text(digest)
        os.replace(work / "current", CACHE / "current")
    return {"revision": revision, "sha256": digest, "count": len(rows)}


def publish(file, submit):
    raw = reg._read(file)
    entry = reg.validate(reg._parse(raw))
    key = entry["id"]
    if key == "index" or key in reg.BUILTINS:
        raise ValueError("Reserved or built-in adapter ID")
    preview = {
        "repository": REPO,
        "manifest": entry,
        "sha256": reg._sha(raw),
        "submitted": False,
    }
    if not submit:
        return preview
    user = run("gh", "api", "user", "--jq", ".login")
    branch = f"adapter/{key}-{secrets.token_hex(4)}"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        run("git", "clone", "--depth=1", "--branch", "main", URL, tmp)
        cat = path / "catalog"
        if cat.is_symlink():
            raise ValueError("Invalid catalog")
        index = cat / "index.json"
        entries = reg._index(cat, reg._sha(reg._read(index, limit=reg.INDEX_LIMIT)))
        if key in entries or len(entries) >= reg.MAX_ADAPTERS:
            raise ValueError("Adapter already exists or catalog is full")
        run("git", "switch", "-c", branch, cwd=path)
        reg._write_new(cat / f"{key}.json", raw)
        entries[key] = preview["sha256"]
        index.write_bytes(json.dumps(entries, sort_keys=True).encode())
        reg.search(cat, reg._sha(index.read_bytes()))
        run("git", "add", "--", "catalog/index.json", f"catalog/{key}.json", cwd=path)
        title = f"Register {key} {entry['version']}"
        run("git", "commit", "-m", title, cwd=path)
        if user.lower() != REPO.split("/")[0]:
            run("gh", "repo", "fork", REPO, "--clone=false", "--remote=false", cwd=path)
        run(
            "git",
            "push",
            f"https://github.com/{user}/bloodlink-registry.git",
            f"HEAD:refs/heads/{branch}",
            cwd=path,
        )
        link = run(
            "gh",
            "pr",
            "create",
            "--repo",
            REPO,
            "--base",
            "main",
            "--head",
            f"{user}:{branch}",
            "--title",
            title,
            "--body",
            f"Manifest only. SHA-256 {preview['sha256']}. Review compatibility, evidence and permissions before merging.",
            cwd=path,
        )
        return {**preview, "submitted": True, "pull_request": link}


def main():
    cmd = sys.argv.pop(1)
    # Respect the low-level directory + digest syntax as well as the shortcuts.
    if cmd == "registry" and len(sys.argv) > 1:
        sub = sys.argv[1]
        if sub in ("publish", "update") or (
            sub in ("search", "install")
            and len(sys.argv) <= 3
            and not any(arg.startswith("-") for arg in sys.argv[2:])
        ):
            cmd = sys.argv.pop(1)
    sys.argv[0] = f"bloodlink {cmd}"
    if cmd == "sdk":
        return workflow.main()
    if cmd == "registry":
        if len(sys.argv) == 1:
            sys.argv.append("list")
        return reg.main()
    descriptions = {
        "search": "Search the active pinned metadata snapshot offline.",
        "install": "Install metadata by ID without loading code.",
        "update": "Refresh the reviewed catalog from GitHub. Supply both pins to select another revision.",
        "publish": "Preview a public manifest. --submit pushes a new branch and opens a GitHub PR. Requires gh and Git credentials.",
        "doctor": "Inspect the local environment without connecting to a device.",
    }
    parser = argparse.ArgumentParser(description=descriptions[cmd])
    if cmd == "search":
        parser.add_argument("term", nargs="?", default="")
    if cmd == "install":
        parser.add_argument("id")
    if cmd == "update":
        parser.add_argument("--revision")
        parser.add_argument("--sha256")
    if cmd == "publish":
        parser.add_argument("file", type=Path)
        parser.add_argument("--submit", action="store_true")
    args = parser.parse_args()
    if cmd == "publish":
        result = publish(args.file, args.submit)
    elif cmd == "update":
        if bool(args.revision) != bool(args.sha256):
            parser.error("--revision and --sha256 must be supplied together")
        result = update(args.revision or REV, args.sha256 or PIN)
    else:
        catalog, pin = snapshot()
        if cmd == "search":
            result = reg.search(catalog, pin, args.term)
        if cmd == "install":
            if args.id in reg.BUILTINS:
                result = reg.get_adapter(args.id)
            else:
                result = reg.import_entry(catalog, args.id, pin)
        if cmd == "doctor":
            from importlib.metadata import version

            result = {
                "python": sys.version.split()[0],
                "bleak": version("bleak"),
                "catalog_sha256": pin,
                "manifests": len(reg.search(catalog, pin)),
                "bluetooth_controllers": len(
                    list(Path("/sys/class/bluetooth").glob("hci*"))
                ),
                "tools": {
                    name: bool(shutil.which(name))
                    for name in ("blood", "git", "gh", "bluetoothctl")
                },
            }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        sys.exit(f"Error: {exc}")
