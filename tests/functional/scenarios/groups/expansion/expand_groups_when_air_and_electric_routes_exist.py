import vedro

from contexts.groups import created_manager_with_air_and_electric_routes
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Buses, electric buses and trams serve the town. Planes and helicopters fly between towns.
    The player expands all groups in the vehicle view.

    Expected result: each vehicle type has its own group, with planes and helicopters under Intercity.
    """

    subject = 'expand groups when air and electric routes exist'

    def given_routes(self):
        self.manager = created_manager_with_air_and_electric_routes()

    def when_expand_groups(self):
        self.response = self.manager.press('toggle-all')

    def then_it_should_separate_vehicle_types(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (1)  ·  1  veh.',
            '      −  York  (1)  ·  1  veh.',
            1,
            '−  Electric buses  (1)  ·  1  veh.',
            '      −  York  (1)  ·  1  veh.',
            2,
            '−  Intercity  (2)  ·  2  veh.',
            '      −  Helicopters  (1)  ·  1  veh.',
            5,
            '      −  Planes  (1)  ·  1  veh.',
            4,
            '−  Trams  (1)  ·  1  veh.',
            '      −  York  (1)  ·  1  veh.',
            3,
            '−  Depots  (1)',
            99,
        ]
