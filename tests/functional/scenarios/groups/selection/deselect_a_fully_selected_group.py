import vedro
from d42 import schema

from contexts.groups import fetched_fleet_selection, fetched_selection, selected_bus_lines
from interfaces.line_manager import LineManagerApi
from schemas.groups import FleetSelectionSchema, GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    All bus lines in York are selected.
    The player clicks the selection button in York’s header.

    Expected result: The lines and their vehicles are deselected.
    """

    subject = 'deselect a fully selected group'

    def given_fully_selected_subgroup(self):
        self.game = selected_bus_lines(expanded=False)

    def when_select_york(self):
        self.response = LineManagerApi(self.game).select_group('      +  York  (2)')

    def then_it_should_clear_the_subgroup_lines(self):
        assert fetched_selection(self.game) == schema.list.len(0)

    def and_it_should_update_the_vehicle_selection_once(self):
        assert fetched_fleet_selection(self.game) == FleetSelectionSchema % {
            'fleetUpdates': 1,
            'removed': True,
            'fleet': [101, 201],
        }

    def and_it_should_drop_the_selected_counts(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      +  York  (2)  ·  2  veh.',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
