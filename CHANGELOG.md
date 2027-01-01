# Changelog

## 0.9.0

- Bundle the public Mentra Live media 1.0.0 package, fixtures and a pinned registry snapshot. Replay the reference actions with `sdk test-file`.
- Decode glasses LC3 in the Mac runtime and save a private PCM WAV. Use the pinned static library setup before building on macOS.
- Return approved JPEG, AVIF and WAV content via MCP `observe`. Receive encrypted SRT locally with optional FFmpeg, validate both tracks and return selected frames and audio after stopping. Test with `media_demo` and `./bloodlink media-test`.
- Add a separately granted, one-use RTMPS broadcast with a trusted destination form, a stop deadline and matching device status checks. Receiver delivery and live shutdown still require physical verification.

## 0.8.0 preview

- Review inspections, choose individual permissions, confirm outcomes and revoke access in chat with a trusted MCP host. Clients without form support leave requests pending.
- Diagnose failed calls with `doctor`. Investigate public documentation and reproduce failures offline before requesting another live operation.
- Add an experimental macOS Mentra Live driver for one photo and up to five seconds of microphone input per approved action. The driver negotiates Bluetooth file transport, checks packet integrity and keeps private samples separate from the public catalog.
- Verify JPEG delivery over L2CAP and bounded microphone input on physical glasses. Test GATT fallback, malformed packets, approval expiry, cancellation and revocation with offline fixtures.

## 0.7.0 preview

- Ask what the user wants to accomplish. Keep each goal private and resolve the required actions against the current adapter, installed packages and the local registry.
- Carry a goal into a fresh adapter or bridge investigation. Review intent and command effects before allowing live access.
- Require fresh evidence for every action and ask the owner to confirm the result or request another test.
- Offer eligible new adapters for voluntary contribution. Preview exact files and generated synthetic fixtures locally, decline, or submit the reviewed digest through a separate owner command.

## 0.6.0 preview

- Give each development client its own profile with `mcp --agent LABEL`. Bare MCP continues to see unlabeled grants.
- Review limited investigation requests in the Mac app or CLI. See observations, supported actions and proposed development separately.
- Choose a subset of requested actions, review live evidence and revoke existing grants independently. Ask for a build plan without granting access.
- Exercise both approvals, profile isolation, evidence and revocation against a local simulated device.

- Complete adapter development through MCP with local matching, catalog review, fixture replay, command previews, source records and offline evidence.
- Add single-use owner requests for a specific endpoint, adapter and capability list. Only local commands can approve or reject access.
- Exercise a new oscilloscope adapter end to end against an independent TCP simulator.

## 0.5.0 preview

Connect owner-selected adapters and endpoints by name. Limit operations per grant and connections per MCP client. Serial, TCP and bridge calls run in Blood on macOS and Linux.

- Discover local endpoints and research a public model with an agent. Test new adapter drafts offline.
- Run bounded serial and TCP sessions with binary frames or streamed lines.
- Use the native macOS app for access control and activity history. The Mentra Live adapter supports CoreBluetooth and BlueZ.
- Review and upgrade community adapters by digest. Reconnect after a manifest change.
- Replace single-selector grants with `connect NAME ADAPTER ENDPOINT --only ...`. Older permission files no longer authorize hardware.

## 0.4.0 preview

- Run `bloodlink mcp` directly. Set the client working directory to the project root. Remove references to the former launcher when upgrading.
- Build and test with Blood, including the CLI and MCP acceptance suite.
- Use the system bus directly for Bluetooth and HTTPS for catalog exchange.

## 0.3.0 preview

- Replaced the Python runtime, registry, workflow and drivers with Blood implementations. The release bundles executable code and data files together.
- Added a shared capability contract across CLI and MCP. New definitions can select operations without modifying the core.
- Added synthetic temperature and label adapters, Linux USB descriptor onboarding and direct BLE telemetry.
- Added native SDK fixtures, source tracking, offline attestation, a portable agent skill and GitHub catalog exchange.

### Upgrade from 0.2

Use a fresh directory. Retain old drafts privately for reference. The previous action-name lists need [v2 bindings](REGISTRY.md#manifest-v2) and new fixtures. Prior grants and Python drafts are never loaded as code. Reapprove hardware explicitly. The new loop checks one capability at a time. No hardware is required for the demo.

## 0.2

Initial direct Mentra Live proof of concept with a Blood MCP front end and Python transport.
