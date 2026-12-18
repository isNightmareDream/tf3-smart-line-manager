import vedro
from d42 import schema

from contexts.groups import opened_line_manager
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
        The native list is open.
        The refresh interval elapses.

        Expected result: the grouping timer does not analyze lines or request a redraw.
    """
    subject = "refresh line manager when grouping is off"

    def given_ungrouped_manager(self):
        self.manager = opened_line_manager(mode=GroupingMode.OFF)

    def when_refresh_line_manager(self):
        self.manager.refresh()

    def then_it_should_skip_network_analysis(self):
        assert self.manager.ui.observed.builds == schema.int(0)

    def and_it_should_skip_the_redraw(self):
        assert self.manager.rerender_requested == schema.bool(False)
