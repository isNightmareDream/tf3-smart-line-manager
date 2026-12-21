import vedro

from contexts.groups import expanded_bus_routes_in_york
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The bus group shows York’s lines.
    The player collapses the bus group.

    Expected result: The towns and their lines disappear.
    """

    subject = 'collapse bus group with expanded town'

    def given_expanded_bus_routes_in_york(self):
        self.game = expanded_bus_routes_in_york()

    def when_collapse_bus_group(self):
        self.response = LineManagerApi(self.game).click('−  Buses  (3)  ·  3  veh.')

    def then_it_should_hide_the_towns_and_their_lines(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
