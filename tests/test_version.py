import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import version as v  # noqa: E402


class TestVersion(unittest.TestCase):
    def test_first_release(self):
        self.assertEqual(v.next_version([]), (1, 0, 1))
        self.assertEqual(v.next_version(["junk", "release-1"]), (1, 0, 1))

    def test_patch_bump(self):
        self.assertEqual(v.bump((1, 0, 1)), (1, 0, 2))

    def test_patch_rollover(self):
        self.assertEqual(v.bump((1, 0, 9)), (1, 1, 0))

    def test_minor_rollover(self):
        self.assertEqual(v.bump((1, 9, 9)), (2, 0, 0))

    def test_two_part_tag(self):
        self.assertEqual(v.parse_tag("v1.2"), (1, 2, 0))
        self.assertEqual(v.next_version(["v1.2"]), (1, 2, 1))

    def test_highest_tag_wins(self):
        tags = ["v1.0.9", "v1.10.0", "v1.2.3", "v2.0"]
        self.assertEqual(v.latest(tags), ((2, 0, 0), "v2.0"))
        self.assertEqual(v.next_version(tags), (2, 0, 1))

    def test_numeric_not_lexical(self):
        self.assertEqual(v.next_version(["v1.0.9", "v1.1.0"]), (1, 1, 1))

    def test_fmt(self):
        self.assertEqual(v.fmt((1, 2, 3)), "1.2.3")

    def test_stamp_changes_only_the_version(self):
        text = v.MANIFEST.read_text()
        before, after = json.loads(text), json.loads(v.stamp_text(text, "1.2.3"))
        self.assertEqual(after.pop("version"), "1.2.3")
        before.pop("version")
        self.assertEqual(after, before)

    def test_stamp_needs_exactly_one_version(self):
        with self.assertRaises(ValueError):
            v.stamp_text("{}", "1.2.3")


if __name__ == "__main__":
    unittest.main()
