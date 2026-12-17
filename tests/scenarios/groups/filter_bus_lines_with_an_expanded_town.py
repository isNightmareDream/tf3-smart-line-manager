import vedro

from contexts.groups import expanded_bus_routes_in_york
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
        York has two visible bus lines.
        The player filters out one line.

        Expected result: the manager should update both counts and keep the town open.
    """
    subject = "filter bus lines with an expanded town"

    def given_expanded_bus_routes_in_york(self):
        self.manager = expanded_bus_routes_in_york()

    def when_filter_bus_lines(self):
        self.response = self.manager.rows(hidden=1)

    def then_it_should_update_both_counts_and_keep_the_town_open(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (2)',
            '      −  York  (1)',
            2,
            '      +  Zurich  (1)',
            '+  Intercity  (1)',
            '+  Trucks  (1)',
            99,
        ]
