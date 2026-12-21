import argparse
import json
import re
import subprocess
from pathlib import Path

TAG = re.compile(r'v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)')


def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()


def bump(tag, kind):
    major, minor, patch = map(int, TAG.fullmatch(tag).groups())
    if kind == 'major':
        return f'v{major + 1}.0.0'
    if kind == 'minor':
        return f'v{major}.{minor + 1}.0'
    return f'v{major}.{minor}.{patch + 1}'


def previous_tag(ref):
    tags = git('tag', '--sort=-version:refname', '--merged', ref).splitlines()
    for tag in tags:
        if TAG.fullmatch(tag):
            return tag
    raise ValueError(f'No release tag reachable from {ref}')


def prepare(kind, existing=None):
    previous = previous_tag('HEAD^' if existing else 'HEAD')
    revision = json.loads(git('show', f'{previous}:mod.json'))['revision']
    path = Path('mod.json')
    source = path.read_text(encoding='utf-8')
    if existing:
        if existing not in [bump(previous, step) for step in ('patch', 'minor', 'major')]:
            raise ValueError(f'Expected a version bump from {previous}')
        if json.loads(source)['revision'] != revision + 1:
            raise ValueError(f'Expected revision {revision + 1}')
        return existing
    tag = bump(previous, kind)
    if git('tag', '--list', tag):
        raise ValueError(f'{tag} already exists')
    if json.loads(source)['revision'] != revision:
        raise ValueError(f'Expected revision {revision} from {previous}; do not bump it manually')
    updated, count = re.subn(r'("revision"\s*:\s*)\d+', rf'\g<1>{revision + 1}', source)
    if count != 1:
        raise ValueError('Expected exactly one revision field')
    path.write_text(updated, encoding='utf-8')
    return tag


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--bump', choices=['patch', 'minor', 'major'])
    mode.add_argument('--verify-tag')
    mode.add_argument('--previous', action='store_true')
    args = parser.parse_args()
    print(previous_tag('HEAD^') if args.previous else prepare(args.bump, args.verify_tag))
