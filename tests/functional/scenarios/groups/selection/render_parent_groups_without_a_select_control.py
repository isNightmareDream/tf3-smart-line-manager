import vedro

from contexts.groups import expanded_bus_group
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupControlsSchema


class Scenario(vedro.Scenario):
    """
    The bus group is expanded.
    The player checks the group headers.

    Expected result: York has a selection button. The bus and depot groups have none.
    """

    subject = 'render parent groups without a select control'

    def given_expanded_buses(self):
        self.game = expanded_bus_group()

    def when_open_manager(self):
        self.controls = LineManagerApi(self.game).select_controls(
            {
                'buses': '−  Buses  (3)',
                'york': '      +  York  (2)',
                'depots': '+  Depots  (1)',
            }
        )

    def then_it_should_offer_selection_for_leaves_only(self):
        assert self.controls == GroupControlsSchema % {
            'buses': False,
            'york': True,
            'depots': False,
        }
