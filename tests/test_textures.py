import tempfile
import unittest
from pathlib import Path
from textures import scan

class TextureTests(unittest.TestCase):
    def test_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a.png').write_bytes(b'test')
            (root / 'b.tga').write_bytes(b'test')
            (root / 'ignore.txt').write_bytes(b'test')
            result = scan(root)
            self.assertEqual(len(result['textures']), 2)
            self.assertEqual(result['duplicates'], [['a.png', 'b.tga']])
