import vedro
from d42 import schema

from contexts.groups import created_line_manager
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
        The player disabled grouping.
        The player opens the manager.

        Expected result: the native table and filter stay intact.
    """
    subject = "open line manager when grouping is off"

    def given_disabled_grouping(self):
        self.manager = created_line_manager(mode=GroupingMode.OFF)

    def when_open_line_manager(self):
        self.response = self.manager.rows()

    def then_it_should_use_the_original_renderer(self):
        assert self.manager.ui.observed.originalRenderer == schema.bool(True)

    def and_it_should_preserve_the_original_filter(self):
        assert self.manager.ui.observed.originalFilter == schema.bool(True)

    def and_it_should_disable_grouping(self):
        assert self.manager.ui.observed.groupingEnabled == schema.bool(False)

    def and_it_should_preserve_the_original_keys(self):
        assert list(self.manager.ui.observed.rowKeys.values()) == GroupRowsSchema % [
            2,
            1,
            3,
            4,
            5,
            99,
            100
        ]

    def and_it_should_show_the_visible_rows_in_order(self):
        assert self.response == GroupRowsSchema % [
            2,
            1,
            3,
            4,
            5,
            99
        ]

    def and_it_should_hide_expand_and_collapse_buttons(self):
        assert self.manager.ui.observed.controlCount == schema.int(0)

    def and_it_should_skip_network_analysis(self):
        assert self.manager.ui.observed.builds == schema.int(0)
