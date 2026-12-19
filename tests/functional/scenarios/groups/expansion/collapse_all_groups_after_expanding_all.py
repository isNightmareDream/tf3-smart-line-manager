import vedro

from contexts.groups import expanded_all_groups
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    All groups are open.
    The player collapses all groups.

    Expected result: only the top-level headings remain, including Depots.
    """

    subject = 'collapse all groups after expanding all'

    def given_expanded_groups(self):
        self.manager = expanded_all_groups()

    def when_collapse_all_groups(self):
        self.response = self.manager.press('toggle-all')

    def then_it_should_hide_the_lines(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
