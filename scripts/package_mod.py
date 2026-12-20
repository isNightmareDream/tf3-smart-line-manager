import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


def package(output: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    mod_id = json.loads((root / 'mod.json').read_text(encoding='utf-8'))['modId']
    if mod_id != 'isnightmaredream_smart_line_namer':
        raise ValueError('Unexpected mod ID: check save and upgrade compatibility')

    files = [Path('mod.json'), Path('strings.json'), Path('_metadata/modinfo.json')]
    files.extend(sorted(path.relative_to(root) for path in (root / '_metadata').glob('*.png')))
    files.extend(sorted(path.relative_to(root) for path in (root / 'content').rglob('*') if path.is_file()))
    license_target = Path('content/gui/slm_network.lua')
    if license_target not in files:
        raise FileNotFoundError(license_target)

    with ZipFile(output, 'w', compression=ZIP_DEFLATED) as archive:
        for path in files:
            data = (root / path).read_bytes()
            if path.suffix == '.json':
                json.loads(data)
            if path == license_target:
                # TF3 rejects extensionless files. Keep the MIT notice in a Lua comment.
                data += b'\n--[[\n' + (root / 'LICENSE').read_bytes() + b'\n]]\n'
            archive.writestr(f'{mod_id}/{path.as_posix()}', data)

    with ZipFile(output) as archive:
        damaged = archive.testzip()
        if damaged:
            raise ValueError(f'Corrupt archive member: {damaged}')


if __name__ == '__main__':
    package(Path(sys.argv[1]))
