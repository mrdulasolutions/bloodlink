# Command reference

Use these commands after `./bloodlink`. CLI results use stdout. A rejected action returns a nonzero exit code. The MCP tool takes string arguments named `action`, `target`, `capability`, `input` and `expected`. Only `action` is required by the schema. Each operation checks its own inputs.

| CLI and MCP action | Purpose |
|---|---|
| `demo` | Verify the synthetic temperature example |
| `devices` | Enumerate Linux USB devices and scan supported BLE devices |
| `registry` | List locally callable adapters |
| `capabilities TARGET` | Read the declared operations |
| `inspect TARGET` | Inspect a physical selector or describe an adapter |
| `invoke TARGET ACTION [INPUT]` | Run one operation |
| `verify TARGET ACTION INPUT EXPECTED` | Compare the exact resulting string. Use an explicit expected value for a virtual check |
| `loop TARGET [ACTION INPUT EXPECTED]` | Collect an observation and return the next task |
| `profile TARGET` | Read the last saved observation for this target |
| `workflow TARGET` | Ask for the next development task offline |
| `permissions` | Check the shared grant and Unix expiry time |

Hardware actions can default to the approved selector. With an installed USB field adapter pass the selector in `input`. These field reads are transient. Inspect the physical selector to save a profile. Use `mentra` and `status` only as compatibility shortcuts for an approved pair of glasses.

## Local commands

| Command | Effect |
|---|---|
| `approve SELECTOR`, `revoke` | Replace or end the one-hour grant |
| `doctor`, `--version`, `--help` | Inspect the runtime |
| `mcp` | Serve stdio requests. The wrapper sets the workspace directory |
| `sdk --help` | Show scaffold, validation, fixture, source and attestation commands |
| `registry --help` | Show local registry operations and [index tools](../REGISTRY.md) |
| `search [TERM]`, `install ID` | Search the active snapshot or install an indexed record |
| `install FILE.json [SHA256]` | Import a reviewed manifest under a new immutable ID |
| `update [REVISION SHA256]` | Verify and activate a registry checkout with Git. Use both full pins for another reviewed snapshot |
| `publish FILE [--submit]` | Preview locally or submit a new record via Git and gh |

## Troubleshooting

- **No BLE peers** — verify the controller is on with `bluetoothctl show` and check the [driver requirements](mentra.md).
- **USB selector missing** — check the current port in `devices` and reapprove if it changed.
- **Unknown adapter** — compare `search` with `registry`. A search hit still requires installation.
- **Catalog mismatch** — check trusted pins. Never replace pins simply to suppress a warning.
- **Draft already exists** — use `sdk plan ID` to resume or choose a new ID.
- **Compiler errors** — use Blood 0.0.26 and start in a clean checkout. Older 0.2 manifests and grants are incompatible.
