import vedro

from contexts.groups import expanded_intercity_group, fetched_selection
from interfaces.line_manager import LineManagerApi
from schemas.groups import LineSelectionSchema


class Scenario(vedro.Scenario):
    """
    The intercity group is expanded.
    The player clicks the selection button in a vehicle type subgroup.

    Expected result: The intercity line is selected.
    """

    subject = 'select lines in a nested group'

    def given_expanded_intercity(self):
        self.game = expanded_intercity_group()

    def when_select_intercity_buses(self):
        LineManagerApi(self.game).select_group('      +  Buses  (1)')

    def then_it_should_select_the_intercity_line(self):
        assert fetched_selection(self.game) == LineSelectionSchema % [4]
