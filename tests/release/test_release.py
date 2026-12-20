import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from scripts import package_mod, version


class ReleaseTests(unittest.TestCase):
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
            prefix = 'isnightmaredream_smart_line_namer/'
            with ZipFile(path) as github:
                self.assertIn(prefix + '_metadata/modinfo.json', github.namelist())
                self.assertIn(b'MIT License', github.read(prefix + 'content/gui/slm_network.lua'))
                revision = json.loads(github.read(prefix + 'mod.json'))['revision']
                self.assertEqual(revision, json.loads(Path('mod.json').read_text())['revision'])
            previous = path.read_bytes()
            package_mod.package(path)
            self.assertEqual(previous, path.read_bytes())
