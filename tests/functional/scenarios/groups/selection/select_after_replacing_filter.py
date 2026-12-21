import vedro

from contexts.groups import fetched_selection, replaced_line_filter
from interfaces.line_manager import LineManagerApi
from schemas.groups import LineSelectionSchema


class Scenario(vedro.Scenario):
    """
    Changing the filter changed which York line is visible while keeping the group header.
    The player selects the York group.

    Expected result: Only the line visible after the filter change is selected.
    """

    subject = 'select after replacing the filter'

    def given_retained_header(self):
        self.game = replaced_line_filter()

    def when_selecting_the_other_line(self):
        LineManagerApi(self.game).select_group('      −  York  (1)', parent='−  Buses  (2)')

    def then_only_the_visible_line_is_selected(self):
        assert fetched_selection(self.game) == LineSelectionSchema % [1]
