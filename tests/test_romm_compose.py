import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RommComposeTests(unittest.TestCase):
    def test_gallery_can_only_read_roms_and_database_is_private(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith('COMPOSE_')}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            config_root = root / 'config'
            data_root = root / 'data'
            gallery_config = config_root / 'romm'
            gallery_config.mkdir(parents=True)
            # Compose releases differ on whether config validates env_file paths without resolving them.
            for name in ('app.env', 'db.env'):
                (gallery_config / name).touch()
            env.update(DATA_ROOT=str(data_root), CONFIG_ROOT=str(config_root))
            config = json.loads(subprocess.check_output(
                ['docker', 'compose', '--env-file', '.env.example', '-f', 'compose.romm.yml',
                 'config', '--format', 'json'], cwd=ROOT, env=env, text=True))
        self.assertEqual(config['name'], 'homelab-romm')
        gallery, database = (config['services'][name] for name in ('romm', 'romm-db'))
        self.assertNotIn('ports', database)
        self.assertEqual(len(gallery['ports']), 1)
        self.assertEqual(gallery['ports'][0]['host_ip'], '127.0.0.1')
        settings = gallery['environment']
        self.assertEqual(settings['PLAYMATCH_API_ENABLED'], 'true')
        self.assertEqual(settings['ENABLE_SCHEDULED_RESCAN'], 'true')
        self.assertEqual(settings['SCHEDULED_RESCAN_CRON'], '*/30 * * * *')
        mounts = [v for v in gallery['volumes'] if v['type'] == 'bind']
        self.assertEqual(len(mounts), 1)
        self.assertEqual(mounts[0]['source'], str(data_root / 'media/roms'))
        self.assertEqual(mounts[0]['target'], '/romm/library/roms')
        self.assertTrue(mounts[0]['read_only'])
        self.assertFalse(mounts[0]['bind'].get('create_host_path', False))
