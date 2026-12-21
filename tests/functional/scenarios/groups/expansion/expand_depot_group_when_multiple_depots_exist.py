import vedro

from contexts.groups import created_manager_with_two_depots
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The network has two depots and all groups are collapsed.
    The player expands the depot group.

    Expected result: Both depots appear at the end of the list. Line groups stay collapsed.
    """

    subject = 'expand depot group when multiple depots exist'

    def given_two_depots(self):
        self.game = created_manager_with_two_depots()

    def when_expand_depot_group(self):
        self.response = LineManagerApi(self.game).click('+  Depots  (2)')

    def then_it_should_show_both_depots_under_one_heading(self):
        assert self.response == GroupRowsSchema % [
            '+  Freight  (1)  ·  1  veh.',
            '+  Passengers  (4)  ·  4  veh.',
            '−  Depots  (2)',
            98,
            99,
        ]
