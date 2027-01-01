"""Rebuild the bundled MIT engine from verified Dark Reader 4.9.135."""
import base64
import hashlib
import io
from pathlib import Path
import tarfile
from urllib.request import urlopen

url = 'https://registry.npmjs.org/darkreader/-/darkreader-4.9.135.tgz'
digest = 'h/gmS/KzY8HgmsgOSFh7ssJnsC5ymuhIwZqxksPKCS1K400OUJyjDPZN1L2YIrzX+oezhVUNnCDZPfmPUvdJNA=='
dest = Path(__file__).resolve().parent/'extension/vendor'
data = urlopen(url, timeout=30).read()
if hashlib.sha512(data).digest() != base64.b64decode(digest):
    raise ValueError('Unexpected package checksum')
with tarfile.open(fileobj=io.BytesIO(data)) as archive:
    (dest/'LICENSE').write_bytes(archive.extractfile('package/LICENSE').read())
    js = archive.extractfile('package/darkreader.js').read().decode().replace('\r\n','\n')

# Keep the library's emulated runtime separate from the real extension API.
js = js.replace('if (!window.chrome) {\n        window.chrome = {};\n    }',
                'const chrome = {runtime: {}};')
# Run the upstream stylesheet observer as a static MV3 main-world script.
start = js.index('    function injectProxy(')
end = js.index('    const definedCustomElements', start)
proxy = js[start:end]
js = js[:start] + js[end:]
start = js.index('        const enableStyleSheetsProxy =')
end = js.index('        staticStyleInjector.inject(', start)
js = js[:start] + '''        document.dispatchEvent(new CustomEvent("__darkreader__cleanUp"));
        document.dispatchEvent(new CustomEvent("material-you-web-proxy"));
''' + js[end:]
# Let extension/colors.js choose page colors when apply.js passes theme.mapColor.
def patch(old, new):
    global js
    if js.count(old) != 1:
        raise ValueError('Upstream changed near: ' + old)
    js = js.replace(old, new)
for kind, name in [('background','Background'), ('text','Foreground'), ('border','Border')]:
    head = f'    function _modify{name}Color(rgb, theme) {{\n'
    patch(head, head + f'        if (theme.mapColor) return theme.mapColor("{kind}", rgb);\n')
patch('        "lightSchemeTextColor"\n    ];\n    function getCacheId(',
      '        "lightSchemeTextColor",\n        "paletteKey"\n    ];\n    function getCacheId(')
patch('themeKey += `${prop}="${theme[prop]}" `;\n        }\n',
      'themeKey += `${prop}="${theme[prop]}" `;\n        }\n        themeKey += theme.paletteKey;\n')
(dest/'proxy.js').write_text('''// Dark Reader v4.9.135, MIT. See LICENSE.
(() => {
''' + proxy + '''
    let active = false;
    document.addEventListener("material-you-web-proxy", () => {
        if (active) return;
        active = true;
        injectProxy(true, true);
    });
    document.addEventListener("__darkreader__cleanUp", () => { active = false; });
})();
''')
(dest/'darkreader.js').write_text(js)
