import vedro

from contexts.groups import created_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The Trucks group contains one route.
    The player expands Trucks.

    Expected result: the manager should group the truck by its origin town.
    """

    subject = 'expand trucks group with one line'

    def given_created_line_manager(self):
        self.manager = created_line_manager()

    def when_expand_trucks_group(self):
        self.response = self.manager.click('+  Trucks  (1)  ·  1  veh.')

    def then_it_should_show_the_origin_town(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '−  Trucks  (1)  ·  1  veh.',
            '      +  York  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
