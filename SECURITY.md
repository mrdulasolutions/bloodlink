# Security and privacy

## Reporting a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/mrdulasolutions/bloodlink/security/advisories/new) for this repository. Include the affected commit, environment, a minimal sanitized reproduction and the impact. Avoid public issues for undisclosed vulnerabilities. Never submit credentials, device addresses, raw recordings or access grants.

## Trust boundaries

- Use a trusted checkout. The SDK validates declarative manifests. Review all source changes and test scripts before running them.
- Treat device names, research notes and community metadata as untrusted input. Verify an index digest against an independently trusted value. A hash alone does not identify the author.
- A BLE address selects a peripheral. It does not prove its identity. The runtime validates service characteristics before sending a telemetry request.
- MCP clients share the project's grant. An agent with shell access runs as the local user and can bypass application-level controls. Scope access to a trusted operating-system account.
- The device workflow keeps profiles, the shared grant and research in .local. Revocation prevents further authorized reads through the runtime, while saved data remains on disk. An agent may forward tool results to its provider.
- Review public manifest fields, author identity and PR text before submission. Report which capabilities are documented, tested offline and verified on hardware separately.

## Network access in the preview

Catalog downloads use Blood HTTP and TLS. Treat the TLS implementation as experimental. Review the revision and digest before activating an alternate catalog. For sensitive credentials, use the [manual contribution workflow](https://github.com/mrdulasolutions/bloodlink-registry/blob/main/CONTRIBUTING.md) until the network stack has been independently reviewed. Never put a token into a manifest, MCP configuration or agent conversation.
