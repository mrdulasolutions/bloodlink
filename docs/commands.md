# Command reference

Use these commands after `./bloodlink`. CLI results use stdout. A rejected action returns a nonzero exit code. The MCP tool takes string arguments named `action`, `target`, `capability`, `input` and `expected`. Only `action` is required by the schema. Each operation checks its own inputs.

| CLI and MCP action | Purpose |
|---|---|
| `add "PUBLIC MODEL" [SELECTOR]` | Search GitHub using the public model and match approved connections or local devices. For MCP, set `target` to the public model and put the optional selector in `input` |
| `add_offline "PUBLIC MODEL" [SELECTOR]` | Match local devices and prepare queries without contacting GitHub. Uses the same fields as `add` |
| `research "PUBLIC MODEL"` | Search GitHub without scanning hardware and return web searches for the agent |
| `doctor @NAME [CAPABILITY]` or `doctor ID` | [Diagnose](doctor.md) a granted operation or permitted inspection offline. Bare CLI `doctor` lists runtime information |
| `quick` (chat MCP only) | One host approval for one fixed action on an installed adapter. Supply adapter in `input`, one ID in `capability` and endpoint in `target` (optional for unique Mentra discovery). Serial uses 9600 baud. No saved alias, arbitrary input or external broadcast |
| `request_review` (chat MCP only) | Prompt the trusted host about the supplied pending ID, outcome, package preview or connection alias. The agent cannot supply a decision |
| `discover [SELECTOR]` | Find local endpoints and candidate adapters without online research |
| `onboard SELECTOR [ID]` | Inspect the selected endpoint and optionally prepare an offline draft using the ID in `capability` |
| `draft ID MANIFEST_JSON FIXTURES_JSON` | Test and store a new local draft. Send `target`, `input` and `expected` over MCP |
| `catalog_review ID` | Read one catalog candidate and its digest without installing it |
| `adapter_spec` | Get the manifest and fixture format, supported operations and steps for development MCP clients |
| `draft_test ID` | Rerun all fixtures on an unchanged agent draft |
| `draft_encode ID ACTION [INPUT]` | Preview the stream request in hex |
| `draft_record ID ACTION HTTPS_URL FINDING` | Record a source using `target`, `capability`, `input` and `expected` |
| `draft_attest ID ACTION SUMMARY` | Rerun fixtures and save the offline summary supplied in `input` |
| `investigate SELECTOR [ADAPTER]` | Queue an investigation. Send the selector in `target` and the optional compatible adapter ID in `input` |
| `probe ID` | Perform the approved inspection once, then return the cached result with current permissions |
| `report ID` | Read the investigation or active alias, current goal and next question. Owner commands use the investigation ID and `goal.token` |
| `goal ID "INTENT" IDS` | Record a [goal](goals.md) after inspection. Use `target` for the investigation ID or an active alias, `input` for the private summary and `capability` for the required IDs |
| `use_adapter ID ADAPTER` | Carry a goal to a new investigation on the same endpoint. Put the adapter ID in `input` |
| `use_bridge ID ADAPTER SELECTOR` | Carry a goal to a reviewed bridge. Put its separate local endpoint in `expected`. Requires fresh approval |
| `finding ID ACTION STATUS JSON` | Supply an unimplemented capability in `capability`, status in `input` and JSON with `detail` and `source` in `expected` |
| `request_access ID ADAPTER IDS [BAUD]` | Create a [pending owner request](onboarding.md#hand-off-to-the-owner). MCP uses `target`, `input`, `capability` (comma-separated IDs) and optional `expected` (baud) |
| `connections` | List approved names, actions and expiry times without probing endpoints |
| `demo` | Verify the synthetic temperature example |
| `devices` | List serial ports, supported BLE advertisements and adapters. Linux also enumerates USB |
| `registry` | List locally callable adapters |
| `capabilities TARGET` | Read the declared operations |
| `inspect TARGET` | Describe a named connection or adapter without contacting hardware |
| `invoke TARGET ACTION [INPUT]` | Run one operation |
| `verify TARGET ACTION INPUT EXPECTED` | Compare the exact resulting string. Use an explicit expected value for a virtual check |
| `loop TARGET [ACTION INPUT EXPECTED]` | Collect an observation and return the next task |
| `profile TARGET` | Read the last saved observation for this target |
| `workflow TARGET` | Ask for the next development task offline |
| `session @NAME STEPS_JSON` | Run a [bounded sequence](protocols.md) on one open serial or TCP connection. Send the array as a string in `input` over MCP |

See [named connections](connections.md) for supported endpoints, scope and wire formats. Supply an explicit capability for named hardware calls. Only `bridge.call` accepts an input string on those connections. Both `verify` and `loop` perform the operation again and can change device state.

Grant hardware operations with `allow` or `connect` first. Named development clients must supply a completed investigation ID for `request_access`. The local CLI and legacy bare MCP server also accept a device selector. The client passes a name such as `@glasses` as the target. Only `verify` and `loop` save full observations for `profile`.

## Local commands

| Command | Effect |
|---|---|
| `inbox` | List pending access requests and open investigations, including local endpoints and profile labels |
| `permit ID` | Approve a limited investigation only |
| `end ID` | Close the investigation and cancel its pending access requests. Existing grants remain until revoked or expired |
| `build_plan ID ACTION` | Ask the agent to research or plan a missing capability. No new permissions |
| `goal_result ID TOKEN works` | Confirm the outcome after every required action has returned a fresh reply |
| `goal_result ID TOKEN retry` | Discard the goal's validation and require fresh replies. Sends no commands |
| `package_preview ID TOKEN` | Inspect the proposed public files and digest locally |
| `package_decline ID TOKEN` | Decline the contribution and invalidate any prior preview |
| `package_submit ID SHA256 --submit` | Submit the previewed files and rebuilt catalog index for a public registry pull request |
| `review REQUEST_ID` | Inspect the endpoint, scope, full definition and offline evidence locally |
| `allow REQUEST_ID NAME [--only IDS]` | Consume a pending request, install the reviewed definition if required and grant the selected subset or all requested actions |
| `deny REQUEST_ID` | Discard a request without installing or granting |
| `connect NAME ADAPTER ENDPOINT [BAUD] [--only ID,ID]` | Grant selected capabilities on one endpoint for one hour |
| `revoke @NAME`, `revoke` | End one connection or all grants |
| `activity [@NAME]` | Show up to 100 recent successful operations with names and times. Payloads and addresses are omitted |
| `doctor`, `--version`, `--help` | Inspect the runtime |
| `mcp [--agent LABEL [--chat] \| @NAME ...]` | Use a distinct label for each development client or expose specific existing aliases to an operational client |
| `sdk --help` | Show scaffold, validation, fixture, source and attestation commands |
| `registry --help` | Show local registry operations and [index tools](../REGISTRY.md) |
| `search [TERM]`, `install ID` | Search the active snapshot or install an indexed record |
| `install FILE.json [SHA256]` | Import a reviewed manifest under a new ID. See [upgrades](../REGISTRY.md#upgrade-behavior) for a newer published version |
| `update [REVISION SHA256]` | Download and verify a catalog snapshot over HTTPS. Use both full pins for another reviewed snapshot |
| `publish FILE [--submit]` | Preview locally or submit a new record via GitHub HTTPS |

## Troubleshooting

- **No BLE peers** — verify the controller is powered on and check the [driver requirements](mentra.md).
- **USB selector missing** — check the current port in `devices` and reapprove if it changed.
- **Unknown adapter** — compare `search` with `registry`. A search hit still requires installation.
- **Catalog mismatch** — check trusted pins. Never replace pins simply to suppress a warning.
- **Draft already exists** — use `sdk plan ID` to resume or choose a new ID.
- **Compiler errors** — use Blood 0.0.26 and start in a clean checkout. Older 0.2 manifests and grants are incompatible.
