# Runtime architecture

One typed request crosses the CLI or MCP boundary. The CLI and trusted chat host can relay owner decisions. Publication stays behind a separate local owner command.

```mermaid
flowchart TD
  CLI --> Request
  MCP --> Request
  Request --> Investigation
  CLI --> Consent
  Consent --> Investigation
  Investigation --> Report
  Report --> Agent
  Agent --> Goal
  Goal --> Candidates
  Candidates --> Draft
  Observation --> Outcome
  Outcome --> Owner
  Owner --> Preview
  Preview -->|Explicit submission| RegistryPR
  Agent --> Proposal
  Proposal --> Review
  Review --> Permission
  Request --> Resolver
  Registry --> Resolver
  Resolver --> Evaluator
  Resolver --> Permission
  Permission --> Connections[Named connections]
  Connections --> Stream[Serial or TCP]
  Stream --> Observation
  Connections --> USB[Linux sysfs]
  Connections --> BLE[BlueZ or CoreBluetooth]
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
| [CLI](../main.blood) and [MCP](../mcp_server.blood) | Explicit agent action list. Owner commands stay local and scoped servers check each requested name |
| [Host session](../chat_session.blood) and [review](../chat_review.blood) | Negotiate optional forms, correlate responses with the initiating tool call and revalidate subjects before applying owner decisions |
| [Doctor](../doctor.blood) | Classify local failures and prepare offline checks and agent research without storing raw replies or granting access |
| [Investigation](../investigation.blood) and [inbox](../inbox.blood) | Pin the device and client, check permission, cache the inspection and queue owner decisions |
| [Goal planner](../goals.blood) | Match all required capabilities against installed and catalog definitions. Bind owner confirmation to fresh replies under active grants |
| [Outcome review](../goal_review.blood) and [package generator](../contribution.blood) | Check the goal token, reconstruct a public file list from the pinned definition and generated examples, and require a separate digest-bound owner submission |
| [Capability map](../capability_map.blood) | Combine declared operations, successful replies, owner restrictions and source-linked research without creating grants |
| [Core](../core.blood) | Resolve targets, check grants, route operations, label evidence and save per-target observations |
| [Connections](../connections.blood) | Bind local endpoints to a manifest digest, selected capabilities and a one-hour expiry |
| [Streams](../stream.blood) and [sessions](../protocol.blood) | Exchange bounded frames over a serial port or TCP socket |
| [Discovery](../discovery.blood) and [chat](../chat.blood) | Match public models, local endpoints and installed adapters |
| [Draft operations](../agent_drafts.blood) and [owner review](../access.blood) | Scope evidence to agent-created drafts and bind single-use requests to exact definitions and selected actions |
| [Desktop](../desktop/main.blood) and [activity](../activity.blood) | Manage grants and view local operation metadata |
| [Registry](../registry.blood) | Validate schema 2 records, verify snapshots and load definitions by ID |
| [SDK](../sdk.blood) | Run pure operations and fixture tests, retain research, invalidate stale attestations |
| [USB](../usb.blood) and [onboarding](../onboarding.blood) | Inventory approved descriptors and create model drafts from a reviewed template |
| [BLE](../ble.blood) with [BlueZ](../ble_bus.blood) or [CoreBluetooth](../mac_ble.blood) | Address selection, characteristic checks, fixed telemetry requests and bounded notification handling |
| [Distribution](../distribution.blood) | Fetch pinned manifests and submit reviewed contributions over HTTPS |

### What a successful call proves

A `computed` result is a pure transformation. A `fixture_passed` result matched caller-supplied expected output. A `device_read` came through a USB or BLE handler. A `transport_reply` holds a received line, stream or binary frame. A `bridge_reply` holds the value decoded from a bridge response. None establishes that a whole device or firmware release is compatible.

### Extension boundary

An adapter ID resolves a versioned list of capabilities. Each maps to one supported operation and value. An adapter can add new names and transformations without a recompile. A local owner can grant a fixed request or a named bridge call on serial or TCP. The [bridge contract](connections.md#bring-your-own-bridge) lets a separate driver implement its own protocol and input checks. Additional native transports and privileges require implementation and review of the Blood runtime. There is no arbitrary executable plugin loader.

The SDK and registry source files are vendored in the runtime for a single-checkout build. Keep them aligned with the standalone repositories when changing a shared contract. The engine uses the Blood standard library and the locked HTTP, TLS, MCP and JSON-RPC packages. Blood calls BlueZ through the system D-Bus using libsystemd.

### Native boundaries

The CLI and MCP server perform transport operations directly. The desktop app launches the local CLI. The [Blood acceptance harness](../tests/acceptance.blood) starts the compiled CLI and MCP server with an unusable executable search path. It verifies results with Blood JSON parsers. CI uses host tools to install the compiler, archive files and checksum the release.

Serial uses Blood bindings to POSIX termios and nonblocking file descriptors. TCP uses `std.sys.Net`. The Linux target includes the Bluetooth driver. The compiler removes BlueZ calls on macOS. The Linux driver binds the system bus and notification file descriptor operations declared in [package.blood](../package.blood). Keep these calls within the lifetime of their sd-bus connection and reply. A successful scan may include cached peers.

The CLI supplies the HTTP client and environment to the distribution module. The development MCP server uses HTTP for public model research. Only local CLI commands can publish or update the catalog. Blood 0.0.26 requires the HTTP package's declared Process capability during dependency resolution. The application calls the HTTP client directly. [Offline tests](../distribution_tests.blood) exercise catalog verification and a simulated GitHub contribution.
