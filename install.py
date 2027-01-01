#!/usr/bin/env python3
"""Register the palette reader for this unpacked extension."""
import argparse
import base64
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = 'local.material_you_web'

def extension_id():
    key = json.loads((ROOT/'extension/manifest.json').read_text())['key']
    digest = hashlib.sha256(base64.b64decode(key)).hexdigest()[:32]
    return ''.join(chr(97 + int(c, 16)) for c in digest)

def is_ours(target, registration):
    """True if target registers this extension, from this folder or another copy."""
    try:
        found = json.loads(target.read_text())
        return (found['name'] == NAME
                and found['allowed_origins'] == registration['allowed_origins']
                and Path(found['path']).name == 'palette.py')
    except (ValueError, KeyError, TypeError):
        return False

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile-root', type=Path, default=Path.home()/'.config/net.imput.helium')
    parser.add_argument('--remove', action='store_true', help='unregister the palette reader')
    args = parser.parse_args()
    ext_id = extension_id()
    host = ROOT/'palette.py'
    registration = {
        'name': NAME, 'description': 'Read KDE colors for Material You Web',
        'path': str(host), 'type': 'stdio',
        'allowed_origins': [f'chrome-extension://{ext_id}/']
    }
    target = args.profile_root/'NativeMessagingHosts'/f'{NAME}.json'
    if target.exists() and not is_ours(target, registration):
        raise SystemExit(f'Not changing {target}: it does not belong to Material You Web.')
    if args.remove:
        target.unlink(missing_ok=True)
        print('Removed', target)
    else:
        host.chmod(0o755)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(registration, indent=2))
        print(ext_id, target)

if __name__ == '__main__':
    main()
