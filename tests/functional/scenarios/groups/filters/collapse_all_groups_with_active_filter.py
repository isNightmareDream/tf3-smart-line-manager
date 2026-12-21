import vedro

from contexts.groups import filtered_line_manager
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    A filter has automatically expanded matching groups.
    The player collapses all groups.

    Expected result: All groups collapse and the counts reflect the filter.
    """

    subject = 'collapse all groups with active filter'

    def given_filtered_groups(self):
        self.game = filtered_line_manager()

    def when_collapse_all_groups(self):
        self.response = LineManagerApi(self.game).press('toggle-all')

    def then_it_should_collapse_the_filtered_groups(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (2)  ·  2  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
