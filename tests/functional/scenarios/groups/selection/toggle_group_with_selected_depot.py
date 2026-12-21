import vedro
from d42 import schema

from contexts.groups import fetched_selected_depots, fetched_selection, selected_bus_lines, selected_depot
from interfaces.line_manager import LineManagerApi
from schemas.groups import LineSelectionSchema


class Scenario(vedro.Scenario):
    """
    A depot is selected in the Line Manager.
    The player changes which bus lines are selected in York.

    Expected result: The Line Manager returns to its main view and the depot stays selected.
    """

    subject = 'toggle group with selected depot ({case})'

    @vedro.params('select', (), [1, 2])
    @vedro.params('deselect', (1, 2), [])
    def __init__(self, case, selected, expected):
        self.case, self.selected, self.expected = case, selected, expected

    def given_bus_lines(self):
        self.game = selected_bus_lines(expanded=False, selected=self.selected)

    def given_selected_depot(self):
        self.depot_id = selected_depot(self.game)

    def when_toggling_york(self):
        LineManagerApi(self.game).select_group('      +  York  (2)')

    def then_manager_should_return_to_main_mode(self):
        assert self.game.ui.observed.switchMode == schema.str('MAIN')

    def and_only_line_selection_should_change(self):
        assert fetched_selection(self.game) == LineSelectionSchema % self.expected

    def and_the_depot_should_stay_selected(self):
        assert fetched_selected_depots(self.game) == schema.list([schema.int(self.depot_id)])
