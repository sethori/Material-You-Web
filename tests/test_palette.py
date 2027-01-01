from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import palette

SCHEME = """[Colors:Button]
BackgroundNormal=#192123
[Colors:Selection]
BackgroundNormal=#9fcede
ForegroundNormal=19,70,83
[Colors:View]
BackgroundNormal=#0b0f10
ForegroundInactive=#6d777b
ForegroundLink=#46A8D6
ForegroundNormal=#dde7eb
ForegroundVisited=#B489F3
[Colors:Window]
BackgroundAlternate=#1c2528
BackgroundNormal=#141b1d
ForegroundNormal=#a3adb1
"""

class PaletteTests(unittest.TestCase):
    def read(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'scheme'
            path.write_text(text)
            return palette.palette(path)

    def test_roles(self):
        self.assertEqual(self.read(SCHEME), dict(
            bg='#0b0f10', text='#dde7eb', surface='#141b1d', high='#192123', highest='#1c2528',
            muted='#a3adb1', outline='#6d777b', link='#46a8d6', visited='#b489f3',
            accent='#9fcede', onAccent='#134653'))

    def test_rejects_anything_but_colors(self):
        with self.assertRaises(ValueError):
            self.read(SCHEME.replace('#9fcede', 'red;}'))

if __name__ == '__main__':
    unittest.main()
