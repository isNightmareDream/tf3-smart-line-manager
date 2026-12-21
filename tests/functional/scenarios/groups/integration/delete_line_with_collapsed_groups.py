import vedro

from contexts.groups import deleted_line_in_collapsed_group
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    A deleted bus line still appears in the default list.
    The Line Manager refreshes the collapsed groups.

    Expected result: The bus line count drops and the groups stay collapsed.
    """

    subject = 'delete a line with collapsed groups'

    def given_collapsed_groups(self):
        self.game = deleted_line_in_collapsed_group()

    def when_redrawing_the_list(self):
        self.rows = LineManagerApi(self.game).rows()

    def then_deletion_should_not_activate_search_expansion(self):
        assert self.rows == GroupRowsSchema % [
            '+  Buses  (2)  ·  2  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
