"""Mentra Live direct BlueZ adapter. Protocol reference in README."""

import asyncio
import json
from datetime import UTC, datetime

from bleak import BleakClient
from bleak.exc import BleakError


def uuid(short):
    return f"0000{short}-0000-1000-8000-00805f9b34fb"


def match(name):
    return (name or "").lower().startswith(("mentra_live", "xyble_")) or name == "Xy_A"


def packet(order="big", action="mentra"):
    if action not in ("mentra", "status"):
        raise ValueError("Unsupported Mentra command")
    data = b'{"C":"cs_batv","V":1,"B":""}'
    if action == "status":
        data = b'{"C":"cs_hrt","B":""}'
    return b"##0" + len(data).to_bytes(2, order) + data + b"$$"


SOURCE = (
    "https://github.com/mrdulasolutions/Mentra-MAC-OS-SDK/blob/"
    "eced3f2b8f0d566c4d3b8293e1e45501020cf51d/"
    "Sources/MentraBluetoothSDK/sgcs/MentraLive.swift"
)

# A reference implementation is evidence of an API, not of firmware support.
# Never derive executable operations from a peripheral's strings.
CAPABILITIES = (
    ("battery.read", 5277, "mentra"),
    ("status.read", 5798, "status"),
    ("camera.capture", 2087, None),
    ("video.stream", 2233, None),
    ("microphone.stream", 2065, None),
    ("button.events", 2986, None),
    ("firmware.update", 3895, None),
    ("volume.read", 6505, None),
    ("volume.set", 6514, None),
    ("wifi.configure", 3693, None),
    ("led.control", 6718, None),
    ("video.record", 7456, None),
)


def inventory(services):
    return [
        {
            "uuid": service.uuid,
            "characteristics": [
                {"uuid": c.uuid, "properties": sorted(c.properties)}
                for c in sorted(service.characteristics, key=lambda c: c.uuid)
            ],
        }
        for service in sorted(services, key=lambda s: s.uuid)
    ]


async def query(client, receive, transmit, action):
    # Use a fresh notification queue per command. Only accept replies matching
    # that command's schema, even when the device emits unsolicited events.
    queue = asyncio.Queue(maxsize=64)

    def notify(_, data):
        if not queue.full():
            queue.put_nowait(bytes(data))

    await client.start_notify(receive, notify)
    try:
        for order in ("big", "little"):
            buffer = bytearray()
            try:
                async with asyncio.timeout(4):
                    await client.write_gatt_char(
                        transmit, packet(order, action), response=True
                    )
                    while True:
                        buffer.extend(await queue.get())
                        while b"$$" in buffer:
                            frame, _, buffer = buffer.partition(b"$$")
                            result = parse(frame, action)
                            if result:
                                return result
                        if len(buffer) > 65536:
                            buffer.clear()
            except TimeoutError:
                pass
        raise TimeoutError(f"GATT connected but {action} did not respond")
    finally:
        if client.is_connected:
            await client.stop_notify(receive)


async def probe(address, action):
    if action not in ("inspect", "mentra", "status"):
        raise ValueError("Unsupported Mentra command")
    async with asyncio.timeout(40), BleakClient(address, timeout=15) as client:
        service = client.services.get_service(uuid("4860"))
        if not service:
            raise ValueError("Mentra command service missing")
        receive = service.get_characteristic(uuid("70ff"))
        transmit = service.get_characteristic(uuid("71ff"))
        if (
            not receive
            or not transmit
            or "notify" not in receive.properties
            or "write" not in transmit.properties
        ):
            raise ValueError("Incompatible Mentra command characteristics")
        if action != "inspect":
            return await query(client, receive, transmit, action)

        profile = {
            "schema_version": 1,
            "model": "Mentra Live",
            "adapter": "mentra",
            "observed_at": datetime.now(UTC).isoformat(),
            "services": inventory(client.services),
            "capabilities": [],
        }
        for capability, line, operation in CAPABILITIES:
            entry = {
                "id": capability,
                "action": operation,
                "source": f"{SOURCE}#L{line}",
                "state": "documented",
            }
            profile["capabilities"].append(entry)
            if operation:
                entry["state"] = "supported"
                try:
                    entry["evidence"] = await query(
                        client, receive, transmit, operation
                    )
                except (BleakError, OSError) as exc:
                    entry["error"] = type(exc).__name__
                else:
                    entry["state"] = "verified"
        return profile


def parse(frame, action):
    if action not in ("status", "mentra") or not frame.startswith(b"##0"):
        return
    if not any(
        int.from_bytes(frame[3:5], order) == len(frame) - 5
        for order in ("big", "little")
    ):
        return
    try:
        msg = json.loads(frame[5:])
        if action == "status":
            if msg["C"] != "sr_hrt" or msg.get("S", 0) != 0:
                return
            body = msg["B"]
            if not isinstance(body, dict) or body.get("ready") not in (0, 1):
                return
            return {
                "ready": bool(body["ready"]),
                "charging": bool(body["charg"])
                if body.get("charg") in (0, 1)
                else None,
            }
        if msg["C"] != "sr_batv" or msg.get("S", 0) != 0:
            return
        pct, mv = msg["B"]["pt"], msg["B"]["vt"]
        if type(pct) == type(mv) == int and 0 <= pct <= 100 and 0 < mv < 6000:
            return {"battery_percent": pct, "millivolts": mv}
    except (KeyError, TypeError, ValueError, RecursionError):
        return
