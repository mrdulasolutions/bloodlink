import os
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import adapter
import mentra


class Protocol(unittest.TestCase):
    def test_discovery(self):
        self.assertTrue(mentra.match("Mentra_Live_ABCD"))
        self.assertFalse(mentra.match(None))
        self.assertFalse(mentra.match("Some speaker"))

    def test_packet(self):
        for order in ("big", "little"):
            packet = mentra.packet(order)
            self.assertEqual(packet[:3], b"##0")
            self.assertEqual(packet[-2:], b"$$")
            self.assertEqual(int.from_bytes(packet[3:5], order), len(packet) - 7)

    def test_battery(self):
        frame = b'##0\x00-{"C":"sr_batv","S":0,"B":{"vt":4330,"pt":98}}'
        self.assertEqual(mentra.parse(frame, "mentra")["battery_percent"], 98)
        for bad in [
            frame[:-2],
            frame.replace(b"98", b"-1"),
            frame.replace(b"batv", b"abcd"),
            b"bad",
        ]:
            self.assertIsNone(mentra.parse(bad, "mentra"))

    def test_status(self):
        body = b'{"C":"sr_hrt","B":{"ready":1}}'
        frame = b"##0" + len(body).to_bytes(2, "little") + body
        self.assertEqual(
            mentra.parse(frame, "status"), {"ready": True, "charging": None}
        )
        self.assertIsNone(mentra.parse(frame, "mentra"))


class Discovery(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"BLOODLINK_MENTRA": ""}))
        self.scan = self.enterContext(
            patch.object(adapter.BleakScanner, "discover", new_callable=AsyncMock)
        )
        self.device = SimpleNamespace(
            name="Mentra_Live_0001", address="AA:00:00:00:00:01"
        )
        self.scan.return_value = [
            self.device,
            SimpleNamespace(name="Unknown", address="11"),
        ]
        self.client = self.enterContext(patch.object(mentra, "BleakClient"))
        self.ble = self.client.return_value.__aenter__.return_value
        self.rx = SimpleNamespace(uuid=mentra.uuid("70ff"), properties=["notify"])
        self.tx = SimpleNamespace(uuid=mentra.uuid("71ff"), properties=["write"])
        service = SimpleNamespace(
            uuid=mentra.uuid("4860"),
            characteristics=[self.tx, self.rx],
            get_characteristic={c.uuid: c for c in (self.rx, self.tx)}.get,
        )
        self.ble.services = MagicMock()
        self.ble.services.__iter__.return_value = [service]
        self.ble.services.get_service.return_value = service
        self.ble.start_notify = AsyncMock()
        self.ble.stop_notify = AsyncMock()
        self.ble.write_gatt_char = AsyncMock()

    async def test_discover_only_and_exact_selector(self):
        self.assertEqual(
            (await adapter.run("devices"))["mentra_ble"], [vars(self.device)]
        )
        self.scan.return_value.append(
            SimpleNamespace(name="Mentra_Live_0002", address="22")
        )
        with self.assertRaises(ValueError):
            await adapter.run("inspect")
        os.environ["BLOODLINK_MENTRA"] = "11"
        with self.assertRaises(ValueError):
            await adapter.run("inspect")
        self.client.assert_not_called()
        os.environ["BLOODLINK_MENTRA"] = self.device.address.lower()
        with patch.object(mentra, "query", return_value={"battery_percent": 23}):
            self.assertEqual(
                (await adapter.run("mentra"))["address"], self.device.address
            )

    async def test_unexpected_characteristics_block_writes(self):
        self.rx.properties = ["read"]
        with self.assertRaises(ValueError):
            await adapter.run("inspect")
        self.ble.write_gatt_char.assert_not_awaited()

    async def test_partial_profile_preserves_read_errors(self):
        with patch.object(
            mentra, "query", side_effect=[TimeoutError(), {"ready": False}]
        ):
            profile = await adapter.run("inspect")
        battery, status, *_ = profile["capabilities"]
        self.assertEqual(battery["state"], "supported")
        self.assertEqual(battery["error"], "TimeoutError")
        self.assertNotIn("evidence", battery)
        self.assertEqual(status["state"], "verified")

    async def test_read_only_inventory_with_fragmented_replies(self):
        payloads = {
            mentra.packet(): b'{"C":"sr_batv","B":{"vt":4200,"pt":96}}',
            mentra.packet(action="status"): b'{"C":"sr_hrt","B":{"ready":1,"charg":0}}',
        }

        def respond(tx, data, response):
            self.assertIs(tx, self.tx)
            self.assertTrue(response)
            cb = self.ble.start_notify.call_args.args[1]
            body = payloads[data]
            cb(self.rx, b"other$$##0" + len(body).to_bytes(2, "big") + body[:9])
            cb(self.rx, body[9:] + b"$$")

        self.ble.write_gatt_char.side_effect = respond
        result = await adapter.run("inspect")
        self.assertEqual(result["services"][0]["uuid"], mentra.uuid("4860"))
        self.assertEqual(self.ble.write_gatt_char.await_count, 2)
        self.assertEqual(self.ble.stop_notify.await_count, 2)
        self.client.return_value.__aexit__.assert_awaited_once()
        battery, status, *others = result["capabilities"]
        self.assertEqual(battery["evidence"]["battery_percent"], 96)
        self.assertFalse(status["evidence"]["charging"])
        self.assertTrue(
            all(c["state"] == "documented" and not c["action"] for c in others)
        )
