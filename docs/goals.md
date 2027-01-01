# From a device to a working task

After [inspection](onboarding.md#ask-to-investigate), ask **“What would you like to do with this device?”** Explain what actually responded. Let the person describe the outcome in their own words. If the request already states a clear outcome, use it. Clarify only missing details.

The conversation runs in the user's chosen agent. BloodLink supplies a local MCP tool, an owner interface and the CLI. The host agent interprets language, researches public sources, proposes an adapter and follows the next step returned by the runtime. There is no resident model. A client must call `report` again to pick up local decisions.

## Plan the work

Suppose a user says, “I'd like you to see and hear what I'm doing.” Ask whether they mean a live feed or individual pictures, which receiver may process the media, how long access should last and how they will stop it. If the person chooses live video and audio, the host agent can send this MCP call. Substitute the ID returned by `investigate`.

```json
{"action":"goal","target":"ID","input":"Use a short live video and audio session to help with a repair.","capability":"av.stream"}
```

On macOS the [Mentra Live package](mentra.md#live-audio-and-video) handles this combined action after a fresh investigation, action grant and owner-only decision. Choose `observe` for local SRT with agent delivery or `invoke` for an external RTMPS destination. Keep single-sensor requests separate. Do not choose the combined action if the user asked for just one sensor. The agent should review the [camera](https://docs.mentraglass.com/bluetooth-sdk/camera-streaming) and [audio](https://docs.mentraglass.com/bluetooth-sdk/audio) documentation, host support, firmware and data destination. A driver or bridge must enforce explicit media consent, visible capture, time limits and stop behavior. A generic bridge call exchanges a bounded request and response. It does not implement media transport or guarantee that an external capture session has stopped.

The CLI equivalent is `./bloodlink goal ID "Help with a repair using live video and audio" av.stream`. For a connection with an active investigation, `goal` and `report` also accept its alias as the target. Use the returned `investigation_id` for subsequent steps. A goal requires a short intent of up to 512 bytes and 1–16 unique action IDs. The agent can propose a new ID for a missing operation. Keep personal context and device selectors out of descriptions and public searches.

## Follow the report

The report includes the device's inspection history and current permissions. Its `goal` object tracks this specific task. Read `goal.steps`, `next` and `question` after each change. For example, a service inspection can be verified while both operations needed for the user's task still require driver work.

| Goal stage | Next step |
|---|---|
| `resolve` | Compare candidate IDs with `capabilities` or `catalog_review`. Matching names do not establish protocol compatibility. |
| `research` | Check model, firmware and protocol sources. Use `finding` to document missing actions, including a public HTTPS source for a supported or unsupported claim. |
| `build` | Read `adapter_spec`. Design the smallest complete manifest and independent fixtures. Run `draft`, `draft_test`, `draft_encode` for streams, `draft_record` and `draft_attest`. |
| `driver` | Implement and review the missing Blood driver or separate bridge. Test it offline before proposing an endpoint. |
| `unsupported` or `restricted` | Explain the limitation or declined action. Stop and ask whether the owner wants a different outcome. |
| `permission` | Explain the intended effects and request only the necessary actions with `request_access`. Wait for owner approval. |
| `test` | Check the target's approved capabilities. Run only the requested, approved tests. Avoid automatic retries of writes. |
| `confirm` | Every required operation has a fresh response. Ask whether the task worked. |
| `complete` | The owner confirmed the outcome. Offer sharing only when `offer_package` is true. |

An action outside the current grant remains restricted on that alias. A new task may ask for separate permission for an action the owner has never been asked about. If they explicitly declined it, the goal stops at `restricted`.

BloodLink searches installed adapters and the active local catalog. Candidates cover all requested IDs in one adapter. Update the catalog through the [owner workflow](../REGISTRY.md) when needed. An adapter for another transport needs an explicit bridge endpoint. To try a compatible adapter or a completed draft at the same endpoint, send the first call below. For a separate reviewed bridge, use the second form with the owner's actual selector. The numeric address here is an example.

```json
{"action":"use_adapter","target":"ID","input":"rigol-ds1054z"}
{"action":"use_bridge","target":"ID","input":"example-bridge","expected":"tcp:192.0.2.5:8020"}
```

Each returns a **new** pending investigation ID. The original goal carries over. Permission, findings, grants, observations and confirmation do not transfer. Review the new endpoint, run `probe` only after approval and request operational access separately. Existing grants remain independent until expiry or revocation.

## Confirm the outcome

A new goal starts its own evidence window. Changing it invalidates pending proposals. Each required action needs a successful response after that goal started, recorded against a matching active grant. Old readings, source claims and inspection-only results cannot satisfy the goal. The owner reviews the actual outcome with the agent. The report stores evidence types and times without response values.

In [chat mode](onboarding.md#in-chat-decisions), explain the actual results and use `request_review` with the investigation ID. The user chooses whether the outcome worked or needs another try. If anything failed, follow [Doctor](doctor.md) first. On the CLI, use `./bloodlink report ID` to read `goal.token`. Choose one command below.

```sh
./bloodlink goal_result ID TOKEN works
./bloodlink goal_result ID TOKEN retry
```

A retry clears the goal's validation and runs no operation. Ask what went wrong before trying again. A stale confirmation token is rejected. Complete the review while the investigation and grants remain active.

## Offer a contribution

When the owner confirms a newly built adapter, the agent asks whether to contribute it. Existing catalog definitions, built-ins, partially tested adapters and incomplete or unsafe drafts are ineligible. The runtime requires a reviewed draft, matching installed bytes, offline evidence and successful tests for every declared capability. Automatic packaging uses conservative checks on public fields and commands. A valid custom adapter can still require manual preparation.

Use `request_review` with the investigation ID again to ask whether to show the package in chat. The user may decline. The CLI equivalents are `./bloodlink package_decline ID TOKEN` and `./bloodlink package_preview ID TOKEN`. Neither command contacts GitHub.

| Proposed file | Contents |
|---|---|
| `catalog/<id>.json` | Exact reviewed manifest |
| `packages/<id>/README.md` | Generated usage, operation effects, limitations and test command |
| `packages/<id>/permissions.json` | Adapter ID, transport and action definitions without grants |
| `packages/<id>/fixtures.json` | Fresh synthetic test cases replayed through the offline SDK |

Review every file. Names and fixed commands must be safe to make public. The SHA-256 digest binds the ordered list of paths and file contents. The app independently checks it. The local owner can then run `./bloodlink package_submit ID SHA256 --submit` with the reviewed digest and a GitHub token in `GH_TOKEN` or `GITHUB_TOKEN`. Never paste a token into a chat. A preview, a conversation or a grant cannot submit a package.

Submission stages the upstream catalog, rejects an existing adapter ID and rebuilds the index. It creates a public branch and pull request against [BloodLink Registry](https://github.com/mrdulasolutions/bloodlink-registry), using a fork if needed. The generated index is the only additional file. Check GitHub before retrying after a network error. A fresh preview is required. Maintainers review the contribution before merge. Other owners can then select the reviewed catalog revision, install the adapter and grant their own permissions.

Run `blood run tests/onboarding.blood` from a built checkout to exercise the [oscilloscope example](../examples/rigol-ds1054z/README.md) through a private preview and decline. Publication tests use a stubbed GitHub client.
