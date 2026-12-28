import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import registry
import tools_cli as cli


class Tools(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(cli, "CACHE", self.tmp / "cache"))
        self.repo = self.tmp / "remote"
        self.repo.mkdir()
        self.enterContext(
            patch.dict(
                os.environ,
                {
                    "GIT_AUTHOR_NAME": "Fixture",
                    "GIT_AUTHOR_EMAIL": "fixture@example.org",
                    "GIT_COMMITTER_NAME": "Fixture",
                    "GIT_COMMITTER_EMAIL": "fixture@example.org",
                    "GIT_CONFIG_GLOBAL": "/dev/null",
                    "GIT_CONFIG_NOSYSTEM": "1",
                    "GIT_ALLOW_PROTOCOL": "file",
                },
            )
        )
        self.enterContext(patch.object(cli, "URL", self.repo.as_uri()))
        self.manifest = self.tmp / "demo.json"
        self.manifest.write_text(
            json.dumps(
                {
                    "schema": 1,
                    "name": "Demo",
                    "version": "0.1.0",
                    "transport": "ble",
                    "id": "demo",
                    "actions": ["inspect"],
                }
            )
        )

    def create_repo(self):
        import shutil

        shutil.copytree(cli.ROOT / "snapshot", self.repo / "catalog")
        for args in (
            ["init", "-b", "main"],
            ["add", "catalog"],
            ["commit", "-m", "base"],
        ):
            cli.run("git", *args, cwd=self.repo)
        return cli.run("git", "rev-parse", "HEAD", cwd=self.repo)

    def test_preview_sends_nothing(self):
        with patch.object(cli, "run") as called:
            self.assertFalse(cli.publish(self.manifest, False)["submitted"])
            called.assert_not_called()
            self.manifest.write_text('{"secret": "must not leave this machine"}')
            with self.assertRaises(ValueError):
                cli.publish(self.manifest, True)
            called.assert_not_called()

    def test_update_rejects_tampering(self):
        rev = self.create_repo()
        cli.update(rev, cli.PIN)
        with self.assertRaises(ValueError):
            cli.update(rev, "0" * 64)
        self.assertEqual(registry.search(*cli.snapshot())[0]["id"], "mentra-live")

    def test_submission_local_git(self):
        self.create_repo()
        real = cli.run

        def isolated(*args, cwd=None):
            if args[0] == "gh":
                if args[1] == "api":
                    return "mrdulasolutions"
                self.assertEqual(args[1:3], ("pr", "create"))
                return "https://example.org/pull/1"
            if args[1] == "push":
                return real("git", "push", self.repo.as_uri(), args[3], cwd=cwd)
            return real(*args, cwd=cwd)

        with patch.object(cli, "run", isolated):
            self.assertTrue(cli.publish(self.manifest, True)["submitted"])
        tip = real("git", "branch", "--list", "adapter/*", cwd=self.repo)
        changed = real("git", "diff", "--name-only", "main", tip, cwd=self.repo)
        self.assertEqual(
            changed.splitlines(), ["catalog/demo.json", "catalog/index.json"]
        )

    def test_binary(self):
        for args in (
            ["--version"],
            ["--help"],
            ["sdk", "--help"],
            ["registry", "--help"],
            ["search", "mentra"],
            ["registry", "search", "mentra"],
            ["registry", "install", "mentra-live"],
            ["install", "mentra-live"],
            ["doctor"],
            ["publish", str(self.manifest)],
        ):
            out = subprocess.run(
                ["./bloodlink", *args], check=True, capture_output=True
            )
            self.assertTrue(out.stdout)
        self.assertNotEqual(
            subprocess.run(
                ["./bloodlink", "sdk", "scaffold", "../bad"],
                capture_output=True,
                check=False,
            ).returncode,
            0,
        )
