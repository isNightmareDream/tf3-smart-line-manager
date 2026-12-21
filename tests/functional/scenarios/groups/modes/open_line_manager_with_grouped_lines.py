import vedro

from contexts.groups import created_line_manager
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The network has local buses, an intercity line, a truck and a depot.
    The player opens the Line Manager.

    Expected result: The line and depot groups appear collapsed.
    """

    subject = 'open line manager with grouped lines'

    def given_created_line_manager(self):
        self.game = created_line_manager()

    def when_open_line_manager(self):
        self.response = LineManagerApi(self.game).rows()

    def then_it_should_show_collapsed_groups(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
