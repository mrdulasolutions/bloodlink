import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import runtime

ID = "AA:BB:CC:DD:EE:FF"


def sample(pct=70):
    return {
        "adapter": "mentra",
        "address": ID,
        "capabilities": [
            {
                "id": "battery.read",
                "action": "mentra",
                "state": "verified",
                "evidence": {"battery_percent": pct, "millivolts": 4010},
            },
            {
                "id": "status.read",
                "action": "status",
                "state": "verified",
                "evidence": {"ready": False, "charging": None},
            },
            {"id": "camera.capture", "action": None, "state": "documented"},
        ],
    }


class Runtime(TestCase):
    def setUp(self):
        self.enterContext(
            patch.object(
                runtime, "STATE", Path(self.enterContext(TemporaryDirectory()))
            )
        )
        self.enterContext(patch.dict(os.environ))
        self.run_ble = self.enterContext(patch.object(runtime.adapter, "run"))
        self.run_ble.return_value = sample()
        runtime.dispatch("approve", ID)

    def test_expiry_and_revocation(self):
        with (
            patch.object(runtime.time, "time", return_value=10**11),
            self.assertRaises(PermissionError),
        ):
            runtime.dispatch("inspect")
        runtime.dispatch("revoke")
        with self.assertRaises(PermissionError):
            runtime.dispatch("mentra")
        self.run_ble.assert_not_called()

    def test_wrong_device(self):
        runtime.dispatch("approve", "11:22:33:44:55:66")
        with self.assertRaises(PermissionError):
            runtime.dispatch("loop")
        self.assertFalse(runtime.load("snapshot"))

    def test_malformed_input(self):
        for value in ["any", "", ID + " stuff"]:
            with self.assertRaises(ValueError):
                runtime.dispatch("approve", value)
        with self.assertRaises(ValueError):
            runtime.dispatch("camera.capture")
        self.run_ble.assert_not_called()

    def test_retry_and_report(self):
        self.run_ble.side_effect = [sample(110), sample()]
        report = runtime.dispatch("loop")
        self.assertTrue(report["passed"])
        self.assertEqual(len(report["attempts"]), 2)
        self.assertFalse(report["attempts"][0]["mentra"]["passed"])
        self.assertEqual(len(report["workflow"]["verified"]), 2)
        self.assertEqual(runtime.dispatch("workflow"), report["workflow"])
        self.assertEqual(runtime.dispatch("profile"), sample())
        runtime.dispatch("revoke")
        with self.assertRaises(ValueError):
            runtime.dispatch("profile")

    def test_bounded_failures(self):
        self.run_ble.return_value = sample(False)
        report = runtime.dispatch("loop")
        self.assertFalse(report["passed"])
        self.assertEqual(self.run_ble.await_count, 2)
        self.assertEqual(report["workflow"]["next"]["stage"], "diagnose")
