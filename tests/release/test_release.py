import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from scripts import package_mod, version

from stand.runtime import STAND, runtime

MOD_ID = 'isnightmaredream_smart_line_namer'


class ReleaseTests(unittest.TestCase):
    def test_previous_release_in_git_history(self):
        script = Path(version.__file__).resolve()
        with tempfile.TemporaryDirectory() as directory:

            def git(*args):
                subprocess.run(['git', *args], cwd=directory, check=True, capture_output=True)

            git('init', '-b', 'main')
            git('config', 'user.name', 'Release Test')
            git('config', 'user.email', 'test@example.org')
            git('config', 'commit.gpgsign', 'false')
            git('commit', '--allow-empty', '-m', 'Stable')
            git('tag', 'v1.10.0')
            git('switch', '-c', 'other')
            git('commit', '--allow-empty', '-m', 'Unmerged')
            git('tag', 'v3.0.0')
            git('switch', 'main')
            git('commit', '--allow-empty', '-m', 'Preview')
            git('tag', 'v2.0.0-rc1')
            git('tag', 'v1.9.0')
            git('commit', '--allow-empty', '-m', 'Current')
            git('tag', 'v2.0.0')
            previous = subprocess.check_output(['python3', script, '--previous'], cwd=directory, text=True)
            self.assertEqual(previous.strip(), 'v1.10.0')

    def test_prepare_and_verify_tag_without_reformatting_mod_json(self):
        source = '{"revision": 8, "options": [1, 2]}\n'
        with (
            patch.object(version, 'git', side_effect=['v0.5.0', source, '']),
            patch.object(version, 'Path') as path,
        ):
            path.return_value.read_text.return_value = source
            self.assertEqual(version.prepare('minor'), 'v0.6.0')
            updated = path.return_value.write_text.call_args.args[0]
            self.assertEqual(updated, source.replace('8', '9'))
        with (
            patch.object(version, 'git', side_effect=['v0.5.0', source] * 2),
            patch.object(version, 'Path') as path,
        ):
            path.return_value.read_text.side_effect = [updated, source]
            self.assertEqual(version.prepare(None, 'v0.6.0'), 'v0.6.0')
            with self.assertRaises(ValueError):
                version.prepare(None, 'v0.6.0')
            path.return_value.write_text.assert_not_called()

    def test_version_bumps(self):
        for kind, expected in [('patch', 'v0.5.3'), ('minor', 'v0.6.0'), ('major', 'v1.0.0')]:
            self.assertEqual(version.bump('v0.5.2', kind), expected)

    def test_release_layout_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'mod.zip'
            package_mod.package(path)
            prefix = MOD_ID + '/'
            with ZipFile(path) as github:
                expected = {
                    'mod.json',
                    'strings.json',
                    '_metadata/modinfo.json',
                    '_metadata/0.png',
                    'content/game_mechanics/slnamer/slnamer.gs.lua',
                    'content/gui/smart_line_manager.res.lua',
                    'content/gui/smart_line_manager.css.lua',
                    'content/gui/smart_line_manager.script.tl',
                    'content/gui/line_vehicle_mgmt/auto_rename/schemes/scheme_slnamer.res.lua',
                    'content/gui/line_vehicle_mgmt/auto_rename/scheme_components/scheme_component_slnamer_name.res.lua',
                }
                expected.update(p.as_posix() for p in Path('_metadata').glob('*.png'))
                expected.update(p.as_posix() for p in Path('content').rglob('*') if p.is_file())
                self.assertCountEqual(github.namelist(), [prefix + name for name in expected])
                self.assertIn(b'MIT License', github.read(prefix + 'content/gui/slm_network.lua'))
                revision = json.loads(github.read(prefix + 'mod.json'))['revision']
                self.assertEqual(revision, json.loads(Path('mod.json').read_text())['revision'])
            previous = path.read_bytes()
            package_mod.package(path)
            self.assertEqual(previous, path.read_bytes())

    def test_packaged_network_and_manager_load(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'mod.zip'
            package_mod.package(path)
            with ZipFile(path) as archive:
                archive.extractall(directory)
            content = Path(directory) / MOD_ID / 'content'
            network = runtime(teal=True)
            network.globals().content_root = str(content)
            network.globals().line_count = 1
            network.globals().line_colors = 2
            game = network.execute((STAND / 'network.lua').read_bytes())
            game.tick()
            self.assertEqual(game.rename(1), 'York · Bus 01: Center — North')

            manager = runtime()
            manager.globals().content_root = str(content)
            ui = manager.execute((STAND / 'groups.lua').read_bytes())
            self.assertLess(ui.render(None).rowKeys[1], 0)
