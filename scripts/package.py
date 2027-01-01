#!/usr/bin/env python3
"""Build dist/Material-You-Web.zip and dist/SHA256SUMS from the working tree."""
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent
NAME = "Material-You-Web"
FILES = ["README.md", "LICENSE", "preview.png", "install.py", "palette.py", "vendor.py", "smoke_test.py"]


def main():
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    target = dist / f"{NAME}.zip"
    files = [ROOT / name for name in FILES]
    files += sorted(p for p in (ROOT / "extension").rglob("*") if p.is_file())
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, Path(NAME) / path.relative_to(ROOT))
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    (dist / "SHA256SUMS").write_text(f"{digest}  {target.name}\n")
    print(target)


if __name__ == "__main__":
    main()
