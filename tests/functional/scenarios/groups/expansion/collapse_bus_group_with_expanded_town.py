import vedro

from contexts.groups import expanded_bus_routes_in_york
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player can see the bus lines in York.
    The player collapses the bus group.

    Expected result: the manager should hide the towns and their lines.
    """

    subject = 'collapse bus group with expanded town'

    def given_expanded_bus_routes_in_york(self):
        self.manager = expanded_bus_routes_in_york()

    def when_collapse_bus_group(self):
        self.response = self.manager.click('−  Buses  (3)  ·  3  veh.')

    def then_it_should_hide_the_towns_and_their_lines(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
