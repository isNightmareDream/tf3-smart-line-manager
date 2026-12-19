import vedro

from contexts.groups import (
    expanded_bus_routes_in_york,
    fetched_group_counts,
    fetched_rows_without_counts,
)
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    York has two visible bus lines.
    The player filters out one line.

    Expected result: the manager should update both counts and keep the town open.
    """

    subject = 'filter bus lines with an expanded town'

    def given_expanded_bus_routes_in_york(self):
        self.manager = expanded_bus_routes_in_york()

    def when_filter_bus_lines(self):
        self.response = self.manager.rows(hidden=1)

    def then_it_should_update_group_counts(self):
        assert fetched_group_counts(self.response) == GroupRowsSchema % [
            'Buses  (2)',
            'York  (1)',
            'Zurich  (1)',
            'Intercity  (1)',
            'Buses  (1)',
            'Trucks  (1)',
            'York  (1)',
            'Depots  (1)',
        ]

    def and_it_should_keep_york_open(self):
        assert fetched_rows_without_counts(self.response[:3]) == GroupRowsSchema % [
            '−  Buses',
            '      −  York',
            2,
        ]

    def and_it_should_expand_other_matches(self):
        assert fetched_rows_without_counts(self.response[3:]) == GroupRowsSchema % [
            '      −  Zurich',
            5,
            '−  Intercity',
            '      −  Buses',
            4,
            '−  Trucks',
            '      −  York',
            3,
            '−  Depots',
            99,
        ]
