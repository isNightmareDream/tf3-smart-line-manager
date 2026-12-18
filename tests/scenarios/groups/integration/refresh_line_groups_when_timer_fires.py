import vedro
from d42 import schema

from contexts.groups import opened_line_manager


class Scenario(vedro.Scenario):
    """
        The player is viewing grouped lines.
        The refresh interval elapses.

        Expected result: the manager should invalidate the cached groups.
    """
    subject = "refresh line groups when timer fires"

    def given_opened_line_manager(self):
        self.manager = opened_line_manager()

    def when_refresh_line_groups(self):
        self.manager.refresh()

    def then_it_should_request_a_redraw(self):
        assert self.manager.rerender_requested == schema.bool(True)

    def and_it_should_rebuild_the_cached_groups(self):
        assert self.manager.ui.observed.builds == schema.int(2)
