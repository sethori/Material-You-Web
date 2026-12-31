#!/usr/bin/env python3
"""Register the palette reader for this unpacked extension."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--profile-root', type=Path, default=Path.home()/'.config/net.imput.helium')
parser.add_argument('--remove', action='store_true')
args = parser.parse_args()
key = json.loads((root/'extension/manifest.json').read_text())['key']
digest = hashlib.sha256(base64.b64decode(key)).hexdigest()[:32]
ext_id = ''.join(chr(97 + int(c, 16)) for c in digest)
name = 'local.material_you_web'
host = root/'palette.py'
registration = {
    'name': name, 'description': 'Read KDE colors for Material You Web',
    'path': str(host), 'type': 'stdio',
    'allowed_origins': [f'chrome-extension://{ext_id}/']
}
target = args.profile_root/'NativeMessagingHosts'/f'{name}.json'
if target.exists() and json.loads(target.read_text()) != registration:
    raise SystemExit(f'Existing registration differs at {target}')
if args.remove:
    target.unlink(missing_ok=True)
else:
    host.chmod(0o755)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(registration, indent=2))
    print(ext_id, target)
