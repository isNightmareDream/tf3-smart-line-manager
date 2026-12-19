import vedro

from contexts.groups import created_numbered_bus_lines
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Three buses have Cyrillic names ending in 10, 2 and 1.
    The player expands all groups.

    Expected result: buses appear in numeric order within their town.
    """

    subject = 'expand groups with numbered lines'

    def given_numbered_bus_lines(self):
        self.manager = created_numbered_bus_lines()

    def when_expand_groups(self):
        self.response = self.manager.press('toggle-all')

    def then_it_should_sort_the_names_naturally(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      −  York  (3)  ·  3  veh.',
            5,
            2,
            1,
            '−  Intercity  (1)  ·  1  veh.',
            '      −  Buses  (1)  ·  1  veh.',
            4,
            '−  Trucks  (1)  ·  1  veh.',
            '      −  York  (1)  ·  1  veh.',
            3,
            '−  Depots  (1)',
            99,
        ]
