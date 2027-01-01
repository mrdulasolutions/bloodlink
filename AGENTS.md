# BloodLink development

Use Blood 0.0.26. Run `blood run tools/codec.blood` once on macOS before tests or builds to prepare pinned liblc3. Run blood guide for language help, blood check and blood test after edits, then blood build --opt 1 -o bloodlink. Run blood run tests/acceptance.blood, blood run tests/protocol.blood, blood run tests/onboarding.blood and blood run tests/investigation.blood for CLI and MCP coverage. The loopback tests use synthetic endpoints. The [architecture](docs/architecture.md) explains the module boundaries.

For a new device, follow [the adapter skill](skills/bloodlink-adapter/SKILL.md). Inspect existing capabilities first. Keep device identifiers and research notes private. Only use live access explicitly authorized by the owner. A manifest or an attestation cannot grant access. Never send a contribution without explicit approval.
