import vedro

from contexts.groups import fetched_selection, selected_bus_lines
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupRowsSchema, LineSelectionSchema


class Scenario(vedro.Scenario):
    """
    Two bus lines in York were selected in the previous view.
    The player switches to grouping by town.

    Expected result: Both lines stay selected. York’s header shows the number of selected lines.
    """

    subject = 'switch grouping with selected lines ({case})'

    @vedro.params('from vehicle', False)
    @vedro.params('from ungrouped', True)
    def __init__(self, case, ungrouped):
        self.case = case
        self.ungrouped = ungrouped

    def given_selected_lines(self):
        self.game = selected_bus_lines(ungrouped=self.ungrouped)

    def when_switch_grouping(self):
        self.response = LineManagerApi(self.game).choose_grouping(GroupingMode.TOWN)

    def then_it_should_keep_the_selected_lines(self):
        assert fetched_selection(self.game) == LineSelectionSchema % [1, 2]

    def and_it_should_show_the_hidden_selection_count(self):
        assert self.response == GroupRowsSchema % [
            '+  Intercity  (1)  ·  1  veh.',
            '+  York  (3)  ·  3  veh. · Selected: 2',
            '+  Zurich  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
