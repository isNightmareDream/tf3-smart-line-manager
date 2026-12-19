import vedro

from contexts.groups import created_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The Intercity group contains one route.
    The player expands Intercity.

    Expected result: the group reveals the vehicle subgroup that holds the line.
    """

    subject = 'expand intercity group with one line'

    def given_created_line_manager(self):
        self.manager = created_line_manager()

    def when_expand_intercity_group(self):
        self.response = self.manager.click('+  Intercity  (1)  ·  1  veh.')

    def then_it_should_show_the_vehicle_subgroup(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '−  Intercity  (1)  ·  1  veh.',
            '      +  Buses  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
