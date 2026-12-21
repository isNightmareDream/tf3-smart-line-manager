import vedro

from contexts.groups import expanded_all_groups
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    All groups are expanded.
    The player collapses them all with one click.

    Expected result: Only top-level headers remain, including the depots header.
    """

    subject = 'collapse all groups after expanding all'

    def given_expanded_groups(self):
        self.game = expanded_all_groups()

    def when_collapse_all_groups(self):
        self.response = LineManagerApi(self.game).press('toggle-all')

    def then_it_should_hide_the_lines(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
