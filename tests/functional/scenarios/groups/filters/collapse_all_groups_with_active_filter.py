import vedro

from contexts.groups import filtered_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Filtering has automatically expanded the matching groups.
    The player collapses all groups.

    Expected result: groups stay collapsed with their filtered counts.
    """

    subject = 'collapse all groups with active filter'

    def given_filtered_groups(self):
        self.manager = filtered_line_manager()

    def when_collapse_all_groups(self):
        self.response = self.manager.press('toggle-all')

    def then_it_should_collapse_the_filtered_groups(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (2)  ·  2  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
