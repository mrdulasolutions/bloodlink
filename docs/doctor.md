# Investigate a device failure in chat

Ask the agent “What failed, and can you fix it before we try again?” The agent calls `doctor` to inspect existing evidence. It can then research the documented behavior, compare the adapter with the device protocol and test a proposed fix offline. The diagnostic call opens no device, contacts no website and grants no permission.

## Call Doctor

```json
{"action":"doctor","target":"@bench","capability":"sample.read"}
{"action":"doctor","target":"@bench"}
{"action":"doctor","target":"INVESTIGATION_ID"}
```

The first call reviews one approved action. Omitting the capability reviews every action granted on the alias. Use the investigation ID alone for a permitted `probe`. CLI equivalents are `./bloodlink doctor @bench sample.read` and `./bloodlink doctor ID`. Bare `./bloodlink doctor` keeps its runtime and driver summary.

BloodLink records the most recent classification and time for each attempted operation on the specific local grant. A session failure belongs to the failed step. Observations and diagnostic records are separate. A diagnostic result cannot satisfy a goal or grant access. Revocation, expiration and agent isolation apply. A replacement connection starts with its own record.

## Read the evidence

| Signal | Next check |
|---|---|
| `connect`, `discovery`, `channel` | Confirm the selected device, host permissions and transport requirements. Avoid scanning unrelated endpoints. |
| `timeout`, `framing`, `mismatch` | Compare bytes and units against a known example. Simulate a split or missing response before touching hardware. |
| `write_uncertain`, `spent` | Check for physical effects. The command may have run already. |
| `file_setup` | No shutter command was sent. Review the payload offer, L2CAP open result and transfer size setup. |
| `photo_no_packets` | Acknowledging a write does not establish image delivery. Check transfer announcements, packet routing and protocol acknowledgments. |
| `photo_partial`, `photo_invalid` | Check sequence, length, checksum, identity and image format. Verify the decoded file. |
| `stop_unconfirmed` | Immediately tell the user to power off the device and stop testing. |
| `metadata_only` | The host reviewed local metadata. No device response has been verified. |
| `transfer_announced`, `transfer_error_marker` | A control frame mentioned a transfer. Confirm packet arrival and interpret the firmware status separately. |
| `reply` | Explain what actually responded. Ask the user to confirm the outcome. |
| `unobserved`, `unknown` | State the evidence gap. Avoid assuming either success or failure. |

For a previously consumed Mentra camera operation that predates local diagnostics, the agent can supply an observed category in `input` (`photo_no_packets`, `photo_partial` or `photo_invalid`). The report marks it `agent_report`. It is ephemeral and cannot replace a recorded driver event.

## Work toward a fix

1. Explain the failed stage and what the user may already have seen or heard. Check `one_use_spent` and `next`. A stop warning takes priority over troubleshooting.
2. Check public sources with the host's browsing tools. Where available, `public_research` provides queries and `references` gives starting points. For other devices, supply only a confirmed public model with `"input":"model=Acme Meter 42"` to generate transport-specific searches offline. Use `research` with the public model in `target` for an optional GitHub lookup. Never search a raw device label, address, private task, sample or exception. No evidence comes from a search result alone.
3. Compare the vendor's documented behavior, SDK source and issue history for the relevant version. Cite the exact pages or commits. Reproduce the failure with synthetic data. Check malformed, interrupted and revoked operations as well as success.
4. Explain the proposed change and remaining uncertainty. Use a new inspection for a new adapter. Request only the missing actions. Never retry a write automatically. If a user declines, stop. A repeated failure without new evidence needs a new hypothesis before any further live test.
5. Compare the next authorized result with the original. Call `report` and [confirm the outcome](goals.md#confirm-the-outcome) in chat. Package review is optional and separate from approval to test.

Only fixed error categories and timestamps belong in `.local/diagnostics`. The runtime keeps media and private configuration separate. Sharing any private artifact requires its own explicit decision.
