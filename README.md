# BloodLink 0.2

Linux development preview for Mentra Live. A Blood CLI and stdio MCP server use a local Python adapter with Bleak and BlueZ. The glasses connect directly over Bluetooth. The runtime needs no iPhone, API key or cloud service. A coding agent with search and editing tools does the research and development.

## First run

Use Blood 0.0.26, uv, Make and a running BlueZ service. Run from the project directory. Power on the glasses and disconnect competing apps.

```sh
make setup
make test
./bloodlink devices
```

Use the Bluetooth address shown for your own glasses. The grant lasts one hour. Run the following with the placeholder replaced.

```sh
./bloodlink approve AA:BB:CC:DD:EE:FF
./bloodlink loop
./bloodlink workflow
```

The loop selects the approved address, checks the built-in manifest, inventories GATT services and characteristics, and evaluates battery and readiness responses. It retries one incomplete inspection, saves a local snapshot, creates an offline SDK workspace if missing and seeds it with pinned source findings. It returns a plan to the calling agent. A successful check means the two telemetry reads passed. It says nothing about features still in the queue.

| Command | Purpose |
|---|---|
| devices | Scan for supported Mentra advertisements for six seconds |
| permissions, revoke | Inspect or clear this project's shared grant |
| mentra, status | Request battery and voltage, or boot readiness and charging state |
| inspect, profile | Fresh live inventory, or last saved inventory for this address |
| verify | Make one fresh inspection and validate both replies |
| loop, workflow | Run the complete cycle, or replan offline from a saved snapshot |
| registry | List built-in and installed manifest metadata |
| mcp | Serve newline-delimited MCP on stdio |

A null charging value means the firmware omitted the bit. Each call releases the BLE connection. Use one client at a time. Run `make live` with the grant active for an end-to-end MCP test. Use `./bloodlink revoke` when finished.

## Agent development

Launch the absolute path to `bloodlink-mcp` as a stdio MCP server. A project .mcp.json is included for clients launched here. Allow 150 seconds per tool call. The tool is named bloodlink. Its argument is an object such as `{"action":"loop"}`. Local approve and revoke commands are excluded from MCP.

Follow [the workflow](WORKFLOW.md) to implement the next task. Use [the tested offline button decoder](examples/mentra-events) as a reference. The runtime never loads drafts or runs downloaded code. [Registry instructions](REGISTRY.md) cover export, pinned index search and local import. The [SDK](https://github.com/mrdulasolutions/bloodlink-sdk/tree/1019175cce7c08abe7517f0fb310afe2da3e6575) and [community catalog](https://github.com/mrdulasolutions/bloodlink-registry/tree/2a37114a0b0d5c1a35c230547b9d45a84af078db) are published separately. This checkout bundles the matching SDK and Mentra driver so it works offline. Contributions go through GitHub pull requests.

## Search the published catalog

Run from this checkout to search the exact snapshot reviewed for this preview. The built-in Mentra record is already installed.

```sh
folder=$(mktemp -d)
git clone https://github.com/mrdulasolutions/bloodlink-registry.git "$folder"
git -C "$folder" checkout --detach 2a37114a0b0d5c1a35c230547b9d45a84af078db
python3 registry.py search "$folder/catalog" --sha256 54622ac8928875e7ff27bbc35c399e7eceb185e36e42cedcb1d3552f4f86ff74 --query mentra
```

## Boundaries

Only the Mentra Live handler ships with live hardware access. Capability descriptions for other functions are based on the [pinned SDK](https://github.com/mrdulasolutions/Mentra-MAC-OS-SDK/blob/eced3f2b8f0d566c4d3b8293e1e45501020cf51d/Sources/MentraBluetoothSDK/sgcs/MentraLive.swift). They remain unverified until a reviewed implementation passes a live check. There is no camera, audio, firmware or settings control in this release.

Use a trusted checkout. The grant controls calls through the MCP interface and CLI. Programs with the same OS user privileges can change local files or bypass the CLI. BLE addresses do not authenticate hardware. Discovery and MCP responses can include Bluetooth identifiers. Agents may send these to their provider. Snapshots, the current grant, research and drafts persist in .local, which is excluded from Git. Revocation blocks future reads and cached profile access through the runtime. It does not delete files or interrupt an already transmitted request.
