#!/usr/bin/env python3
"""Repo versioning: versions come from git tags, never edited by hand.

Each part of MAJOR.MINOR.PATCH counts 0-9 and rolls over into the part on
its left: 1.0.9 -> 1.1.0, 1.9.9 -> 2.0.0. The first release is 1.0.1.

Commands:
  version.py current        latest vX.Y.Z tag as X.Y.Z (empty if none)
  version.py current-tag    latest tag name as written (empty if none)
  version.py next           next version to release
  version.py stamp X.Y.Z    write X.Y.Z into extension/manifest.json
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "extension" / "manifest.json"
FIRST = (1, 0, 1)
TAG_RE = re.compile(r"^v(\d+)\.(\d+)(?:\.(\d+))?$")


def parse_tag(tag):
    """'v1.2.3' -> (1, 2, 3); 'v1.2' -> (1, 2, 0); anything else -> None."""
    m = TAG_RE.match(tag.strip())
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)


def bump(version):
    major, minor, patch = version
    patch += 1
    if patch > 9:
        patch, minor = 0, minor + 1
    if minor > 9:
        minor, major = 0, major + 1
    return major, minor, patch


def latest(tags):
    """Highest (version, tag) among tags, or None."""
    parsed = [(v, t) for t in tags if (v := parse_tag(t)) is not None]
    return max(parsed) if parsed else None


def next_version(tags):
    top = latest(tags)
    return FIRST if top is None else bump(top[0])


def fmt(version):
    return ".".join(str(p) for p in version)


def stamp_text(text, version):
    """Replace only the version value, leaving the key and layout untouched."""
    new, count = re.subn(r'("version"\s*:\s*")[^"]*(")',
                         lambda m: m.group(1) + version + m.group(2), text)
    if count != 1:
        raise ValueError(f"expected one version field, found {count}")
    return new


def git_tags():
    out = subprocess.run(["git", "tag", "--list"], cwd=ROOT, check=True,
                         capture_output=True, text=True).stdout
    return out.split()


def main(argv):
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    cmd = argv[0]
    if cmd == "current":
        top = latest(git_tags())
        print(fmt(top[0]) if top else "")
    elif cmd == "current-tag":
        top = latest(git_tags())
        print(top[1] if top else "")
    elif cmd == "next":
        print(fmt(next_version(git_tags())))
    elif cmd == "stamp" and len(argv) == 2:
        if not re.fullmatch(r"\d+\.\d+\.\d+", argv[1]):
            print(f"not a version: {argv[1]}", file=sys.stderr)
            return 2
        MANIFEST.write_text(stamp_text(MANIFEST.read_text(), argv[1]))
    else:
        print(__doc__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
