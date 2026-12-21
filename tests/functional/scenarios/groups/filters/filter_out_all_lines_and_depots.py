import vedro
from d42 import schema

from contexts.groups import expanded_all_groups
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    All groups are expanded in the Line Manager.
    The player applies a filter that matches nothing.

    Expected result: The list is empty, with no group headers or depots.
    """

    subject = 'filter out all lines and depots'

    def given_expanded_groups(self):
        self.game = expanded_all_groups()

    def when_filtering_everything_out(self):
        self.rows = LineManagerApi(self.game).rows(hidden='all')

    def then_list_should_be_empty(self):
        assert self.rows == schema.list.len(0)
