import tempfile
import unittest
from pathlib import Path
from cook import build_command

class CookTests(unittest.TestCase):
    def test_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            editor = root / 'Engine/Binaries/Win64/UnrealEditor-Cmd.exe'
            editor.parent.mkdir(parents=True)
            editor.touch()
            project = root / 'My Game.uproject'
            project.write_text('{}')
            command = build_command(root, project, 'Windows')
            self.assertEqual(command[1], str(project.resolve()))
            self.assertIn('-run=Cook', command)
            self.assertIn('-TargetPlatform=Windows', command)

    def test_missing_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                build_command(tmp, Path(tmp)/'missing.uproject', 'Windows')
