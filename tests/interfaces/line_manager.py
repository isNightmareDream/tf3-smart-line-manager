import vedro

from library.enums.grouping_mode import GroupingMode
from library.runtime import TESTS, runtime

GROUPING_LABELS = {
    GroupingMode.VEHICLE: 'By vehicle',
    GroupingMode.TOWN: 'By town',
    GroupingMode.SERVICE: 'By service',
    GroupingMode.CARGO: 'By cargo',
    GroupingMode.OFF: 'No grouping',
}


class LineManagerApi(vedro.Interface):
    def __init__(self, mode=None):
        self._load_session(mode)

    def _load_session(self, mode):
        self.lua = runtime()
        self.lua.globals().group_mode = mode
        self.ui = self.lua.execute((TESTS / "library/groups.lua").read_text())
        self.hidden = None
        self.rerender_requested = False

    def rows(self, hidden: int | None = None) -> list:
        """List visible headings, lines and depots after applying the filter."""
        self.hidden = hidden
        return self._rows(self.ui.render(hidden))

    def _rows(self, table) -> list:
        result = []
        for index in range(1, len(table.rowKeys) + 1):
            cell = self.ui.row(table, index)
            if cell is None:
                continue
            result.append(cell if isinstance(cell, int) else cell.content.text)
        return result

    def _after_action(self, table) -> list:
        """Only a React state change schedules a new frame."""
        self.rerender_requested = self.ui.observed.dirty
        if self.rerender_requested:
            table = self.ui.render(self.hidden)
        return self._rows(table)

    def click(self, label: str) -> list:
        """Toggle a group and return the updated line list."""
        table = self.ui.render(self.hidden)
        for index in range(1, len(table.rowKeys) + 1):
            cell = self.ui.row(table, index)
            if cell is not None and not isinstance(cell, int) and cell.content.text == label:
                cell.onClick()
                return self._after_action(table)
        raise AssertionError(f"Missing heading {label!r}: {self._rows(table)}")

    def reopen(self) -> list:
        """Reopen the line manager in the same game session."""
        self.ui.unmount()
        return self.rows()

    def edit_line(self, line_id: int) -> list:
        """Open the line for editing from its details panel."""
        self.rows()
        self.ui.editLine(line_id)
        self.redraw_requested = self.ui.observed.dirty
        return self.rows()

    def restart_session(self) -> list:
        """Load a fresh Lua VM with the same configured starting view."""
        self._load_session(self.lua.globals().group_mode)
        return self.rows()

    def choose_grouping(self, mode: GroupingMode) -> list:
        """Switch the view using the visible selector without reopening the manager."""
        table = self.ui.render(self.hidden)
        self.ui.choose(GROUPING_LABELS[mode])
        return self._after_action(table)

    def press(self, label: str) -> list:
        """Use a toolbar button with the current filter applied."""
        table = self.ui.render(self.hidden)
        self.ui.press(label)
        return self._after_action(table)

    def refresh(self) -> None:
        """Fire the timer on the mounted window."""
        self.ui.refresh()
        self.rerender_requested = self.ui.observed.dirty
        if self.rerender_requested:
            self.ui.render(self.hidden)

    def render_other_tables(self, with_ref: bool) -> bool:
        """Check that unrelated tables keep their original rows."""
        return self.ui.unrelated(with_ref)

    def open_window(self, window_id: str) -> dict:
        """Return the window options passed to TF3 by the mod."""
        params = self.lua.table(id=window_id, compact=True, movable=False, resizable=False)
        return dict(self.ui.window(params))
