import vedro

from contexts.groups import created_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The list contains several lines and one depot.
    The player applies a filter that excludes the depot.

    Expected result: the empty Depots group is hidden.
    """

    subject = 'filter list when no depots match'

    def given_manager(self):
        self.manager = created_line_manager()

    def when_filter_list(self):
        self.response = self.manager.rows(hidden=99)

    def then_it_should_show_only_line_groups(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
        ]

    def and_expanding_filtered_groups_should_leave_the_original_view_intact(self):
        self.manager.press('toggle-all')
        assert self.manager.rows() == self.response + ['+  Depots  (1)']
