import tempfile
import unittest
from pathlib import Path
from discover import discover

class DiscoveryTests(unittest.TestCase):
    def test_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            engine = root / 'UE_5.2'
            editor = engine / 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
            editor.parent.mkdir(parents=True)
            editor.touch()
            (root / 'UE_invalid').mkdir()
            self.assertEqual(discover([root, engine]), [str(engine.resolve())])
