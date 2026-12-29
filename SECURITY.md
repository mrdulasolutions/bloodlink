# Security and privacy

## Reporting a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/mrdulasolutions/bloodlink/security/advisories/new) for this repository. Include the affected commit, environment, a minimal sanitized reproduction and the impact. Avoid public issues for undisclosed vulnerabilities. Never submit credentials, device addresses, raw recordings or access grants.

## Trust boundaries

- Use a trusted checkout. The SDK validates declarative manifests. Review all source changes and test scripts before running them.
- Treat device names, research notes and community metadata as untrusted input. Verify an index digest against an independently trusted value. A hash alone does not identify the author.
- The runtime sends the public model from `add` and `research` to GitHub's repository search. The host agent may send public search terms to its web provider. Input checks reject common selector formats but cannot recognize every private label. Use only public model terms. For offline work use `discover`, `sdk research` and `registry research`.
- A BLE address selects a peripheral. It does not prove its identity. The runtime validates service characteristics before sending a telemetry request.
- Use `connect ... --only ID,ID` to limit a connection and `mcp @NAME` to expose it to an agent. An unscoped server shares all active grants and can scan for devices. An agent with shell access runs as the local user and can bypass application-level controls. Scope access to a trusted operating-system account.
- The device workflow keeps named grants, saved profiles, research and local activity in `.local/`. Activity records the connection name, operation, adapter, evidence type and time. Full profiles from `verify` and `loop` may contain sensitive device values. Revocation prevents further authorized reads through the runtime, while saved data remains on disk. An agent may forward tool results to its provider.
- Review public manifest fields, author identity and PR text before submission. Report which capabilities are documented, tested offline and verified on hardware separately.

## Agent requests

A development MCP client can propose fresh drafts, append evidence to those drafts and queue requests. It cannot call `review`, `allow`, `deny` or `connect`. The local owner controls these actions. Keep the workspace private and give the proposing agent only the MCP interface if the owner boundary matters. A client with shell access under the same account can run owner commands.

The request ID binds the adapter digest, private endpoint, capability list, baud, evidence and creation time. The queue holds up to 64 pending files. Requests expire after 15 minutes and expired entries are removed as new requests arrive. Source links and summaries are supplied by the agent. Test evidence establishes fixture behavior only. Check the full definition because the owner may install it while restricting a particular connection to fewer capabilities. A failed connection can leave a reviewed definition installed. Revoke active connections separately.

## Device connections

Review each manifest and the receiving device before granting access. Fixed requests can change state. A bridge receives agent-controlled input and must validate it independently. Never pass it to a shell. Serial and TCP selectors identify endpoints that can be reused by a different device. Revoke grants before changing hardware. Reading from a serial port may change control signals on open.

TCP exchanges are plaintext and unauthenticated. Prefer a local bridge with appropriate OS permissions. A client that can reach the bridge directly can bypass BloodLink. Separate clients with different privileges using named scopes and appropriate operating-system isolation. A response or timeout cannot establish what happened physically. Do not blindly retry writes.

## Network access in the preview

Catalog downloads use Blood HTTP and TLS. Treat the TLS implementation as experimental. Review the revision and digest before activating an alternate catalog. For sensitive credentials, use the [manual contribution workflow](https://github.com/mrdulasolutions/bloodlink-registry/blob/main/CONTRIBUTING.md) until the network stack has been independently reviewed. Never put a token into a manifest, MCP configuration or agent conversation.
