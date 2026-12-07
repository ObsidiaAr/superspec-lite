import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from superspec_lite.cli import main, NAMES
import os

class TestCLI(unittest.TestCase):
    def test_add_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(main(["add", tmp]), 0)
            for name in NAMES:
                self.assertTrue((Path(tmp)/".agents"/"skills"/name/"SKILL.md").is_file())
            self.assertEqual(main(["add", tmp]), 1)
    def test_init_mocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path.cwd()
            try:
                os.chdir(tmp)
                def fake(args, cwd):
                    self.assertEqual(args[:3], ["specify", "init", "Demo"])
                    (cwd/"Demo").mkdir()
                with patch("superspec_lite.cli.run_command", side_effect=fake):
                    self.assertEqual(main(["init", "Demo"]), 0)
                self.assertEqual(main(["init", "Demo"]), 1)
                self.assertEqual(main(["init", "../escape"]), 1)
            finally: os.chdir(old)
