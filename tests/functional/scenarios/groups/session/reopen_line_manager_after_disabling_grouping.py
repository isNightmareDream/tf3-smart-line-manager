import vedro
from d42 import schema

from contexts.groups import switched_to_ungrouped_view
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
    The player has turned off grouping by town.
    The player reopens the Line Manager in the same session.

    Expected result: Grouping stays off.
    """

    subject = 'reopen line manager after disabling grouping'

    def given_disabled_grouping(self):
        self.game = switched_to_ungrouped_view()

    def when_reopen_line_manager(self):
        LineManagerApi(self.game).reopen()

    def then_it_should_keep_grouping_disabled(self):
        assert self.game.ui.observed.mode == schema.int(GroupingMode.OFF)
