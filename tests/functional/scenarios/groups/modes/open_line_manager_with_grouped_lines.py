import vedro

from contexts.groups import created_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The network contains bus, intercity and truck lines and a depot.
    The player opens the line manager.

    Expected result: the manager should show collapsed groups, including Depots.
    """

    subject = 'open line manager with grouped lines'

    def given_created_line_manager(self):
        self.manager = created_line_manager()

    def when_open_line_manager(self):
        self.response = self.manager.rows()

    def then_it_should_show_collapsed_groups(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
