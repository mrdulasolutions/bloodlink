# Runtime architecture

One typed request crosses the CLI or MCP boundary. The local CLI additionally owns approval, installation, development and publication.

```mermaid
flowchart TD
  CLI --> Request
  MCP --> Request
  Request --> Resolver
  Registry --> Resolver
  Resolver --> Evaluator
  Resolver --> Permission
  Permission --> USB[Linux sysfs]
  Permission --> BLE[BlueZ]
  USB --> Observation
  BLE --> Observation
  Evaluator --> Observation
  Observation --> Planner
  Planner --> Agent
  Agent --> Draft
  Draft --> Fixtures
  Fixtures --> Review
  Review --> Registry
```

| Module | Contract |
|---|---|
| [CLI](../main.blood) and [MCP](../mcp_server.blood) | Explicit agent action list. Tool arguments cannot become executable command lines |
| [Core](../core.blood) | Resolve targets, check grants, route operations, label evidence and save per-target observations |
| [Registry](../registry.blood) | Validate schema 2 records, verify snapshots and load definitions by ID |
| [SDK](../sdk.blood) | Run pure operations and fixture tests, retain research, invalidate stale attestations |
| [USB](../usb.blood) and [onboarding](../onboarding.blood) | Inventory approved descriptors and create model drafts from a reviewed template |
| [BLE](../ble.blood) and [system bus](../ble_bus.blood) | Address selection, characteristic checks, fixed telemetry requests and bounded notification handling |
| [Distribution](../distribution.blood) | Fetch pinned manifests and submit reviewed contributions over HTTPS |

### What a successful call proves

A `computed` result is a pure transformation. A `fixture_passed` result matched caller-supplied expected output. A `device_read` result came through a hardware handler. None establishes that a whole device or firmware release is compatible.

### Extension boundary

An adapter ID resolves a versioned list of capabilities. Each maps to one supported operation and value. An adapter can add new names and transformations without a recompile. Adding a new transport, a write operation or a privilege requires implementation and review of the Blood runtime. There is no arbitrary executable plugin loader.

The SDK and registry source files are vendored in the runtime for a single-checkout build. Keep them aligned with the standalone repositories when changing a shared contract. The engine uses the Blood standard library and the locked HTTP, TLS, MCP and JSON-RPC packages. Blood calls BlueZ through the system D-Bus using libsystemd.

### Native boundaries

The runtime launches no child processes. The [Blood acceptance harness](../tests/acceptance.blood) starts the compiled CLI and MCP server with an unusable executable search path. It verifies results with Blood JSON parsers. CI uses host tools to install the compiler, archive files and checksum the release.

The Bluetooth driver targets Linux x86-64. It binds the system bus and notification file descriptor operations declared in [package.blood](../package.blood). Keep these calls within the lifetime of their sd-bus connection and reply. A successful scan may include cached peers.

The CLI supplies the HTTP client and environment to the distribution module. The MCP server receives neither. Blood 0.0.26 requires the HTTP package's declared Process capability during dependency resolution. The application calls the HTTP client directly. [Offline tests](../distribution_tests.blood) exercise catalog verification and a simulated GitHub contribution.
