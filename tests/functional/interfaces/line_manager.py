import vedro

from library.enums.grouping_mode import GroupingMode
from stand.runtime import STAND, runtime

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
        self.ui = self.lua.execute((STAND / 'groups.lua').read_text(encoding='utf-8'))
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
            if isinstance(cell, (int, float)):
                result.append(int(cell))
                continue
            head = cell.children[1]
            if isinstance(head, (int, float)):
                result.append(int(head))
            else:
                result.append(head.content.text)
        return result

    def _after_action(self, table) -> list:
        """Only a React state change schedules a new frame."""
        self.rerender_requested = self.ui.observed.dirty
        if self.rerender_requested:
            table = self.ui.render(self.hidden)
        return self._rows(table)

    def _heading(self, table, label: str, *, exact: bool = False, parent: str | None = None):
        """Ignore trailing fleet counts for selection, but reject ambiguous headings."""
        matches = []
        section = None
        for index in range(1, len(table.rowKeys) + 1):
            cell = self.ui.row(table, index)
            if cell is None or isinstance(cell, (int, float)):
                continue
            head = cell.children[1]
            if not hasattr(head, 'content'):
                continue
            text = head.content.text
            if not text.startswith(' '):
                section = text.partition('  ·  ')[0]
            if parent is not None and section != parent:
                continue
            if text == label or (not exact and text.startswith(label + ' ')):
                matches.append(cell)
        if len(matches) != 1:
            raise AssertionError(f'Expected one heading {label!r}, found {len(matches)}: {self._rows(table)}')
        return matches[0]

    def click(self, label: str) -> list:
        """Toggle a group and return the updated line list."""
        table = self.ui.render(self.hidden)
        self._heading(table, label, exact=True).children[1].onClick()
        return self._after_action(table)

    def select_group(self, label: str, *, parent: str | None = None) -> list:
        """Toggle every line of the group through the header select control."""
        table = self.ui.render(self.hidden)
        self._heading(table, label, parent=parent).children[2].onClick()
        return self._after_action(table)

    def reopen(self) -> list:
        """Reopen the line manager in the same game session."""
        self.ui.unmount()
        return self.rows()

    def edit_line(self, line_id: int) -> list:
        """Open the line for editing from its details panel."""
        table = self.ui.render(self.hidden)
        self.ui.editLine(line_id)
        return self._after_action(table)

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
        self.ui.controlClick(label)()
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

    def applied_classes(self) -> list:
        """List the style classes the mod applied to the manager content."""
        applied = self.ui.observed.appliedClasses or ''
        return [name for name in applied.split(',') if name]

    def control_labels(self) -> list:
        """List the labels or ids of the toolbar buttons after the selector."""
        return list(self.ui.observed.controlLabels.values())

    def control_tooltip(self, control_id: str) -> str:
        """Read the tooltip of a toolbar icon button."""
        return self.ui.observed.controlTooltips[control_id] or ''

    def has_select_control(self, label: str) -> bool:
        """Check whether a heading carries the group select control."""
        table = self.ui.render(self.hidden)
        return self._heading(table, label).children[2] is not None

    def open_window(self, window_id: str) -> dict:
        """Return the window options passed to TF3 by the mod."""
        params = self.lua.table(id=window_id, compact=True, movable=False, resizable=False)
        return dict(self.ui.window(params))
