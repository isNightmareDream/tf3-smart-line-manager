import vedro

from contexts.groups import switched_to_town_view
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player switched from grouping by vehicle type to grouping by town.
    The player reopens the Line Manager.

    Expected result: Grouping by town persists for the session.
    """

    subject = 'reopen line manager after switching to town view'

    def given_town_view(self):
        self.game = switched_to_town_view()

    def when_reopen_line_manager(self):
        self.response = LineManagerApi(self.game).reopen()

    def then_it_should_keep_the_town_view(self):
        assert self.response == GroupRowsSchema % [
            '+  Intercity  (1)  ·  1  veh.',
            '+  York  (3)  ·  3  veh.',
            '+  Zurich  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
