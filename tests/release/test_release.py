import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from zipfile import ZipFile

from scripts import modio, package_mod, version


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

    def test_layouts_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'mod.zip'
            package_mod.package(path)
            prefix = 'isnightmaredream_smart_line_namer/'
            with ZipFile(path) as github:
                self.assertIn(prefix + '_metadata/modinfo.json', github.namelist())
                self.assertIn(b'MIT License', github.read(prefix + 'content/gui/slm_network.lua'))
                revision = json.loads(github.read(prefix + 'mod.json'))['revision']
            package_mod.package(path, modio=True)
            previous = path.read_bytes()
            package_mod.package(path, modio=True)
            self.assertEqual(previous, path.read_bytes())
            with ZipFile(path) as archive:
                self.assertEqual(json.loads(archive.read('mod.json'))['revision'], revision)
                manifest = json.loads(archive.read('_content.json'))
                expected = {'content/' + p for p in manifest['files']}
                self.assertEqual(
                    set(archive.namelist()), expected | {'_content.json', 'mod.json', 'strings.json'}
                )


class ModioTests(unittest.TestCase):
    def setUp(self):
        self.payload = b'archive'
        self.file = {
            'id': 42,
            'mod_id': modio.MOD_ID,
            'filehash': {'md5': hashlib.md5(self.payload, usedforsecurity=False).hexdigest()},
            'version': '0.6.0',
            'virus_status': 1,
            'virus_positive': 0,
            'platforms': [{'platform': 'windows', 'status': 1}],
        }
        self.mod = {'id': modio.MOD_ID, 'platforms': [{'platform': 'windows', 'modfile_live': 41}]}
        self.live = {'id': modio.MOD_ID, 'platforms': [{'platform': 'windows', 'modfile_live': 42}]}
        self.api = Mock()

    def publish(self, file_id=None, **options):
        return modio.publish(self.api, '0.6.0', self.payload, 'Changes', file_id, **options)

    def writes(self):
        return [c for c in self.api.call_args_list if c.args[0] != 'GET']

    def test_stage_is_inactive_and_does_not_update_metadata(self):
        self.api.side_effect = [self.mod, {'data': [], 'result_total': 0}, {'id': 42}, self.file, self.mod]
        self.assertIn('42', self.publish(description=True, screenshots=True))
        (upload,) = self.writes()
        self.assertEqual(upload.args, ('POST', '/files'))
        self.assertEqual(upload.kwargs['data']['active'], 'false')
        self.assertEqual(upload.kwargs['data']['platforms[]'], 'windows')

    def test_stage_retry_reuses_existing_file(self):
        self.api.side_effect = [self.mod, {'data': [self.file], 'result_total': 1}, self.file, self.mod]
        self.publish()
        self.assertFalse(self.writes())

    def test_duplicate_version_with_different_contents_fails(self):
        self.file['filehash']['md5'] = 'mismatch'
        self.api.side_effect = [self.mod, {'data': [self.file], 'result_total': 1}]
        with self.assertRaises(modio.ReleaseError):
            self.publish()
        self.assertFalse(self.writes())

    def test_activation_checks_scan_approval_and_version(self):
        for change in (
            {'virus_status': 2},
            {'virus_positive': 1},
            {'platforms': []},
            {'platforms': self.file['platforms'] + [{'platform': 'linux', 'status': 1}]},
            {'version': '0.5.0'},
            {'id': 41},
        ):
            with self.subTest(change=change):
                self.api.side_effect = [self.mod, self.file | change]
                with self.assertRaises(modio.ReleaseError):
                    self.publish(42)
                self.assertFalse(self.writes())

    def test_activation_then_metadata(self):
        self.api.side_effect = [self.mod, self.file, {}, self.live, {}, {}]
        self.publish(42, description=True, screenshots=True)
        activate, edit, media = self.writes()
        self.assertEqual(activate.args, ('PUT', '/files/42'))
        self.assertEqual(activate.kwargs['data'], {'active': 'true'})
        self.assertIn('description', edit.kwargs['files'])
        self.assertEqual(media.kwargs['data'], {'sync': 'true'})

    def test_activation_retry_does_not_reactivate(self):
        self.api.side_effect = [self.live, self.file]
        self.publish(42)
        self.assertFalse(self.writes())

    def test_failure_does_not_log_credentials(self):
        with patch('scripts.modio.requests.request', side_effect=modio.requests.Timeout('secret')):
            with self.assertRaises(modio.ReleaseError) as error:
                modio.request('GET', 'https://example.org')
            self.assertNotIn('secret', str(error.exception))
