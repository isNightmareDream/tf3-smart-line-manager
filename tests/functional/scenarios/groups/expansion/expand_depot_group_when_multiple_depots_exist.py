import vedro

from contexts.groups import created_manager_with_two_depots
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player has two depots and all line groups are collapsed.
    The player expands Depots.

    Expected result: both depots appear at the end of the list and the line groups stay collapsed.
    """

    subject = 'expand depot group when multiple depots exist'

    def given_two_depots(self):
        self.manager = created_manager_with_two_depots()

    def when_expand_depot_group(self):
        self.response = self.manager.click('+  Depots  (2)')

    def then_it_should_show_both_depots_under_one_heading(self):
        assert self.response == GroupRowsSchema % [
            '+  Freight  (1)  ·  1  veh.',
            '+  Passengers  (4)  ·  4  veh.',
            '−  Depots  (2)',
            98,
            99,
        ]
