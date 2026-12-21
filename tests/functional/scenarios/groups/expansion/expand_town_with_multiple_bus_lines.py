import vedro

from contexts.groups import expanded_bus_group
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The bus group lists York and Zurich.
    The player expands York.

    Expected result: Both York lines appear before Zurich.
    """

    subject = 'expand town with multiple bus lines'

    def given_expanded_bus_group(self):
        self.game = expanded_bus_group()

    def when_expand_town(self):
        self.response = LineManagerApi(self.game).click('      +  York  (2)  ·  2  veh.')

    def then_it_should_show_both_lines_before_the_next_town(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      −  York  (2)  ·  2  veh.',
            1,
            2,
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
