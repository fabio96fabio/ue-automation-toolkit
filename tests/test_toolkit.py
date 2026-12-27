import tempfile
import unittest
import zipfile
from pathlib import Path
from ue_toolkit import inventory, analyze, backup, verify_backup

class ToolkitTests(unittest.TestCase):
    def test_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'Content').mkdir()
            (root / 'Game.uproject').write_text('{}')
            (root / 'Content/A.uasset').write_bytes(b'asset')
            self.assertEqual(inventory(root), [{'path':'Content/A.uasset','bytes':5}])
            out = root / 'backup.zip'
            self.assertEqual(backup(root, out), 2)
            with zipfile.ZipFile(out) as z:
                self.assertEqual(z.read('Content/A.uasset'), b'asset')
            with self.assertRaises(FileExistsError):
                backup(root, out)
    def test_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp)/'game.log'
            log.write_text('Log: OK\nLog: Warning: test\nLog: Error: failure')
            self.assertEqual([x['line'] for x in analyze(log)], [2,3])

    def test_backup_failure_removes_partial_archive(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'Game.uproject').write_text('{}')
            out = root / 'backup.zip'
            with patch('zipfile.ZipFile.write', side_effect=OSError('disk error')):
                with self.assertRaises(OSError):
                    backup(root, out)
            self.assertFalse(out.exists())

    def test_existing_backup_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / 'backup.zip'
            out.write_bytes(b'original')
            with self.assertRaises(FileExistsError):
                backup(root, out)
            self.assertEqual(out.read_bytes(), b'original')

    def test_verify_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'Game.uproject').write_text('{}')
            out = root / 'backup.zip'
            backup(root, out)
            self.assertEqual(verify_backup(out), {'valid': True, 'files': 1, 'first_corrupt_file': None})
