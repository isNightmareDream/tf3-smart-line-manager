import vedro

from contexts.groups import expanded_filtered_groups_without_depots
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player expanded all groups while a filter hid the depot.
    The player clears the filter.

    Expected result: The original list returns with the depot group collapsed.
    """

    subject = 'clear filter after expanding groups without depots'

    def given_expanded_filtered_groups(self):
        self.game, self.filtered = expanded_filtered_groups_without_depots()

    def when_clearing_filter(self):
        self.rows = LineManagerApi(self.game).rows()

    def then_original_view_should_be_intact(self):
        assert self.rows == GroupRowsSchema % (self.filtered + ['+  Depots  (1)'])
