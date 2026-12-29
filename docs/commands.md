# Command reference

Use these commands after `./bloodlink`. CLI results use stdout. A rejected action returns a nonzero exit code. The MCP tool takes string arguments named `action`, `target`, `capability`, `input` and `expected`. Only `action` is required by the schema. Each operation checks its own inputs.

| CLI and MCP action | Purpose |
|---|---|
| `add "PUBLIC MODEL" [SELECTOR]` | Search GitHub using the public model and match approved connections or local devices. For MCP, set `target` to the public model and put the optional selector in `input` |
| `research "PUBLIC MODEL"` | Search GitHub without scanning hardware and return web searches for the agent |
| `discover [SELECTOR]` | Find local endpoints and candidate adapters without online research |
| `onboard SELECTOR [ID]` | Inspect the selected endpoint and optionally prepare an offline draft using the ID in `capability` |
| `draft ID MANIFEST_JSON FIXTURES_JSON` | Test and store a new local draft. Send `target`, `input` and `expected` over MCP |
| `connections` | List approved names, actions and expiry times without probing endpoints |
| `demo` | Verify the synthetic temperature example |
| `devices` | List serial ports and adapters. Linux also enumerates USB and scans for supported BLE devices |
| `registry` | List locally callable adapters |
| `capabilities TARGET` | Read the declared operations |
| `inspect TARGET` | Describe a named connection or adapter. A legacy physical selector triggers a live inspection |
| `invoke TARGET ACTION [INPUT]` | Run one operation |
| `verify TARGET ACTION INPUT EXPECTED` | Compare the exact resulting string. Use an explicit expected value for a virtual check |
| `loop TARGET [ACTION INPUT EXPECTED]` | Collect an observation and return the next task |
| `profile TARGET` | Read the last saved observation for this target |
| `workflow TARGET` | Ask for the next development task offline |
| `permissions` | Check the legacy single-selector grant and Unix expiry time |

See [named connections](connections.md) for supported endpoints, scope and wire formats. Supply an explicit capability for named hardware calls. Only `bridge.call` accepts an input string on those connections. Both `verify` and `loop` perform the operation again and can change device state.

Legacy hardware actions can default to the approved selector. With an installed USB field adapter pass the selector in `input`. These field reads are transient. Inspect the physical selector to save a profile. Use `mentra` and `status` only as compatibility shortcuts for an approved pair of glasses.

## Local commands

| Command | Effect |
|---|---|
| `connect NAME ADAPTER ENDPOINT [BAUD] [--only ID,ID]` | Grant selected capabilities on one endpoint for one hour |
| `revoke @NAME`, `revoke` | End one connection or all grants, including legacy access |
| `approve SELECTOR` | Replace the legacy USB or Mentra grant |
| `doctor`, `--version`, `--help` | Inspect the runtime |
| `mcp [@NAME ...]` | Serve stdio requests in the current workspace. Names restrict the server to those connections |
| `sdk --help` | Show scaffold, validation, fixture, source and attestation commands |
| `registry --help` | Show local registry operations and [index tools](../REGISTRY.md) |
| `search [TERM]`, `install ID` | Search the active snapshot or install an indexed record |
| `install FILE.json [SHA256]` | Import a reviewed manifest under a new immutable ID |
| `update [REVISION SHA256]` | Download and verify a catalog snapshot over HTTPS. Use both full pins for another reviewed snapshot |
| `publish FILE [--submit]` | Preview locally or submit a new record via GitHub HTTPS |

## Troubleshooting

- **No BLE peers** — verify the controller is powered on and check the [driver requirements](mentra.md).
- **USB selector missing** — check the current port in `devices` and reapprove if it changed.
- **Unknown adapter** — compare `search` with `registry`. A search hit still requires installation.
- **Catalog mismatch** — check trusted pins. Never replace pins simply to suppress a warning.
- **Draft already exists** — use `sdk plan ID` to resume or choose a new ID.
- **Compiler errors** — use Blood 0.0.26 and start in a clean checkout. Older 0.2 manifests and grants are incompatible.
