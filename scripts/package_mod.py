import argparse
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def package(output: Path, *, modio: bool = False) -> None:
    root = Path(__file__).resolve().parents[1]
    for path in ('mod.json', 'strings.json', 'LICENSE', 'content', '_metadata'):
        if (root / path).is_symlink():
            raise ValueError(f'Unexpected symlink: {path}')
    for directory in ('content', '_metadata'):
        if any(path.is_symlink() for path in (root / directory).rglob('*')):
            raise ValueError(f'Unexpected symlink under {directory}')
    mod = json.loads((root / 'mod.json').read_text(encoding='utf-8'))
    mod_id = mod['modId']
    if mod_id != 'isnightmaredream_smart_line_namer':
        raise ValueError('Unexpected mod ID: check save and upgrade compatibility')

    if type(mod['revision']) is not int or mod['revision'] < 1:
        raise ValueError('Expected a positive integer revision')
    info = json.loads((root / '_metadata/modinfo.json').read_text(encoding='utf-8'))
    for field in ('name', 'summary', 'description'):
        if not info[field].strip():
            raise ValueError(f'Empty metadata field: {field}')
    if len(info['name']) > 50 or len(info['summary']) > 250:
        raise ValueError('Title or summary exceeds mod.io limits')
    if not (root / '_metadata/0.png').is_file():
        raise ValueError('Missing mod logo')
    files = [Path('mod.json'), Path('strings.json')]
    if not modio:
        files.append(Path('_metadata/modinfo.json'))
        files.extend(sorted(path.relative_to(root) for path in (root / '_metadata').glob('*.png')))
    content = sorted(path.relative_to(root) for path in (root / 'content').rglob('*') if path.is_file())
    if any(p.suffix not in {'.lua', '.tl'} for p in content):
        raise ValueError('Unexpected file in script mod content')
    files.extend(content)
    license_target = Path('content/gui/slm_network.lua')
    if license_target not in files:
        raise FileNotFoundError(license_target)

    with ZipFile(output, 'w') as archive:
        # Fixed timestamps keep retries of the same release reproducible.
        if modio:
            manifest = {'archives': None, 'files': [p.relative_to('content').as_posix() for p in content]}
            archive.writestr(ZipInfo('_content.json'), json.dumps(manifest, indent=4), ZIP_DEFLATED)
        for path in files:
            data = (root / path).read_bytes()
            if path.suffix == '.json':
                json.loads(data)
            if not modio and path == license_target:
                # TF3 rejects extensionless files. Keep the MIT notice in a Lua comment.
                data += b'\n--[[\n' + (root / 'LICENSE').read_bytes() + b'\n]]\n'
            name = path.as_posix() if modio else f'{mod_id}/{path.as_posix()}'
            archive.writestr(ZipInfo(name), data, ZIP_DEFLATED)

    with ZipFile(output) as archive:
        if sum(item.file_size for item in archive.infolist()) > 500_000_000:
            raise ValueError('Archive exceeds TF3 size limit')
        damaged = archive.testzip()
        if damaged:
            raise ValueError(f'Corrupt archive member: {damaged}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--modio', action='store_true', help='Build a flat mod.io archive')
    args = parser.parse_args()
    package(args.output, modio=args.modio)
