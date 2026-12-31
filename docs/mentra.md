# Mentra Live reference adapter

This example illustrates [the same research workflow](onboarding.md) used for other products. The [manifest](../catalog/mentra-live.json) maps three operations to a Blood driver using [Linux BlueZ](../ble_bus.blood) or [experimental macOS CoreBluetooth](../mac_ble.blood). A local grant and passing offline checks do not establish live compatibility.

Run `./bloodlink research "Mentra Live"` for public sources without scanning nearby devices. Compare [Mentra's supported SDK paths](https://mentrahelp.zendesk.com/hc/en-us/articles/47582365021588-Can-I-access-the-SDK-for-development-or-integration), the [Bluetooth SDK repository](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit) and the [LIVE01 manual](https://fccid.io/2BT6G-LIVE01/User-Manual/User-Manual-8978324). The [wire protocol notes](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/mentra-live-ble-wire-protocol.md) describe firmware-dependent K900 length encoding. Check the actual firmware before drawing conclusions about a desktop driver.

## Connect from chat

Start a [named development client](onboarding.md#ask-to-investigate) and ask it to connect your glasses. A matching advertisement is a candidate. The owner can authorize service discovery in **Requests**. A successful inspection shows the service and characteristics below. Select only the actions you want the agent to use, review their effects and approve them under a local alias.

For “see and hear what I’m doing,” clarify whether the user wants a photo (`camera.capture`) or a live stream (`camera.stream`). Treat microphone audio (`microphone.stream`) as a separate capability. See the [goal example](goals.md#plan-the-work).

The report links [camera](https://docs.mentraglass.com/bluetooth-sdk/camera-streaming), [audio](https://docs.mentraglass.com/bluetooth-sdk/audio) and [event](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/api-reference.md#react-native-events) documentation as development leads. Check [host support](https://docs.mentraglass.com/bluetooth-sdk/macos), firmware and privacy controls before implementing a driver. These capabilities cannot be granted in this adapter. The [model comparison](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/hardware-integration.md#model-differences) lists no built-in display for Live.

## Run against one device

Use a computer with Bluetooth enabled. Check for a powered controller, switch on the glasses, and disconnect other applications using them. In the [runtime](../README.md) checkout, run `./bloodlink devices` and select your own glasses from the BLE list. A scan can include cached BlueZ entries. Only a successful live request establishes that a peer is reachable.

Replace the sample selector with the address from your Linux scan or the full `ble:UUID` from macOS discovery. The grant is local, lasts one hour and covers all listed hardware reads on that target.

```sh
target='ble:00000000-0000-0000-0000-000000000000'
./bloodlink capabilities mentra-live
./bloodlink connect glasses mentra-live "$target" --only device.inspect,battery.read,status.read
./bloodlink capabilities @glasses
./bloodlink invoke @glasses device.inspect
./bloodlink invoke @glasses battery.read
./bloodlink invoke @glasses status.read
./bloodlink revoke @glasses
```

To test with an agent, keep the connection active while you run `./bloodlink mcp @glasses`. Check `connections` and `capabilities` first. A tool call such as `{"action":"invoke","target":"@glasses","capability":"battery.read"}` should return `device_read` evidence. A capability listing only describes the grant. After revocation, the same call should fail.

| Capability | Result | How the adapter checks it |
|---|---|---|
| `device.inspect` | BLE service and characteristic checks | Locates the K900 command service and both required characteristics |
| `battery.read` | `battery_percent`, `millivolts` | Accepts a successful `sr_batv` reply with percent 0–100 and a plausible voltage |
| `status.read` | `ready`, `charging` | Checks the `sr_hrt` ready bit. A missing charging bit produces JSON null |

## Transport

The adapter scans for up to 6.5 seconds on macOS or five seconds on Linux and checks that the selected peer has a recognized name. Bluetooth names and addresses are selectors, not authentication. It checks for service `4860`, RX `70ff` with notifications and TX `71ff` with write support. Telemetry requires a GATT write to send the fixed read request. There is no API for arbitrary bytes or device settings.

Each telemetry read subscribes to notifications and checks the response path, packet framing, command and data. The request uses a two-byte big-endian length and retries with little-endian framing on timeout. The adapter ends its subscription and requests disconnection for connections it opened.

## Troubleshooting and limits

- Check Bluetooth access for the calling app in macOS System Settings under Privacy & Security. On Linux, check that BlueZ can access the system bus. Scan again while the glasses are advertising.
- If a channel is busy, close other Bluetooth clients and wait for any previous call to finish.
- If notifications time out, check that BlueZ supports AcquireNotify on the selected characteristic.
- Camera, audio, media, firmware and settings operations remain outside the manifest.
