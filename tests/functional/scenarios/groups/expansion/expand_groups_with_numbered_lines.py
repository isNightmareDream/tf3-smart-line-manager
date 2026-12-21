import vedro

from contexts.groups import created_numbered_bus_lines
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Three bus lines have Cyrillic names ending in 10, 2 and 1.
    The player expands all groups.

    Expected result: The lines appear in numerical order within the town: 1, 2, 10.
    """

    subject = 'expand groups with numbered lines'

    def given_numbered_bus_lines(self):
        self.game = created_numbered_bus_lines()

    def when_expand_groups(self):
        self.response = LineManagerApi(self.game).press('toggle-all')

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
