"""Stage a Windows release or activate an explicitly confirmed file."""

import hashlib
import json
import os
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import requests

MOD_ID = 6602912
METADATA = Path('_metadata')


class ReleaseError(Exception):
    pass


def request(method, url, **kwargs):
    # Never print a request URL, response body or exception containing credentials.
    try:
        response = requests.request(method, url, timeout=(10, 90), allow_redirects=False, **kwargs)
    except requests.RequestException:
        raise ReleaseError(f'{method} failed; check the remote state before retrying') from None
    if response.status_code not in (200, 201):
        raise ReleaseError(f'mod.io {method} returned HTTP {response.status_code}')
    return response.json()


def connect():
    endpoint = os.environ['MODIO_URL'].strip().removeprefix('https://')
    host = urlsplit('https://' + endpoint).hostname or ''
    if not re.fullmatch(r'([a-z0-9-]+\.)+(modapi\.io|mod\.io)', host):
        raise ReleaseError('Invalid mod.io host')
    base = f'https://{host}/v1/games'
    games = request(
        'GET', base, params={'api_key': os.environ['MODIO_API_KEY'], 'name_id': 'transportfever3'}
    )
    (game_id,) = [int(g['id']) for g in games['data'] if g['name_id'] == 'transportfever3']
    url = f'{base}/{game_id}/mods/{MOD_ID}'

    def api(method, path='', **kwargs):
        headers = {'Authorization': 'Bearer ' + os.environ['MODIO_TOKEN']}
        return request(method, url + path, headers=headers, **kwargs)

    return api


def live_id(mod):
    if mod['id'] != MOD_ID:
        raise ReleaseError('Unexpected mod ID')
    if mod.get('platforms'):
        for platform in mod['platforms']:
            if platform['platform'] == 'windows':
                return platform['modfile_live']
        raise ReleaseError('Cannot identify the Windows release')
    return (mod.get('modfile') or {}).get('id')


def verify(file, version, digest):
    if file['mod_id'] != MOD_ID or file['version'] != version or file['filehash']['md5'] != digest:
        raise ReleaseError('Remote file does not match the release version and ZIP checksum')


def stage(api, version, archive, changelog, digest):
    page = api('GET', '/files', params={'version': version, '_limit': 100})
    if page['result_total'] > len(page['data']):
        raise ReleaseError('Incomplete file list; check mod.io before retrying')
    matches = [f for f in page['data'] if f['version'] == version]
    if len(matches) > 1:
        raise ReleaseError('Multiple files found for this version')
    if matches:
        verify(matches[0], version, digest)
        return int(matches[0]['id'])
    data = {
        'version': version,
        'active': 'false',
        'platforms[]': 'windows',
        'filehash': digest,
        'changelog': escape(changelog).replace('\n', '<br>'),
    }
    files = {'filedata': (f'smart-line-manager-{version}.zip', archive, 'application/zip')}
    created = api('POST', '/files', data=data, files=files)
    return int(created['id'])


def sync_metadata(api, description, screenshots):
    if description:
        info = json.loads((METADATA / 'modinfo.json').read_text(encoding='utf-8'))
        fields = {k: (None, info[k]) for k in ('name', 'summary')}
        fields['description'] = (None, escape(info['description']).replace('\n', '<br>'))
        api('POST', files=fields)
    if screenshots:
        images = sorted(METADATA.glob('*.png'), key=lambda p: int(p.stem))
        if len(images) < 2 or images[0].name != '0.png':
            raise ReleaseError('Expected a logo and at least one screenshot')
        media = {
            'logo' if i == 0 else f'image{i}': (p.name, p.read_bytes(), 'image/png')
            for i, p in enumerate(images)
        }
        api('POST', '/media', files=media, data={'sync': 'true'})


def publish(api, version, archive, changelog, file_id=None, description=False, screenshots=False):
    # The mod.io API specifies MD5 for modfile integrity. CI also verifies the release SHA-256.
    digest = hashlib.md5(archive, usedforsecurity=False).hexdigest()
    before = live_id(api('GET'))
    activate = file_id is not None
    if not activate:
        file_id = stage(api, version, archive, changelog, digest)
    file = api('GET', f'/files/{file_id}')
    verify(file, version, digest)
    if file['id'] != file_id:
        raise ReleaseError('Unexpected file ID')
    if not activate:
        if live_id(api('GET')) != before:
            raise ReleaseError('Live file changed while staging; inspect mod.io')
        return f'Verified {version}, file ID {file_id}. No activation requested.'

    if file['virus_status'] != 1 or file['virus_positive'] != 0:
        raise ReleaseError('A completed, clean scan is required')
    approved = {p['platform'] for p in file['platforms'] if p['status'] == 1}
    if approved != {'windows'}:
        raise ReleaseError('Expected approval for Windows only; review platforms on mod.io')
    if before != file_id:
        api('PUT', f'/files/{file_id}', data={'active': 'true'})
        if live_id(api('GET')) != file_id:
            raise ReleaseError('Activation not confirmed; inspect mod.io before retrying')
    sync_metadata(api, description, screenshots)
    return f'Confirmed live Windows release {version}, file ID {file_id}.'


def main():
    if not all(os.getenv(k) for k in ('MODIO_TOKEN', 'MODIO_API_KEY', 'MODIO_URL')):
        raise ReleaseError('Missing mod.io credentials')
    version = os.environ['TAG'].removeprefix('v')
    file_id = os.getenv('FILE_ID', '')
    if not re.fullmatch(r'\d+\.\d+\.\d+', version) or (file_id and not re.fullmatch(r'[1-9]\d*', file_id)):
        raise ReleaseError('Invalid tag or file ID')
    result = publish(
        connect(),
        version,
        Path('modio.zip').read_bytes(),
        Path('changelog.md').read_text(encoding='utf-8'),
        int(file_id) if file_id else None,
        os.getenv('UPDATE_DESCRIPTION') == 'true',
        os.getenv('UPDATE_SCREENSHOTS') == 'true',
    )
    print(result)
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as summary:
        print(result, file=summary)


if __name__ == '__main__':
    try:
        main()
    except ReleaseError as exc:
        sys.exit(str(exc))
    except (ValueError, KeyError, TypeError, requests.RequestException):
        sys.exit('Unexpected mod.io response or configuration; no response data logged')
