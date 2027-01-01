# Mentra Live reference adapter

This example illustrates [the same research workflow](onboarding.md) used for other products. The [manifest](../catalog/mentra-live.json) maps three operations to a Blood driver using [Linux BlueZ](../ble_bus.blood) or [experimental macOS CoreBluetooth](../mac_ble.blood). A local grant and passing offline checks do not establish live compatibility.

Run `./bloodlink research "Mentra Live"` for public sources without scanning nearby devices. Compare [Mentra's supported SDK paths](https://mentrahelp.zendesk.com/hc/en-us/articles/47582365021588-Can-I-access-the-SDK-for-development-or-integration), the [Bluetooth SDK repository](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit) and the [LIVE01 manual](https://fccid.io/2BT6G-LIVE01/User-Manual/User-Manual-8978324). The [wire protocol notes](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/mentra-live-ble-wire-protocol.md) describe firmware-dependent K900 length encoding. Check the actual firmware before drawing conclusions about a desktop driver.

## Connect from chat

Start a [named development client](onboarding.md#ask-to-investigate) and ask it to connect your glasses. A matching advertisement is a candidate. The owner can authorize service discovery in the chat prompt. A successful inspection shows the service and characteristics below. Select only the actions you want the agent to use, review their effects and approve them under a local alias.

For “see and hear what I’m doing,” clarify whether the user wants a photo (`camera.capture`) or a live stream (`camera.stream`). Ask separately about a single audio sample (`microphone.sample`) or continuous microphone access (`microphone.stream`). Only when both live tracks are requested, use `av.stream` with a trusted receiver. See the [goal example](goals.md#plan-the-work).

The report links [camera](https://docs.mentraglass.com/bluetooth-sdk/camera-streaming), [audio](https://docs.mentraglass.com/bluetooth-sdk/audio) and [event](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/api-reference.md#react-native-events) documentation as development leads. Check [host support](https://docs.mentraglass.com/bluetooth-sdk/macos), firmware and privacy controls before implementing a driver. These capabilities cannot be granted in this adapter. The [model comparison](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/hardware-integration.md#model-differences) lists no built-in display for Live.

### One request in a prepared chat

With the Mac receiver ready and both attachment types verified, ask for one short video and audio observation. A trusted host can call BloodLink once.

```json
{"action":"quick","input":"mentra-live-sample","capability":"av.stream"}
```

Omitting `target` requires a single matching advertisement. A known local selector skips the full discovery window. The owner reviews the device, Bluetooth checks, both sensors and sharing with the named agent in one prompt. BloodLink waits up to 12 seconds for startup, requests stop after eight live seconds and delivers selected images and WAV audio after confirmed shutdown. Cancel to request an earlier stop. **Power off the glasses if the light stays on or shutdown is uncertain.** The chat provider may retain the response.

The result includes elapsed times or Doctor guidance. Access ends after the attempt. No saved alias or automatic retry follows. For a single Bluetooth sample choose `camera.capture` or `microphone.sample`. For multiple operations use the investigation and alias workflow below.

The driver recognizes the [Mentra SDK's startup and live states](https://github.com/Mentra-Community/mentra-bluetooth-sdk-ios/blob/0c7d9c1a9f9f9a4931ec995fd2a1673ee2c2327b/ios/Source/Streaming/StreamModels.swift#L456-L480). Only a matching stream ID can establish live or stopped status. The agent sees an allowlisted failure category and last stage, without the device's free-form error text.

## Local Mac sample driver

The [public `mentra-live-sample` package](../packages/mentra-live-sample/README.md) is separate from `mentra-live`. It supports one photo (`camera.capture`), up to five seconds of local glasses audio (`microphone.sample`) and one separately approved [live session](#live-audio-and-video) (`av.stream`). No Mac microphone fallback is used. The original telemetry adapter and its grants cannot enable a sensor.

1. Inspect the selected glasses through BloodLink. Set the goal to the actions the owner requested. Confirm who will receive the files and when to start.
2. Use `use_adapter ID mentra-live-sample`. The owner reviews the new adapter in the trusted chat prompt. Its `probe` only reviews local metadata. It does not contact the glasses.
3. Use `request_access NEW_ID mentra-live-sample camera.capture,microphone.sample` for both actions or request only one. The owner chooses the actions. Use the exact alias returned by BloodLink. Use `capabilities @NAME` to check the approved subset.
4. When the owner is ready, use `invoke @NAME camera.capture` or `invoke @NAME microphone.sample` individually. Each waits for both a controller heartbeat and the application’s `glasses_ready` response. The photo driver negotiates a file channel and sets the Bluetooth transfer size before spending the one-time approval. Each action requires its own notification channel. The driver consumes the action before the capture write. Never automatically repeat a capture after an error.
5. Inspect the actual file before claiming success. A photo can arrive as JPEG or AVIF over Bluetooth with sound enabled and gallery storage disabled in the request. BloodLink decodes 40-byte LC3 frames directly to a private 16-bit PCM WAV at 16 kHz mono. A shorter file indicates a partial sample. The driver sends a stop command and checks for late notifications before disconnecting. If shutdown cannot be verified, turn the glasses off.
6. Use `request_review` on the alias for an owner-requested disconnect. Files remain in the private `.local/samples` directory. Remove the files after use. The one-time permission records are kept separately from recordings. Never put recordings in an adapter package.

On failure call [doctor](doctor.md) with the approved alias and action. A write acknowledgement alone cannot confirm a photo. The receiver checks file identity, sequence, checksums and JPEG or AVIF framing. Decode the file separately. The [glasses command contract](https://github.com/Mentra-Community/MentraOS/blob/dev/asg_client/docs/ASG_CLIENT_API.md) describes BLE transfer events, format choices and capture restrictions. A consumed sample without a successful result requires new permission.

## Live audio and video

For eyes and ears **in the chat**, follow the [agent walkthrough](../packages/mentra-live-sample/README.md#give-the-agent-eyes-and-ears). Use `observe` and choose either Bluetooth samples or encrypted local SRT. The live receiver uses [FFmpeg SRT](https://ffmpeg.org/ffmpeg-protocols.html#srt) and [Mentra's supported streaming protocols](https://docs.mentraglass.com/bluetooth-sdk/camera-streaming#streaming). The agent receives a bounded response after shutdown. Firmware-specific support for encrypted SRT needs a physical test.

### External RTMPS broadcast

Use `av.stream` only when both camera and microphone are requested. The glasses must already have Wi-Fi. Verify the owner controls an idle, reachable RTMPS ingest service. Never request a password, stream key or private URL in tool arguments. External broadcast mode uses the owner’s receiver and leaves Wi-Fi settings unchanged. See [Mentra streaming](https://docs.mentraglass.com/bluetooth-sdk/camera-streaming#streaming) and [the SDK stream request](https://github.com/Mentra-Community/mentra-bluetooth-sdk-ios/blob/0c7d9c1a9f9f9a4931ec995fd2a1673ee2c2327b/ios/Source/Streaming/StreamModels.swift#L321-L452).

1. After a `mentra-live` inspection, call `goal` with `av.stream`. Review the package, switch with `use_adapter` and get a new approval. Run `probe`, then request only `av.stream`.
2. In a trusted `mcp --agent NAME --chat` host, invoke `av.stream` on the approved alias with no input. A fresh form asks the owner for a non-secret RTMPS address and confirmation. Other interfaces cannot start a broadcast. The URL is transient and excluded from BloodLink logs.
3. The driver sends one `start_stream` including audio and sound, checks for a matching streaming status, and sends keep-alives. Bluetooth carries control only. Video and audio go directly to the receiver, which may retain or publish them. Status messages do not prove receiver delivery.
4. Cancel the MCP call to stop early. Any new input during capture, lost approval or connection failure initiates shutdown. The driver schedules `stop_stream` within 30 seconds of start and waits for a matching stopped event. The limit is enforced by the host. A crash, radio loss or unresponsive firmware can prevent shutdown. **If the light stays on or stop is unconfirmed, power off the glasses immediately.**
5. Verify both tracks and the end of delivery at the receiver. Confirm the goal only after that check. A new broadcast requires a new grant.

## Verification checkpoint

Physical tests on one Mac and one Mentra Live verified a single JPEG over L2CAP and a short microphone sample with stop confirmation. The physical audio check used a separate decoder. The new statically linked decoder passes a synthetic LC3 tone test. A synthetic encrypted SRT loopback delivered four frames and a WAV. Native MCP attachments, RTMPS control, approval and malformed status cases have offline coverage. The GATT fallback and AVIF container checks have synthetic coverage. Live streaming and compatibility with other firmware remain unverified.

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
