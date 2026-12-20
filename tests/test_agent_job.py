# SPDX-FileCopyrightText: 2026 MotionLab Cloud contributors
# SPDX-License-Identifier: MIT
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from agent_job import execute, load_job


class AgentContractTest(unittest.TestCase):
    job = dict(version=1, mode="build", name="demo", brief="27层蓝色")

    def parse(self, **overrides):
        return load_job(io.BytesIO(json.dumps(self.job | overrides).encode()))

    def test_accepts_unicode(self):
        self.assertEqual(self.parse(), self.job)

    def test_rejects_unknown_fields(self):
        with self.assertRaises(ValueError):
            self.parse(output="other")

    def test_rejects_bad_version(self):
        for value in (0, True, "1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.parse(version=value)

    def test_rejects_unknown_mode(self):
        with self.assertRaises(ValueError):
            self.parse(mode="other")

    def test_rejects_invalid_name(self):
        for name in ("", "space separated", "bad/name", "a" * 65):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.parse(name=name)

    def test_rejects_bad_brief(self):
        for brief in ("", 7, "a" * 1001, "a\nb", "\ud800"):
            with self.subTest(brief=brief), self.assertRaises(ValueError):
                self.parse(brief=brief)

    def test_rejects_duplicate_fields_and_oversized_input(self):
        for raw in (b'{"version":1,"version":1}', b" " * 8193, b"\xff"):
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                load_job(io.BytesIO(raw))

    def test_full_is_opt_in(self):
        with self.assertRaisesRegex(ValueError, "operator opt-in"):
            execute(self.parse(mode="full"))

    def test_receipt_and_exact_arguments(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dest = root / "renders" / "demo"
            def render(*args, **kwargs):
                self.assertTrue(dest.is_dir())
                for name in ("Orbit.blend", "job.json"):
                    (dest / name).touch()
                return subprocess.CompletedProcess([], 0)
            brief = "- test ordinary text"
            with patch("agent_job.subprocess.run", side_effect=render) as invoke:
                result = execute(self.parse(brief=brief), root=root)
            self.assertEqual(result["files"]["Orbit.blend"], "renders/demo/Orbit.blend")
            self.assertEqual(invoke.call_args.args[0],
                             [sys.executable, str(root / "run.py"), "build",
                              "demo", "--", brief])

    def test_rejects_existing_job_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "renders" / "demo").mkdir(parents=True)
            with patch("agent_job.subprocess.run") as invoke:
                with self.assertRaisesRegex(ValueError, "fresh name"):
                    execute(self.job, root=root)
            invoke.assert_not_called()

    def test_no_receipt_if_expected_asset_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch("agent_job.subprocess.run",
                       return_value=subprocess.CompletedProcess([], 0)):
                with self.assertRaises(RuntimeError):
                    execute(self.job, root=Path(directory))


if __name__ == "__main__":
    unittest.main()
