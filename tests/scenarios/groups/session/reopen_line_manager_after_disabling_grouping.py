import vedro

from contexts.groups import switched_to_ungrouped_view
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
        The player switched from town view to the native list.
        The player reopens the manager in the same session.

        Expected result: grouping stays disabled.
    """
    subject = "reopen line manager after disabling grouping"

    def given_disabled_grouping(self):
        self.manager = switched_to_ungrouped_view()

    def when_reopen_line_manager(self):
        self.manager.reopen()

    def then_it_should_keep_grouping_disabled(self):
        assert self.manager.ui.observed.mode == GroupingMode.OFF
