import vedro

from contexts.groups import fetched_fleet_selection, fetched_selection, selected_bus_lines
from interfaces.line_manager import LineManagerApi
from schemas.groups import FleetSelectionSchema, LineSelectionSchema


class Scenario(vedro.Scenario):
    """
    Either one or none of York’s bus lines is selected.
    The player selects the entire York group.

    Expected result: Both lines are selected. Only vehicles from newly selected lines join the selection.
    """

    subject = 'sync group vehicles ({case})'

    @vedro.params('new selection', (), [101, 201])
    @vedro.params('partial selection', (1,), [201])
    def __init__(self, case, selected, expected):
        self.case, self.selected, self.expected = case, selected, expected

    def given_expanded_buses(self):
        self.game = selected_bus_lines(expanded=False, selected=self.selected)

    def when_selecting_york(self):
        LineManagerApi(self.game).select_group('      +  York  (2)')

    def then_it_should_select_both_lines(self):
        assert fetched_selection(self.game) == LineSelectionSchema % [1, 2]

    def and_it_should_update_the_vehicle_selection_once(self):
        assert fetched_fleet_selection(self.game) == FleetSelectionSchema % {
            'fleetUpdates': 1,
            'removed': None,
            'fleet': self.expected,
        }
