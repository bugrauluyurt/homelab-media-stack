import runpy
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


class RommBackupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.gallery_config = self.root / 'config/romm'
        self.gallery_config.mkdir(parents=True)
        self.stage = self.root / 'staged'
        stub = types.ModuleType('stack_env')
        stub.CONFIG, stub.REPO, stub.STATE, stub.STORAGE = (
            self.gallery_config.parent, self.root, self.root / 'state', self.root)
        stub.ENV = {'STACK_USER': 'root'}
        stub.enabled_services = lambda: []
        with patch.dict(sys.modules, stack_env=stub):
            self.backup = runpy.run_path(str(ROOT / 'scripts/stack-backup'))['stage_romm']
        (self.root / 'compose.romm.yml').touch()

    def test_absent_install_does_not_call_docker(self):
        with patch('subprocess.run') as run:
            self.assertFalse(self.backup(self.stage))
        run.assert_not_called()
        self.assertFalse(self.stage.exists())

    def test_dumps_database_and_copies_only_artwork_and_assets(self):
        (self.gallery_config / 'app.env').touch()

        def docker(command, **kwargs):
            if 'ps' in command:
                return subprocess.CompletedProcess(command, 0, stdout=f'{command[-1]}-id\n')
            if command[:2] == ['docker', 'exec']:
                self.assertEqual(command[2], 'romm-db-id')
                self.assertIn('--single-transaction', command[-1])
                kwargs['stdout'].write(b'-- test database dump\n')
            return subprocess.CompletedProcess(command, 0)

        with patch('subprocess.run', side_effect=docker) as run:
            self.assertTrue(self.backup(self.stage))
        copies = [call.args[0][2] for call in run.call_args_list if call.args[0][:2] == ['docker', 'cp']]
        self.assertEqual(copies, ['romm-id:/romm/resources/.', 'romm-id:/romm/assets/.'])
        self.assertEqual((self.stage / 'database.sql').read_bytes(), b'-- test database dump\n')

    def test_partial_install_cannot_silently_succeed(self):
        (self.gallery_config / 'app.env').touch()
        with patch('subprocess.run', side_effect=[subprocess.CompletedProcess([], 0, stdout='gallery\n'),
                                                 subprocess.CompletedProcess([], 0, stdout='')]):
            with self.assertRaisesRegex(RuntimeError, 'needs both'):
                self.backup(self.stage)
        self.assertFalse(self.stage.exists())
