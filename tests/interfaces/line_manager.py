import vedro

from library.runtime import TESTS, runtime


class LineManagerApi(vedro.Interface):
    def __init__(self):
        self.lua = runtime()
        self.ui = self.lua.execute((TESTS / "library/groups.lua").read_text())

    def rows(self, hidden: int | None = None) -> list:
        """List visible headings, lines and depots after applying the filter."""
        table = self.ui.render(hidden)
        result = []
        for index in range(1, len(table.rowKeys) + 1):
            cell = self.ui.row(table, index)
            result.append(cell if isinstance(cell, int) else cell.content.text)
        return result

    def click(self, label: str) -> list:
        """Toggle a group and return the updated line list."""
        table = self.ui.render()
        for index in range(1, len(table.rowKeys) + 1):
            cell = self.ui.row(table, index)
            if not isinstance(cell, int) and cell.content.text == label:
                cell.onClick()
                return self.rows()
        raise AssertionError(f"Missing heading {label!r}: {self.rows()}")

    def reopen(self) -> list:
        """Reopen the line manager in the same game session."""
        self.ui.unmount()
        return self.rows()

    def refresh(self) -> bool:
        """Check whether the timer invalidates the displayed groups."""
        return self.ui.refresh()

    def render_other_tables(self) -> bool:
        """Check that unrelated tables keep their original rows."""
        return self.ui.unrelated()
