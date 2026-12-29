# Serial and TCP protocols

Use a [named connection](connections.md) to expose a small set of reviewed operations on one device. The runtime can send fixed bytes, decode a bounded stream and perform several exchanges on one open port or TCP socket. The SDK previews requests and checks replies offline.

## Choose a frame

Each action in the [manifest](../examples/protocol/manifest.json) declares a capability ID, an operation and its value. Set `transport` to `serial` or `network`.

| Operation | Manifest value | Bytes sent | Reply |
|---|---|---|---|
| `binary.request` | `a500ff:4` | Three bytes, hex `a5 00 ff` | Exactly four bytes as a lowercase hex string |
| `binary.read` | `2` | None | Exactly two bytes as a lowercase hex string |
| `line.stream` | `3` | None | Three text lines as a JSON array |
| `line.read` | Empty | None | One text line |
| `line.request` | `STOP` | `STOP` and LF | One text line |
| `bridge.call` | Empty | A JSON line with `capability` and `input` | The string from the bridge's `value` field |

Binary requests use 1–256 bytes encoded as pairs of hex digits without separators. A colon separates the request from the decimal reply length. Binary replies are 1–2048 bytes. The reader counts every byte, including NUL and newlines. Only `bridge.call` accepts agent input. Use an [owner-controlled bridge](connections.md#bring-your-own-bridge) for dynamic payloads, framing that depends on a response header, or a driver that must maintain state across separate calls.

A stream collects 1–16 nonempty UTF-8 lines within 4096 bytes total, including LF or CRLF terminators. Lengths and line counts use decimal integers without leading zeros. Fixed requests can affect hardware. Review the exact command and its behavior before granting access.

## Rehearse offline

The probe is synthetic. Its example frames have no implied meaning on physical hardware. From a built checkout, run the SDK fixtures and the local integration test.

```sh
./bloodlink sdk test-file examples/protocol/manifest.json examples/protocol/fixtures.json
blood run tests/protocol.blood
```

A binary fixture supplies the received bytes as hex. A stream fixture supplies all the lines, including terminators, and a compact JSON array encoded as the fixture's `expected` string. Use `./bloodlink sdk encode ID ACTION [INPUT]` on a draft to see the exact outgoing bytes without opening any device.

## Keep a port open for a sequence

For a device that implements the protocol, install the reviewed manifest, grant a connection and select only capabilities the agent may call. Substitute the owner's authorized connection name and actions below.

```sh
./bloodlink session @sample '[
  {"capability":"probe.start"},
  {"capability":"sample.stream"},
  {"capability":"counter.read"},
  {"capability":"probe.stop"}
]'
```

The equivalent MCP call uses the `bloodlink` tool with a string `input` containing the JSON array.

```json
{"action":"session","target":"@sample","input":"[{\"capability\":\"probe.start\"},{\"capability\":\"sample.stream\"},{\"capability\":\"counter.read\"},{\"capability\":\"probe.stop\"}]"}
```

The result has `mode` set to `session`, the target, adapter, transport, observation time and an ordered `steps` array. Each step contains `capability`, `op`, `evidence` and the decoded `value`. The runtime labels line and binary results `transport_reply` and bridge responses `bridge_reply`. Neither label authenticates the endpoint.

## Bounds and failure behavior

- A session accepts 1–16 calls in up to 16 KiB. Each call contains the required string `capability` and an optional string `input`. All calls must use the same authorized target.
- The runtime validates every step before opening the connection. It checks the grant again before and after each operation. Scope changes and revocation stop subsequent commands.
- One session uses one descriptor. Incoming bytes buffered beyond the current frame are available to the next step. TCP connection setup allows three seconds. Each request and reply share three seconds within a nine-second session limit after opening.
- Failure stops the sequence. Earlier commands can already have taken effect, and any later cleanup commands are skipped. A timeout never causes automatic replay. Check the device's actual state before retrying.
- The descriptor closes on success or failure. A fresh invocation opens a new connection. TCP is plaintext. Use a trusted endpoint and keep sensitive information out of manifests and fixture logs.
