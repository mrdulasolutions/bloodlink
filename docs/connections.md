# Choose a device and the actions an agent can use

An **adapter** declares operations. A **connection** binds a reviewed adapter to one endpoint under a local name. A **scoped MCP server** exposes the names you select for that agent.

## Local setup

Use `./bloodlink registry inspect FILE.json` to examine a definition before `./bloodlink install FILE.json`. A manifest must use a unique ID. For published updates, [review the digest and version](../REGISTRY.md#upgrade-behavior) before upgrading and reconnecting. Inspect it with `./bloodlink capabilities ID` before authorizing access.

```text
bloodlink connect NAME ADAPTER ENDPOINT [BAUD] [--only ID,ID]
bloodlink connections
bloodlink capabilities @NAME
bloodlink invoke @NAME CAPABILITY [INPUT]
bloodlink revoke @NAME
```

Use a lowercase name starting with a letter, with digits and hyphens allowed after the first character. Omit the `@` when creating it. The name `index` is reserved. By default every declared action is included. Use `--only` to name a comma-separated subset. Every selected action must have a live handler for the adapter's transport.

The grant expires in an hour. It pins the installed manifest bytes, the exact endpoint, the selected actions and the serial speed if applicable. The local `connect` command displays these private settings. `connections` shows names, adapters, transports, capabilities and expiry times. It does not probe the endpoint. An absent, expired or changed grant is unusable. Revoke before replacing an active grant. `revoke` without a name ends **all** named connections.

## Choose an endpoint

| Adapter transport | Example endpoint | Behavior |
|---|---|---|
| `serial` | `serial:cu.usbmodem01` or `serial:ttyACM0` | Use a listed device under `/dev`. Default 9600 baud, 8 data bits, no parity, one stop bit, no flow control |
| `network` | `tcp:127.0.0.1:9000` or `tcp:[::1]:9000` | One plaintext TCP connection per call. Use a numeric address and nonzero port |
| `usb` | `usb:1234:abcd:1-2` | Linux only. Use the current vendor, product and port from `devices` |
| `ble` | `AA:BB:CC:DD:EE:FF` on Linux or `ble:UUID` on macOS | Use the selector returned by `discover` on the current host. A matching BLE driver is required for live operations |

These are placeholders. Use only endpoints you have permission to access. Serial rates are 1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200 and 230400, subject to driver support. Opening a port can reset some boards. Avoid concurrent clients on the same serial port. The driver restores the original settings after each exchange.

For a USB adapter, the name supplies the selector on every call. The agent cannot swap devices through the input field.

```sh
./bloodlink install examples/usb/manifest.json
./bloodlink connect label desk-inventory usb:1234:abcd:1-2 --only model.read
./bloodlink invoke @label model.read
```

For Mentra Live, `./bloodlink connect glasses mentra-live AA:BB:CC:DD:EE:FF --only battery.read` limits the connection to the battery query. See [USB](usb.md) and [Mentra](mentra.md) for live examples.

## Line protocols

The [serial example](../examples/serial/manifest.json) uses `line.read` to receive a reading without sending a request. The [instrument example](../examples/instrument/manifest.json) uses `line.request` to send the literal `*IDN?` followed by LF. Verify that your hardware understands the command. A fixed request can still change device state. Both operations reject nonempty agent input and work on either `serial` or `network`.

For a different device, scaffold a draft with `./bloodlink sdk scaffold my-device --transport serial` or `--transport network`. Edit `.local/sdk/my-device/manifest.json` and `fixtures.json`. Each fixture supplies the exact incoming line, including the terminator. Run `./bloodlink sdk test my-device`. Inspect and install the manifest, then connect the correct endpoint. The fixture tests only the decoder.

## Bring your own bridge

If the device uses a binary protocol, a vendor API, a persistent session or a different bus, give the bridge responsibility for the device driver. The [example in Blood](../examples/bridge/lamp.blood) shows a stateful service with two allowed calls. Replace its simulated state with your device operations. The owner runs this service separately. BloodLink never launches code from an adapter.

1. Declare each allowed capability in a [manifest](../examples/bridge/manifest.json) with operation `bridge.call` and empty `value`. Set the transport to `network` or `serial`.
2. For each call, receive one UTF-8 JSON object ending in LF. Both fields are strings. The runtime encodes the agent input as JSON.
3. Check the capability and validate the input against the device's limits before acting. Return a single JSON object with one string field named `value` followed by LF. The example rejects invalid calls with `{}`, which BloodLink treats as a failure.

An example request and response follow in wire order.

```json
{"capability":"brightness.set","input":"75"}
{"value":"75"}
```

### Limits

Requests and replies are capped at 4096 bytes including the line ending. LF and CRLF replies are accepted. Only the first reply line is used. Empty raw lines, invalid UTF-8, embedded CR or NUL and malformed bridge replies fail. The prefix `Error:` is reserved for failures. TCP dialing has a three-second timeout. The request and reply share another three seconds. Calls never retry automatically. A timeout after sending a command can leave the device state unknown. Check it before repeating the action.

Use loopback or a trusted isolated network. TCP provides no authentication or encryption here. Any process with access to the bridge can try to talk directly to it. Keep credentials and protocol validation in the driver. A `bridge_reply` reports the bridge's answer. A `transport_reply` reports a line received on the endpoint. Neither proves the endpoint's physical identity.

## Assign different access to two agents

With the [simulator](../README.md#try-the-simulator) running, replace the port with its printed value. Run the following in the same workspace. If `@desk` already exists, keep it and skip its creation.

```sh
./bloodlink connect desk lamp-bridge tcp:127.0.0.1:9000
./bloodlink connect monitor lamp-bridge tcp:127.0.0.1:9000 --only brightness.read
```

Launch the first MCP client with `["mcp","@desk"]` and the second with `["mcp","@monitor"]`. Only the first can change the level. You can pass multiple names to a client. Scoped servers permit `connections`, `capabilities`, `inspect`, `invoke`, `verify`, [`session`](protocols.md) and `profile`. A name remains in the client's scope when renewed, so avoid reusing it for unrelated hardware.

The MCP scope controls requests through that server. Agents with shell or workspace write access can change local permissions. Use separate OS accounts or isolation when stronger boundaries are needed. Revocation blocks new calls and profile access. It cannot undo operations already sent or delete saved files.
