from typing import Any

import vedro

from library.enums.grouping_mode import GroupingMode
from stand.line_manager import LineManagerSession

GROUPING_LABELS = {
    GroupingMode.VEHICLE: 'By vehicle',
    GroupingMode.TOWN: 'By town',
    GroupingMode.SERVICE: 'By service',
    GroupingMode.CARGO: 'By cargo',
    GroupingMode.OFF: 'No grouping',
}


class LineManagerApi(vedro.Interface):
    def __init__(self, game: LineManagerSession):
        self.game = game

    def rows(self, hidden: int | str | None = None) -> list:
        """
        Get the visible rows in the Line Manager.

        The player can hide one entry or the entire list.

        Steps:
        1. Apply the filter to lines and depots.
        2. Read headings and visible entries in display order.
        """
        self.game.hidden = hidden
        return self._rows(self.game.ui.render(hidden))

    def _rows(self, table: Any) -> list:
        """
        Read the list of lines and depots.

        Group headings and individual entries share the same list.

        Steps:
        1. Skip hidden rows.
        2. Collect heading text and entity IDs.
        """
        result = []
        for index in range(1, len(table.rowKeys) + 1):
            cell = self.game.ui.row(table, index)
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

    def _after_action(self, table: Any) -> list:
        """
        Update the list after a player action.

        The manager can request a redraw when its state changes.

        Steps:
        1. Check whether the manager requested a redraw.
        2. Read the visible rows with the current filter in place.
        """
        self.game.rerender_requested = self.game.ui.observed.dirty
        if self.game.rerender_requested:
            table = self.game.ui.render(self.game.hidden)
        return self._rows(table)

    def _heading(self, table: Any, label: str, *, exact: bool = False, parent: str | None = None):
        """
        Find a group heading.

        Different sections can contain groups with the same name.

        Steps:
        1. Search the requested section using the selected label matching mode.
        2. Verify that exactly one heading matches.
        """
        matches = []
        section = None
        for index in range(1, len(table.rowKeys) + 1):
            cell = self.game.ui.row(table, index)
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
        """
        Expand or collapse a group.

        The player toggles a group in the current list.

        Steps:
        1. Find the heading by its full text.
        2. Click it and read the updated list.
        """
        table = self.game.ui.render(self.game.hidden)
        self._heading(table, label, exact=True).children[1].onClick()
        return self._after_action(table)

    def select_group(self, label: str, *, parent: str | None = None) -> list:
        """
        Toggle the selection of lines in a group.

        The player can select or deselect several lines at once.

        Steps:
        1. Find the group in the requested section.
        2. Click its selection button and read the updated list.
        """
        table = self.game.ui.render(self.game.hidden)
        self._heading(table, label, parent=parent).children[2].onClick()
        return self._after_action(table)

    def reopen(self) -> list:
        """
        Reopen the Line Manager.

        The player stays in the same game session.

        Steps:
        1. Close the current window.
        2. Read the list in the new window.
        """
        self.game.ui.unmount()
        return self.rows()

    def edit_line(self, line_id: int) -> list:
        """
        Open a line for editing.

        The player opens the editor from the line's details panel.

        Steps:
        1. Display the list with the current filter.
        2. Select the line for editing and read the updated list.
        """
        table = self.game.ui.render(self.game.hidden)
        self.game.ui.editLine(line_id)
        return self._after_action(table)

    def restart_session(self) -> list:
        """
        Start a new game session.

        The mod settings persist across sessions.

        Steps:
        1. Start the session with the original grouping mode.
        2. Open the list of lines.
        """
        self.game.restart()
        return self.rows()

    def choose_grouping(self, mode: int) -> list:
        """
        Choose a grouping mode.

        The player changes how the open window displays lines.

        Steps:
        1. Select the mode by name.
        2. Read the list after the switch.
        """
        table = self.game.ui.render(self.game.hidden)
        self.game.ui.choose(GROUPING_LABELS[mode])
        return self._after_action(table)

    def press(self, label: str) -> list:
        """
        Press a toolbar button.

        The action applies to the currently filtered list.

        Steps:
        1. Find the button by its label.
        2. Run the action and read the list.
        """
        table = self.game.ui.render(self.game.hidden)
        self.game.ui.controlClick(label)()
        return self._after_action(table)

    def refresh(self) -> list | None:
        """
        Process a scheduled Line Manager update.

        The open window can request a redraw when the timer fires.

        Steps:
        1. Handle the next timer event.
        2. Read the rows if the manager requested a redraw.
        """
        self.game.ui.refresh()
        self.game.rerender_requested = self.game.ui.observed.dirty
        if self.game.rerender_requested:
            return self._rows(self.game.ui.render(self.game.hidden))
        return None

    def render_other_tables(self, with_ref: bool) -> bool:
        """
        Check how other tables appear while the Line Manager is open.

        The player views a different table in the same session.

        Steps:
        1. Open the requested table variant.
        2. Check that its original rows remain intact.
        """
        return self.game.ui.unrelated(with_ref)

    def applied_classes(self) -> list:
        """
        Get the style classes for hidden sections.

        The player can hide vehicles and stops independently.

        Steps:
        1. Read the style classes applied to the current window.
        2. Return the names of the active classes.
        """
        applied = self.game.ui.observed.appliedClasses or ''
        return [name for name in applied.split(',') if name]

    def control_labels(self) -> list:
        """
        List the toolbar buttons.

        The buttons appear after the grouping selector.

        Steps:
        1. Read the available controls.
        2. Return their labels or IDs in display order.
        """
        return list(self.game.ui.observed.controlLabels.values())

    def control_tooltip(self, control_id: str) -> str:
        """
        Get a toolbar button's tooltip.

        The tooltip describes the available action.

        Steps:
        1. Find the button on the toolbar.
        2. Return its tooltip text or an empty string if no tooltip is available.
        """
        return self.game.ui.observed.controlTooltips[control_id] or ''

    def select_controls(self, headings: dict[str, str]) -> dict[str, bool]:
        """
        Check which groups support selection.

        Selection buttons appear next to group headings.

        Steps:
        1. Find the requested headings in the same list.
        2. Check whether each heading has a selection button.
        """
        table = self.game.ui.render(self.game.hidden)
        return {key: self._heading(table, label).children[2] is not None for key, label in headings.items()}

    def open_window(self, window_id: str) -> dict:
        """
        Open a game window.

        The mod can change whether players can move or resize the window.

        Steps:
        1. Create a compact window with a fixed size and position.
        2. Read the window settings after it opens.
        """
        params = self.game.lua.table(
            id=window_id,
            tool='management',
            compact=True,
            movable=False,
            resizable=False,
            content=self.game.lua.table(),
        )
        return self.render_window(params)

    def render_window(self, params: Any) -> dict:
        """
        Render a window with the supplied settings.

        The game passes the current window state to the manager.

        Steps:
        1. Apply the mod's settings to the window.
        2. Return the resulting window settings.
        """
        return dict(self.game.ui.window(params))

    def clear_selection(self) -> list:
        """
        Clear the current selection.

        The player deselects all entries in the current list.

        Steps:
        1. Clear the selection.
        2. Refresh the list with the same filter.
        """
        self.game.ui.clearSelection()
        return self.rows(hidden=self.game.hidden)

    def invoke_callback(self, callback: Any) -> list:
        """
        Handle a button click from a previous window.

        The player has already opened a new Line Manager window.

        Steps:
        1. Run the callback from the previous window.
        2. Read the current list without changing its filter.
        """
        callback()
        return self.rows(hidden=self.game.hidden)

    def reinstall(self) -> bool:
        """
        Reinstall the Line Manager event handlers.

        The manager is already open when installation runs again.

        Steps:
        1. Install the handlers and refresh the list.
        2. Report whether the original handlers remain in place.
        """
        unchanged = self.game.ui.reinstall()
        self.rows(hidden=self.game.hidden)
        return unchanged
