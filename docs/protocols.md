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
