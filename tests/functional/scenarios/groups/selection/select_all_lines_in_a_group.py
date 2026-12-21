import vedro

from contexts.groups import expanded_bus_group, fetched_selection
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema, LineSelectionSchema


class Scenario(vedro.Scenario):
    """
    The bus group is expanded.
    The player clicks the selection button in York’s header.

    Expected result: All bus lines in York are selected.
    """

    subject = 'select all lines in a leaf group'

    def given_expanded_buses(self):
        self.game = expanded_bus_group()

    def when_select_york(self):
        self.response = LineManagerApi(self.game).select_group('      +  York  (2)')

    def then_it_should_select_the_subgroup_lines(self):
        assert fetched_selection(self.game) == LineSelectionSchema % [1, 2]

    def and_it_should_show_the_selected_counts(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      +  York  (2)  ·  2  veh. · Selected: 2',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
