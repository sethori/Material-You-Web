import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestInstall(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.profile = Path(tmp.name)
        self.target = self.profile / "NativeMessagingHosts/local.material_you_web.json"

    def run_install(self, *args):
        return subprocess.run(
            [sys.executable, ROOT / "install.py", "--profile-root", self.profile, *args],
            capture_output=True, text=True).returncode

    def move_registration(self, **changes):
        data = json.loads(self.target.read_text())
        data.update(changes)
        self.target.write_text(json.dumps(data))

    def test_install_twice_then_remove(self):
        self.assertEqual(self.run_install(), 0)
        self.assertEqual(self.run_install(), 0)
        self.assertEqual(json.loads(self.target.read_text())["path"], str(ROOT / "palette.py"))
        self.assertEqual(self.run_install("--remove"), 0)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.run_install("--remove"), 0)

    def test_moved_folder_is_updated(self):
        self.run_install()
        self.move_registration(path="/old/copy/palette.py")
        self.assertEqual(self.run_install(), 0)
        self.assertEqual(json.loads(self.target.read_text())["path"], str(ROOT / "palette.py"))

    def test_moved_folder_can_be_removed(self):
        self.run_install()
        self.move_registration(path="/old/copy/palette.py")
        self.assertEqual(self.run_install("--remove"), 0)
        self.assertFalse(self.target.exists())

    def test_foreign_registration_is_left_alone(self):
        self.run_install()
        self.move_registration(allowed_origins=["chrome-extension://other/"])
        foreign = self.target.read_text()
        for content in (foreign, "not json", "[]"):
            self.target.write_text(content)
            for args in ((), ("--remove",)):
                self.assertNotEqual(self.run_install(*args), 0)
                self.assertEqual(self.target.read_text(), content)


if __name__ == "__main__":
    unittest.main()
