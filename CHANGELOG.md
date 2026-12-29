# Changelog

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
