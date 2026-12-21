from stand.runtime import STAND, runtime


class LineManagerSession:
    def __init__(self, mode: int | float | str | None = None, *, network_lines: int | None = None):
        self.mode = mode
        self.network_lines = network_lines
        self.restart()

    def restart(self) -> None:
        """Start a fresh Lua session with the original grouping mode and network size."""
        self.lua = runtime(teal=self.network_lines is not None)
        self.lua.globals().line_count = self.network_lines
        self.lua.globals().group_mode = self.mode
        self.ui = self.lua.execute((STAND / 'groups.lua').read_text(encoding='utf-8'))
        self.hidden = None
        self.rerender_requested = False
