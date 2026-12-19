import vedro
from d42 import schema

from contexts.groups import expanded_bus_group, fetched_selection
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player has expanded Buses in the vehicle view.
    The player uses the select control of the York subgroup.

    Expected result: the lines directly in the subgroup become selected.
    """

    subject = 'select all lines in a leaf group'

    def given_expanded_buses(self):
        self.manager = expanded_bus_group()

    def when_select_york(self):
        self.response = self.manager.select_group('      +  York  (2)')

    def then_it_should_select_the_subgroup_lines(self):
        assert fetched_selection(self.manager) == schema.list(
            [
                schema.int(1),
                schema.int(2),
            ]
        )

    def and_it_should_show_the_selected_counts(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      +  York  (2)  ·  2  veh. · Selected: 2',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
