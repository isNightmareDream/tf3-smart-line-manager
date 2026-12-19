import vedro

from contexts.groups import created_manager_with_heavy_fleet_on_first_line
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The first line runs three vehicles and the second none.
    The player expands Buses in the vehicle view.

    Expected result: group headers sum the vehicles of their lines and subgroups.
    """

    subject = 'aggregate vehicle counts across nested groups'

    def given_heavy_fleet(self):
        self.manager = created_manager_with_heavy_fleet_on_first_line()

    def when_expand_buses(self):
        self.response = self.manager.click('+  Buses  (3)  ·  4  veh.')

    def then_it_should_sum_vehicles_over_subgroups(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  4  veh.',
            '      +  York  (2)  ·  3  veh.',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
