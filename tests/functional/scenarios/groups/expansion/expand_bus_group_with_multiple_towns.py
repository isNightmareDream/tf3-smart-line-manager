import vedro

from contexts.groups import created_line_manager
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Buses serve two towns.
    The player expands the bus group.

    Expected result: Both towns appear with their line lists collapsed.
    """

    subject = 'expand bus group with multiple towns'

    def given_line_manager(self):
        self.game = created_line_manager()

    def when_expand_buses(self):
        self.response = LineManagerApi(self.game).click('+  Buses  (3)  ·  3  veh.')

    def then_it_should_show_collapsed_towns(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      +  York  (2)  ·  2  veh.',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
