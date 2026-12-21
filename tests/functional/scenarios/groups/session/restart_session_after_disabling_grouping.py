import vedro
from d42 import schema

from contexts.groups import switched_to_ungrouped_view
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
    The player temporarily turned off grouping by town.
    The player starts a new session with the same mod settings.

    Expected result: Lines are grouped by town again as configured.
    """

    subject = 'restart session after disabling grouping'

    def given_disabled_grouping(self):
        self.game = switched_to_ungrouped_view()

    def when_restart_session(self):
        LineManagerApi(self.game).restart_session()

    def then_it_should_use_the_configured_view(self):
        assert self.game.ui.observed.mode == schema.int(GroupingMode.TOWN)
