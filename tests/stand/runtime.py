from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

from lupa.lua54 import LuaRuntime

STAND = Path(__file__).resolve().parent
TESTS = STAND.parent
TEAL_URL = 'https://raw.githubusercontent.com/teal-language/tl/v0.24.1/tl.lua'
TEAL_SHA256 = '55db5b87b3c8e6a1152ea4d947da0e9f86faa01d8e297a054e4c10211c1a2e6f'


def teal_source() -> bytes:
    path = TESTS / '.cache' / 'tl-0.24.1.lua'
    if path.exists():
        source = path.read_bytes()
    else:
        with urlopen(TEAL_URL, timeout=20) as response:
            source = response.read()
    if sha256(source).hexdigest() != TEAL_SHA256:
        raise ValueError(f'Unexpected Teal compiler checksum: {path}')
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(source)
    return source


def runtime(*, teal: bool = False) -> LuaRuntime:
    lua = LuaRuntime()
    lua.globals().content_root = str(TESTS.parent / 'content')
    lua.globals().stand_root = str(STAND)
    if teal:
        lua.globals().package.loaded.tl = lua.execute(teal_source())
    return lua
