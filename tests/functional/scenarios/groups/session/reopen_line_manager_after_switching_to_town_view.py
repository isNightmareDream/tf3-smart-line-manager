import vedro

from contexts.groups import switched_to_town_view
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player switched from the default vehicle view to town view.
    The player reopens the manager.

    Expected result: town view remains active for the session.
    """

    subject = 'reopen line manager after switching to town view'

    def given_town_view(self):
        self.manager = switched_to_town_view()

    def when_reopen_line_manager(self):
        self.response = self.manager.reopen()

    def then_it_should_keep_the_town_view(self):
        assert self.response == GroupRowsSchema % [
            '+  Intercity  (1)  ·  1  veh.',
            '+  York  (3)  ·  3  veh.',
            '+  Zurich  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
