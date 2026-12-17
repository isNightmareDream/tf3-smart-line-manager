import vedro

from contexts.groups import expanded_bus_group
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
        The player expanded the bus group in the previous window.
        The player opens a new line manager window.

        Expected result: the towns are hidden again.
    """
    subject = "reopen line manager after expanding buses"

    def given_expanded_buses(self):
        self.manager = expanded_bus_group()

    def when_reopen_line_manager(self):
        self.response = self.manager.reopen()

    def then_it_should_show_collapsed_groups(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)',
            '+  Intercity  (1)',
            '+  Trucks  (1)',
            99,
        ]
