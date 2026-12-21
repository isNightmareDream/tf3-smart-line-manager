import vedro
from d42 import schema

from contexts.groups import opened_line_manager
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The Line Manager shows grouped lines.
    The refresh timer fires.

    Expected result: The Line Manager rebuilds the groups and requests a redraw.
    """

    subject = 'refresh line groups when timer fires'

    def given_opened_line_manager(self):
        self.game = opened_line_manager()

    def when_refresh_line_groups(self):
        LineManagerApi(self.game).refresh()

    def then_it_should_request_a_redraw(self):
        assert self.game.rerender_requested == schema.bool(True)

    def and_it_should_rebuild_the_cached_groups(self):
        assert self.game.ui.observed.builds == schema.int(2)
