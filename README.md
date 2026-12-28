# BloodLink

Connect Mentra Live glasses directly to a Linux computer and give your coding agent a way to check the hardware. BloodLink uses Bluetooth LE to read the glasses without a phone, vendor cloud or API key.

[![Checks](https://github.com/mrdulasolutions/bloodlink/actions/workflows/checks.yml/badge.svg)](https://github.com/mrdulasolutions/bloodlink/actions/workflows/checks.yml)
**0.2 preview** · [Quickstart](#quickstart) · [Agent setup](#agent-setup) · [SDK](https://github.com/mrdulasolutions/bloodlink-sdk) · [Registry](https://github.com/mrdulasolutions/bloodlink-registry) · [Contribute](CONTRIBUTING.md)

```console
$ ./bloodlink mentra
{"device":"Mentra_Live_DEMO","address":"AA:BB:CC:DD:EE:FF","transport":"BLE","battery_percent":96,"millivolts":4352}
```

Example response with synthetic identifiers. **One checkout includes the runtime, SDK tools, and a pinned registry snapshot.** You can explore the catalog and write an adapter without owning glasses.

## Quickstart

Use Linux, Git, Make, [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26), Clang 16+ and [uv](https://docs.astral.sh/uv/). Setup provisions Python 3.13 and synchronizes the project virtual environment. The first build needs network access for dependencies.

```sh
git clone https://github.com/mrdulasolutions/bloodlink.git
cd bloodlink
make setup
make test
./bloodlink doctor
./bloodlink search mentra
```

Expect a manifest named `mentra-live`. A successful search confirms the local catalog works. To run the offline SDK example, jump to [Build an adapter](#build-an-adapter). Run commands from the project root.

### Connect your glasses

Enable Bluetooth and start BlueZ. Power on your Mentra Live and disconnect competing apps. Run `./bloodlink devices`, then replace the sample address below with your own.

```sh
./bloodlink approve AA:BB:CC:DD:EE:FF
./bloodlink mentra
./bloodlink status
./bloodlink loop
./bloodlink workflow
```

The grant lasts one hour and is shared by clients of this checkout. Use `./bloodlink permissions` to see it and `./bloodlink revoke` to end it early. Each read disconnects when complete. Use one BLE client at a time.

| Capability | Evidence in this preview |
|---|---|
| Discovery and service inventory | Tested on Mentra Live over Linux BlueZ |
| Battery percentage and voltage | Read directly from the glasses |
| Readiness and charging | Read from heartbeat replies. A missing charge bit returns `null` |
| Button events | [Decoder tested with synthetic events](examples/mentra-events). Live monitoring is unavailable |
| Camera, video, microphone, volume, Wi-Fi, LED and firmware | [Research notes](catalog/mentra-research.json) only |

### What the loop does

```mermaid
flowchart LR
    A[Approved glasses] --> B[Inspect BLE services]
    B --> C[Verify two reads]
    C --> D[Save profile]
    D --> E[Plan next task]
    E --> F[Agent edits draft]
    F --> G[Offline tests and review]
    G --> E
```

`loop` retries one incomplete inspection, saves a snapshot, prepares a private SDK workspace and seeds it with findings from the [pinned Mentra SDK](https://github.com/mrdulasolutions/Mentra-MAC-OS-SDK/blob/eced3f2b8f0d566c4d3b8293e1e45501020cf51d/Sources/MentraBluetoothSDK/sgcs/MentraLive.swift). Its `passed` field covers the two telemetry checks. A coding agent supplies further research, edits and test execution. Draft code requires review and integration before it can run against a device.

## Agent setup

From the checkout, run `realpath bloodlink-mcp`. Use its output as the command in your client's stdio MCP settings. Clients supporting project configurations can also use [the included configuration](.mcp.json) when launched here.

```json
{
  "mcpServers": {
    "bloodlink": { "command": "/absolute/path/to/bloodlink/bloodlink-mcp" }
  }
}
```

Allow 150 seconds per tool call. The server exposes one tool named `bloodlink`. Try `{"action":"registry"}` without hardware. After local approval, try this prompt.

> Call BloodLink with action loop. Summarize the two live readings, list unverified capabilities separately, and explain the next development task. Leave device permissions unchanged.

The MCP tool exposes the ten actions in the first four rows below. All other commands are local CLI operations.

## Command guide

| Commands after `./bloodlink` | Purpose |
|---|---|
| `devices` · `permissions` · `registry` | Scan, check the grant or list locally installed manifests |
| `mentra` · `status` | Read battery or readiness |
| `inspect` · `profile` | Collect a fresh inventory or read the approved device's last snapshot |
| `verify` · `loop` · `workflow` | Check both readings once, run the cycle or replan offline |
| `approve ADDRESS` · `revoke` | Manage the shared local grant |
| `doctor` · `--version` · `--help` | Check tools, build version and available commands |
| `sdk --help` · `registry --help` | Explore development tools and low-level catalog operations |
| `search TERM` · `install ID` · `update` | Search, import metadata or refresh the pinned catalog |
| `publish FILE` · `publish FILE --submit` | Preview a manifest or explicitly open a GitHub pull request |
| `mcp` | Run the stdio server |

## Build an adapter

```sh
./bloodlink sdk scaffold demo-sensor --transport ble
.venv/bin/python -m unittest discover -s .local/sdk/demo-sensor
./bloodlink publish .local/sdk/demo-sensor/manifest.json
```

The last command previews the public fields locally. A scaffold is a draft, so keep it private until its actions are implemented and tested. Follow [the agent workflow](WORKFLOW.md) or use the [standalone SDK](https://github.com/mrdulasolutions/bloodlink-sdk) with Python alone.

## Use the community registry

```sh
./bloodlink update
./bloodlink search mentra
./bloodlink install mentra-live
./bloodlink registry show mentra-live
```

The built-in entry is already installed. Updates verify the [reviewed snapshot](https://github.com/mrdulasolutions/bloodlink-registry/tree/2a37114a0b0d5c1a35c230547b9d45a84af078db/catalog) and refresh metadata. To select a different trusted revision use both pins as described in [REGISTRY.md](REGISTRY.md). Importing a record never downloads executable drivers. See the [latest registry and PR checklist](https://github.com/mrdulasolutions/bloodlink-registry).

## Troubleshooting

| Symptom | First check |
|---|---|
| Blood rejects the package or compiler | Compare `blood --version` with 0.0.26 and check `clang --version` |
| No devices found | Check `bluetoothctl show` for powered hardware. Close other glasses apps and scan again |
| Permission expired or address changed | Scan again and approve the current address locally |
| BLE busy | Wait for the previous operation to finish, then use `verify` |
| Cached readings look old | Check `observed_at` and run `inspect` for fresh data |
| Catalog hash mismatch | Keep the last known-good snapshot and confirm both pins with the maintainer |

Use `make live` only with an approved device. The regular test suite needs no Bluetooth hardware. See [security and privacy](SECURITY.md) before sharing logs. The runtime is written in Blood. Python handles BlueZ through Bleak, adapter development and registry operations.
