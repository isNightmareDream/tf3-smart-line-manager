import vedro

from contexts.groups import created_manager_with_heavy_fleet_on_first_line
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The first line has three vehicles and the second has none.
    The player expands the bus group.

    Expected result: Group counts include all vehicles on lines in nested groups.
    """

    subject = 'aggregate vehicle counts across nested groups'

    def given_heavy_fleet(self):
        self.game = created_manager_with_heavy_fleet_on_first_line()

    def when_expand_buses(self):
        self.response = LineManagerApi(self.game).click('+  Buses  (3)  ·  4  veh.')

    def then_it_should_sum_vehicles_over_subgroups(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  4  veh.',
            '      +  York  (2)  ·  3  veh.',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
