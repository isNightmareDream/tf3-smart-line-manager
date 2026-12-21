import vedro
from d42 import schema

from contexts.groups import opened_line_manager
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
    The default list is open with grouping off.
    The refresh timer fires.

    Expected result: The Line Manager skips line analysis and makes no redraw request.
    """

    subject = 'refresh line manager when grouping is off'

    def given_ungrouped_manager(self):
        self.game = opened_line_manager(mode=GroupingMode.OFF)

    def when_refresh_line_manager(self):
        LineManagerApi(self.game).refresh()

    def then_it_should_skip_network_analysis(self):
        assert self.game.ui.observed.builds == schema.int(0)

    def and_it_should_skip_the_redraw(self):
        assert self.game.rerender_requested == schema.bool(False)
