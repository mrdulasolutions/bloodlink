# Mentra Live reference adapter

This example illustrates [the same research workflow](onboarding.md) used for other products. The [manifest](../catalog/mentra-live.json) maps three operations to a Blood driver using [Linux BlueZ](../ble_bus.blood) or [experimental macOS CoreBluetooth](../mac_ble.blood). A local grant and passing offline checks do not establish live compatibility.

Run `./bloodlink research "Mentra Live"` for public sources without scanning nearby devices. Compare [Mentra's supported SDK paths](https://mentrahelp.zendesk.com/hc/en-us/articles/47582365021588-Can-I-access-the-SDK-for-development-or-integration), the [Bluetooth SDK repository](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit) and the [LIVE01 manual](https://fccid.io/2BT6G-LIVE01/User-Manual/User-Manual-8978324). The [wire protocol notes](https://github.com/Mentra-Community/Mentra-Bluetooth-SDK-Starter-Kit/blob/main/docs/mentra-live-ble-wire-protocol.md) describe firmware-dependent K900 length encoding. Check the actual firmware before drawing conclusions about a desktop driver.

## Run against one device

Use a computer with Bluetooth enabled. Check for a powered controller, switch on the glasses, and disconnect other applications using them. In the [runtime](../README.md) checkout, run `./bloodlink devices` and select your own glasses from the BLE list. A scan can include cached BlueZ entries. Only a successful live request establishes that a peer is reachable.

Replace the sample selector with the address from your Linux scan or the full `ble:UUID` from macOS discovery. The grant is local, lasts one hour and covers all listed hardware reads on that target.

```sh
target=AA:BB:CC:DD:EE:FF
./bloodlink capabilities "$target"
./bloodlink approve "$target"
./bloodlink inspect "$target"
./bloodlink invoke "$target" battery.read
./bloodlink invoke "$target" status.read
./bloodlink revoke
```

| Capability | Result | How the adapter checks it |
|---|---|---|
| `device.inspect` | BlueZ service UUIDs and characteristic flags | Locates the K900 command service and both required characteristics |
| `battery.read` | `battery_percent`, `millivolts` | Accepts a successful `sr_batv` reply with percent 0–100 and a plausible voltage |
| `status.read` | `ready`, `charging` | Checks the `sr_hrt` ready bit. A missing charging bit produces JSON null |

## Transport

The adapter scans for five seconds and selects an address matching a recognized device name. Bluetooth names and addresses are selectors, not authentication. It checks for service `4860`, RX `70ff` with notifications and TX `71ff` with write support. Telemetry requires a GATT write to send the fixed read request. There is no API for arbitrary bytes or device settings.

Each read opens its own notification socket and checks the response path, packet framing, command and data. The request uses a two-byte big-endian length and retries with little-endian framing on timeout. The adapter closes its notification socket and asks BlueZ to disconnect if this call opened the connection.

## Troubleshooting and limits

- If the list is empty, check that BlueZ can access the system bus. Scan again while the glasses are advertising.
- If a channel is busy, close other Bluetooth clients and wait for any previous call to finish.
- If notifications time out, check that BlueZ supports AcquireNotify on the selected characteristic.
- [SDK research notes](research/mentra-live.json) describe additional features. Camera, audio, media, firmware and settings operations remain outside the manifest.
