# Mentra Live reference adapter

The [manifest](../catalog/mentra-live.json) maps three public capabilities to read-only Linux BLE operations implemented in [Blood](../ble.blood). This driver uses the host's BlueZ service, `bluetoothctl` and systemd's `busctl`. The direct connection requires no mobile bridge, vendor cloud account or Python environment.

## Run against one device

Use a computer with Bluetooth enabled. Check `bluetoothctl show` for a powered controller, switch on the glasses, and disconnect other applications using them. In the [runtime](../README.md) checkout, run `./bloodlink devices` and select your own glasses from the BLE list. A scan can include cached BlueZ entries. Only a successful live request establishes that a peer is reachable.

Replace the sample selector with the address from your scan. The grant is local, lasts one hour and covers all listed hardware reads on that target.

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

Each read opens its own notification socket and checks the response path, packet framing, command and data. The request uses a two-byte big-endian length and retries with little-endian framing on timeout. The adapter closes its notification process and asks BlueZ to disconnect if this call opened the connection.

## Troubleshooting and limits

- If the list is empty, check that both commands are on PATH and BlueZ can access the system bus. Scan again while the glasses are advertising.
- If a channel is busy, close other Bluetooth clients and wait for any previous call to finish.
- If notifications time out, check the BlueZ version. This adapter uses `bluetoothctl`'s `acquire-notify` output format, tested with BlueZ 5.88 on Linux. Other versions can format output differently.
- [SDK research notes](research/mentra-live.json) describe additional features. Camera, audio, media, firmware and settings operations remain outside the manifest.
