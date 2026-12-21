import vedro

from contexts.groups import expanded_york_with_unequal_fleets
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Two bus lines are visible in York.
    The player filters out one line.

    Expected result: The town and group counts update. York stays expanded.
    """

    subject = 'filter bus lines with an expanded town'

    def given_expanded_bus_routes_in_york(self):
        self.game = expanded_york_with_unequal_fleets()

    def when_filter_bus_lines(self):
        self.response = LineManagerApi(self.game).rows(hidden=1)

    def then_it_should_update_group_counts(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (2)  ·  3  veh.',
            '      −  York  (1)  ·  2  veh.',
            2,
            '      −  Zurich  (1)  ·  1  veh.',
            5,
            '−  Intercity  (1)  ·  1  veh.',
            '      −  Buses  (1)  ·  1  veh.',
            4,
            '−  Trucks  (1)  ·  1  veh.',
            '      −  York  (1)  ·  1  veh.',
            3,
            '−  Depots  (1)',
            99,
        ]
