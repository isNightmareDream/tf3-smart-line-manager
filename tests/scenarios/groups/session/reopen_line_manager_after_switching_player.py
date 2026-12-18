import vedro

from contexts.groups import switched_player
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
        The first player switched to town view.
        The manager opens for another player or the returning first player.

        Expected result: the selected view belongs to the active player.
    """
    subject = "reopen line manager after switching player ({case})"

    @vedro.params('second player', False, GroupingMode.VEHICLE)
    @vedro.params('first player returns', True, GroupingMode.TOWN)
    def __init__(self, case, return_to_first, expected):
        self.case = case
        self.return_to_first = return_to_first
        self.expected = expected

    def given_switched_player(self):
        self.manager = switched_player(self.return_to_first)

    def when_reopen_line_manager(self):
        self.manager.reopen()

    def then_it_should_restore_the_players_view(self):
        assert self.manager.ui.observed.mode == self.expected
