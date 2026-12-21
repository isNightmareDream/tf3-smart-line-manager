import vedro

from contexts.groups import fetched_selection, filtered_line_manager
from interfaces.line_manager import LineManagerApi
from schemas.groups import LineSelectionSchema


class Scenario(vedro.Scenario):
    """
    A filter hides York’s first line.
    The player clicks the selection button in York’s header.

    Expected result: Only lines matching the filter are selected.
    """

    subject = 'select only matching lines when a filter is active'

    def given_filtered_manager(self):
        self.game = filtered_line_manager()

    def when_select_york(self):
        LineManagerApi(self.game).select_group('      −  York  (1)', parent='−  Buses  (2)')

    def then_it_should_select_only_visible_lines(self):
        assert fetched_selection(self.game) == LineSelectionSchema % [2]
