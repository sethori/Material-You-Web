import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import package  # noqa: E402
import release_check  # noqa: E402


class TestReleaseCheck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.commit({"palette.py": "1", "AGENTS.md": "1", "README.md": "![x](docs/shot.png)",
                     "docs/shot.png": "1", "extension/apply.js": "1"})
        self.git("tag", "v1.0.9")

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                        "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args],
                       cwd=self.root, check=True, capture_output=True)

    def commit(self, files):
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.git("add", "-A")
        self.git("commit", "-qm", "change")

    def check(self, expected):
        release, reason = release_check.decide(self.root)
        self.assertEqual(release, expected, reason)
        return reason

    def test_documents_only(self):
        self.commit({"AGENTS.md": "2", "docs/guide.md": "new", "docs/shot.png": "2"})
        self.assertIn("only documents changed since v1.0.9", self.check(False))

    def test_code_only(self):
        self.commit({"palette.py": "2"})
        self.assertIn("palette.py", self.check(True))

    def test_both(self):
        self.commit({"palette.py": "2", "AGENTS.md": "2"})
        self.check(True)

    def test_documents_merge_after_unreleased_code(self):
        self.commit({"palette.py": "2"})
        self.git("checkout", "-qb", "docs")
        self.commit({"AGENTS.md": "2"})
        self.git("checkout", "-q", "-")
        self.git("merge", "-q", "--no-ff", "-m", "merge", "docs")
        self.assertIn("palette.py", self.check(True))

    def test_no_earlier_tag(self):
        self.git("tag", "-d", "v1.0.9")
        self.git("tag", "not-a-release")
        self.commit({"AGENTS.md": "2"})
        self.assertIn("no earlier release tag", self.check(True))

    def test_compares_with_highest_version(self):
        self.commit({"palette.py": "2"})
        self.git("tag", "v1.1.0")
        self.commit({"AGENTS.md": "2"})
        self.assertIn("v1.1.0", self.check(False))

    def test_nothing_changed(self):
        self.assertIn("nothing changed", self.check(False))

    def test_failed_comparison_releases(self):
        (self.root / ".git" / "HEAD").write_text("ref: refs/heads/missing\n")
        self.assertIn("could not compare", self.check(True))

    def test_shipped_documents_release(self):
        for name in ("README.md", "LICENSE", "preview.png", "extension/notes.md",
                     "extension/vendor/LICENSE"):
            with self.subTest(name):
                self.assertFalse(release_check.is_document(self.root, name))

    def test_image_used_elsewhere_releases(self):
        self.commit({"tests/page.html": "shot.png"})
        self.git("tag", "v1.1.0")
        self.commit({"docs/shot.png": "2"})
        self.check(True)

    def test_unreferenced_image_releases(self):
        self.commit({"other.png": "1"})
        self.check(True)

    def test_code_renamed_to_markdown_releases(self):
        self.git("mv", "palette.py", "palette.md")
        self.commit({})
        self.check(True)

    def test_every_packaged_file_is_recognised(self):
        for path in package.packaged_files():
            self.assertTrue(package.is_packaged(path.relative_to(package.ROOT).as_posix()))


if __name__ == "__main__":
    unittest.main()
