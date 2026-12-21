import vedro
from d42 import schema

from contexts.groups import switched_player
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
    The first player enabled grouping by town.
    Another player or the returning first player opens the Line Manager.

    Expected result: The view matches the active player’s choice.
    """

    subject = 'reopen line manager after switching player ({case})'

    @vedro.params('second player', False, GroupingMode.VEHICLE)
    @vedro.params('first player returns', True, GroupingMode.TOWN)
    def __init__(self, case, return_to_first, expected):
        self.case = case
        self.return_to_first = return_to_first
        self.expected = expected

    def given_switched_player(self):
        self.game = switched_player(self.return_to_first)

    def when_reopen_line_manager(self):
        LineManagerApi(self.game).reopen()

    def then_it_should_restore_the_players_view(self):
        assert self.game.ui.observed.mode == schema.int(self.expected)
