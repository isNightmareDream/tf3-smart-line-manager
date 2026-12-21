"""Check the mod against the installed TF3 Teal definitions (override with TF3_DIR)."""

import argparse
import os
from pathlib import Path

from stand.runtime import runtime

project = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument(
    '--syntax-only',
    action='store_true',
    help='Parse Teal without the installed TF3 definitions',
)
args = parser.parse_args()
files = sorted((project / 'content').rglob('*.tl'))
lua = runtime(teal=True)
tl = lua.globals().package.loaded.tl
if args.syntax_only:
    errors = 0
    for path in files:
        filename = str(path.relative_to(project))
        _, diagnostics, _ = tl.parse(path.read_bytes(), filename)
        for error in diagnostics.values():
            print(f'{filename}:{error.y}:{error.x}: {error.msg}')
            errors += 1
    print(f'Teal syntax: {len(files)} files, {errors} errors')
    raise SystemExit(int(errors > 0))

game = Path(os.environ.get('TF3_DIR', '/mnt/e/SteamLibrary/steamapps/common/Transport Fever 3'))
roots = [game / folder / 'tealdef' for folder in ('api', 'base')]
for root, module in zip(roots, ('api_def', 'content_def')):
    if not (root / f'{module}.d.tl').is_file():
        raise SystemExit(f'Missing {module}.d.tl in {root}. Set TF3_DIR to the Transport Fever 3 directory.')

os.environ['TL_PATH'] = ';'.join(str(root / '?.lua') for root in roots)
env = lua.execute("""
    return assert(require("tl").new_env({
        defaults = {gen_target = "5.4", gen_compat = "off"},
        predefined_modules = {"api_def", "content_def"},
    }))
""")

for path in files:
    tl.check_string(path.read_bytes(), env, str(path.relative_to(project)))

errors = 0
for filename in env.loaded_order.values():
    result = env.loaded[filename]
    for diagnostics in (result.syntax_errors, result.type_errors):
        if not diagnostics:
            continue
        for error in diagnostics.values():
            print(f'{filename}:{error.y}:{error.x}: {error.msg}')
            errors += 1
print(f'Teal: {len(files)} files, {errors} errors')
raise SystemExit(int(errors > 0))
