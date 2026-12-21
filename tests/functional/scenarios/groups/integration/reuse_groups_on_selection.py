import vedro
from d42 import schema

from contexts.groups import selected_line_in_collapsed_group
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupBuildsSchema


class Scenario(vedro.Scenario):
    """
    One line in a collapsed group is selected.
    The player clears the selection.

    Expected result: The selection indicator disappears without rereading the lines or rebuilding the groups.
    """

    subject = 'reuse groups on selection'

    def given_selected_line(self):
        self.game, self.reads, self.selected_rows = selected_line_in_collapsed_group()

    def when_clearing_selection(self):
        self.rows = LineManagerApi(self.game).clear_selection()

    def then_the_heading_should_have_shown_one_selected_line(self):
        assert self.selected_rows == schema.list([schema.str.regex(r'Selected: 1\Z'), ...])

    def and_the_selection_marker_should_disappear(self):
        assert self.rows == schema.list([schema.str.regex(r'\A(?![\s\S]*Selected)'), ...])

    def and_the_snapshot_should_be_reused(self):
        assert dict(self.game.ui.observed) == GroupBuildsSchema % {
            'componentReads': self.reads,
            'builds': 1,
            'treeBuilds': 1,
        }
