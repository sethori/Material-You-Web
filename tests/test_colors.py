import colorsys
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
RUNTIME = shutil.which('node') or shutil.which('deno')

def run():
    source = (ROOT/'extension/colors.js').read_text()
    script = f'const SOURCE = {json.dumps(source)};\n' + (ROOT/'tests/test_colors.js').read_text()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'run.js'
        path.write_text(script)
        command = [RUNTIME, 'run', path] if RUNTIME.endswith('deno') else [RUNTIME, path]
        return json.loads(subprocess.run(command, check=True, capture_output=True, text=True).stdout)

def hue(hexcolor):
    return colorsys.rgb_to_hls(*(v/255 for v in bytes.fromhex(hexcolor[1:])))[0] * 360

@unittest.skipUnless(RUNTIME, 'needs Node or Deno')
class ColorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run()

    def test_grays_land_on_kde_roles(self):
        for mode in ('dark', 'light'):
            out, p = self.result[mode]['map'], self.result[mode]['palette']
            self.assertEqual(out['#ffffff']['background'], p['bg'])
            self.assertEqual(out['#eeeeee']['background'], p['surface'])
            self.assertEqual(out['#666666']['text'], p['muted'])
            self.assertEqual(out['#000000']['text'], p['text'])

    def test_links_use_the_accent_when_readable(self):
        for mode in ('dark', 'light'):
            self.assertEqual(self.result[mode]['link'], self.result[mode]['palette']['accent'])
            self.assertGreaterEqual(self.result[mode]['visitedContrast'], 4.5)
        self.assertEqual(self.result['weakLink'], '#00668a')

    def test_status_colors_stay_recognizable(self):
        for mode in ('dark', 'light'):
            for kind in ('background', 'text'):
                out = self.result[mode]['map']
                self.assertTrue(min(hue(out['#d93025'][kind]), 360 - hue(out['#d93025'][kind])) < 25)
                self.assertTrue(90 < hue(out['#1f883d'][kind]) < 170)

    def test_dark_text_is_readable(self):
        for hexcolor, out in self.result['dark']['map'].items():
            self.assertGreaterEqual(out['onBg'], 4.5, hexcolor)
            if hexcolor not in ('#808080', '#666666', '#cccccc'):
                self.assertGreaterEqual(out['white'], 4.5, hexcolor)

    def test_light_colored_text_and_buttons_are_readable(self):
        for hexcolor in ('#1a73e8', '#0969da', '#1f883d', '#ff4500', '#d93025', '#8250df'):
            out = self.result['light']['map'][hexcolor]
            self.assertGreaterEqual(out['onBg'], 4.5, hexcolor)
            self.assertGreaterEqual(out['white'], 4.5, hexcolor)

    def test_alpha_is_kept(self):
        self.assertEqual(self.result['dark']['alpha'], 'rgba(11, 15, 16, 0.5)')

if __name__ == '__main__':
    unittest.main()
