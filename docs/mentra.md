# Mentra Live reference adapter

This example illustrates [the same research workflow](onboarding.md) used for other products. The [manifest](../catalog/mentra-live.json) maps three operations to a Blood driver using [Linux BlueZ](../ble_bus.blood) or [experimental macOS CoreBluetooth](../mac_ble.blood). A local grant and passing offline checks do not establish live compatibility.

Run `./bloodlink research "Mentra Live"` for public sources without scanning nearby devices. Compare [Mentra's supported SDK paths](https://mentrahelp.zendesk.com/hc/en-us/articles/47582365021588-Can-I-access-the-SDK-for-development-or-integration), the [Bluetooth SDK repository](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit) and the [LIVE01 manual](https://fccid.io/2BT6G-LIVE01/User-Manual/User-Manual-8978324). The [wire protocol notes](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/mentra-live-ble-wire-protocol.md) describe firmware-dependent K900 length encoding. Check the actual firmware before drawing conclusions about a desktop driver.

## Connect from chat

Start a [named development client](onboarding.md#ask-to-investigate) and ask it to connect your glasses. A matching advertisement is a candidate. The owner can authorize service discovery in the chat prompt. A successful inspection shows the service and characteristics below. Select only the actions you want the agent to use, review their effects and approve them under a local alias.

For “see and hear what I’m doing,” clarify whether the user wants a photo (`camera.capture`) or a live stream (`camera.stream`). Ask separately about a single audio sample (`microphone.sample`) or continuous microphone access (`microphone.stream`). See the [goal example](goals.md#plan-the-work).

The report links [camera](https://docs.mentraglass.com/bluetooth-sdk/camera-streaming), [audio](https://docs.mentraglass.com/bluetooth-sdk/audio) and [event](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/api-reference.md#react-native-events) documentation as development leads. Check [host support](https://docs.mentraglass.com/bluetooth-sdk/macos), firmware and privacy controls before implementing a driver. These capabilities cannot be granted in this adapter. The [model comparison](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/hardware-integration.md#model-differences) lists no built-in display for Live.

## Local Mac sample driver

The experimental `mentra-live-sample` driver is separate from `mentra-live`. It supports one photo (`camera.capture`) and up to five seconds of glasses audio (`microphone.sample`) per reviewed grant. It has no continuous feed, Mac microphone fallback or network receiver. The original telemetry adapter and its grants cannot enable a sensor.

1. Inspect the selected glasses through BloodLink. Set the goal to the actions the owner requested. Confirm who will receive the files and when to start.
2. Use `use_adapter ID mentra-live-sample`. The owner reviews the new adapter in the trusted chat prompt. Its `probe` only reviews local metadata. It does not contact the glasses.
3. Use `request_access NEW_ID mentra-live-sample camera.capture,microphone.sample` for both actions or request only one. The owner chooses the actions. Use the exact alias returned by BloodLink. Use `capabilities @NAME` to check the approved subset.
4. When the owner is ready, use `invoke @NAME camera.capture` or `invoke @NAME microphone.sample` individually. Each waits for both a controller heartbeat and the application’s `glasses_ready` response. The photo driver negotiates a file channel and sets the Bluetooth transfer size before spending the one-time approval. Each action requires its own notification channel. The driver consumes the action before the capture write. Never automatically repeat a capture after an error.
5. Inspect the actual file before claiming success. A photo can arrive as JPEG or AVIF over Bluetooth with sound enabled and gallery storage disabled in the request. The mic file contains raw 40-byte LC3 frames, 10 ms per frame at 16 kHz mono. A shorter file indicates a partial sample. The driver sends a stop command and checks for late notifications before disconnecting. If shutdown cannot be verified, turn the glasses off.
6. Use `request_review` on the alias for an owner-requested disconnect. Files remain in the private `.local/samples` directory. Remove the files after use. The one-time permission records are kept separately from recordings. Never put recordings in an adapter package.

On failure call [doctor](doctor.md) with the approved alias and action. A write acknowledgement alone cannot confirm a photo. The receiver checks file identity, sequence, checksums and JPEG or AVIF framing. Decode the file separately. The [glasses command contract](https://github.com/Mentra-Community/MentraOS/blob/dev/asg_client/docs/ASG_CLIENT_API.md) describes BLE transfer events, format choices and capture restrictions. A consumed sample without a successful result requires new permission.

### Verification checkpoint

Physical tests on one Mac and one Mentra Live verified a single JPEG over L2CAP and a short microphone sample with stop confirmation. The driver writes raw LC3. A separate local decoder was used to check playback. The runtime does not include that decoder. The GATT fallback and AVIF container checks have synthetic coverage. Live streaming and compatibility with other firmware remain unverified.

This is an experimental Blood implementation based on the [Mentra Apple SDK 3.4.0 device implementation](https://github.com/Mentra-Community/mentra-bluetooth-sdk-ios/blob/0c7d9c1a9f9f9a4931ec995fd2a1673ee2c2327b/ios/Source/sgcs/MentraLive.swift) and [file transfer rules](https://github.com/Mentra-Community/mentra-bluetooth-sdk-ios/blob/0c7d9c1a9f9f9a4931ec995fd2a1673ee2c2327b/ios/Source/sgcs/MentraLiveFileTransferSession.swift). Firmware and Bluetooth packet sizes vary. A service inspection or an offline test cannot verify the two sensors.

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
- The telemetry manifest excludes camera, audio, firmware and settings. See the [separate one-time driver](#local-mac-sample-driver) for bounded capture.

## Photo transfer on macOS

The [Blood driver](../mac_file.blood) follows the [SDK startup sequence](https://github.com/Mentra-Community/mentra-bluetooth-sdk-ios/blob/0c7d9c1a9f9f9a4931ec995fd2a1673ee2c2327b/ios/Source/sgcs/MentraLive.swift#L4767-L4778) and uses [CoreBluetooth streams](https://developer.apple.com/documentation/corebluetooth/cbl2capchannel). Only a valid one-time photo grant reaches this setup.

1. Keep the file notification characteristic subscribed. If the matching readiness message explicitly advertises `wire_caps.file_payload_v2`, send the fixed `cs_file_payload` offer with an 800-byte maximum.
2. Open Mentra's L2CAP file channel on PSM `0x00C9`. Open both streams and read only the input. A refused or unavailable channel leaves GATT available. An unanswered open request stops before capture.
3. Configure the BLE MTU, recheck approval, consume the one use and send one shutter command. Neither a timeout nor a partial transfer sends another command.
4. Reassemble K900 frames separately on each path. Only a negotiated L2CAP stream accepts up to 800 payload bytes. Legacy frames use a 400-byte ceiling. The first complete validated file is stored locally and acknowledged. `file_transport` identifies the successful path. On timeout the driver reports counts and recognized control markers without logging the body. Always verify that the saved image decodes.

The [offline tests](../mentra_transfer_tests.blood) send synthetic packets at every split point and run the Mac stream delegate against a multi-read JPEG in memory. The physical peer and radio are absent from those tests.
