#!/usr/bin/env python3
"""Decide whether a push to main needs a release.

Compares HEAD with the latest release tag, not the previous commit, so a
change whose release build failed is still released by a later push. Only
documents changing means no release. Anything uncertain means release.

Documents are Markdown files, LICENSE files and images used only by the
README, unless scripts/package.py puts them in the download.

Prints the reason. In GitHub Actions it also writes the `release` output
(true or false) and shows the reason on the run page.
"""
import os
import subprocess
import sys
from pathlib import Path, PurePosixPath

import package
import version

ROOT = Path(__file__).resolve().parent.parent
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, check=True,
                          capture_output=True, text=True).stdout


def readme_only_image(root, path):
    """True if README.md shows the image and no non-Markdown file mentions it."""
    users = git(root, "grep", "-lzF", "-e", PurePosixPath(path).name, "HEAD", "--")
    names = {u.split(":", 1)[1] for u in users.split("\0") if u}
    return "README.md" in names and all(n.endswith(".md") for n in names)


def is_document(root, path):
    if package.is_packaged(path):
        return False
    p = PurePosixPath(path)
    if p.suffix.lower() == ".md" or p.name == "LICENSE":
        return True
    return p.suffix.lower() in IMAGES and readme_only_image(root, path)


def decide(root=ROOT):
    """(release needed, reason) for HEAD of the repository at root."""
    try:
        top = version.latest(git(root, "tag", "--list").split())
        if top is None:
            return True, "Releasing: there is no earlier release tag."
        tag = top[1]
        # --no-renames lists both names, so moving code to a .md file counts.
        out = git(root, "diff", "--name-only", "--no-renames", "-z",
                  f"refs/tags/{tag}", "HEAD", "--")
        changed = [p for p in out.split("\0") if p]
        other = [p for p in changed if not is_document(root, p)]
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        return True, f"Releasing: could not compare with the last release ({error})."
    if other:
        more = f" and {len(other) - 5} more" if len(other) > 5 else ""
        return True, f"Releasing: changed since {tag}: {', '.join(other[:5])}{more}."
    if changed:
        return False, (f"No release: only documents changed since {tag} "
                       f"({', '.join(changed)}).")
    return False, f"No release: nothing changed since {tag}."


def main():
    release, reason = decide()
    print(reason)
    if os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::notice title=Release check::{reason}")
    for name, text in (("GITHUB_STEP_SUMMARY", reason),
                       ("GITHUB_OUTPUT", f"release={str(release).lower()}")):
        if os.environ.get(name):
            with open(os.environ[name], "a") as f:
                f.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
