import vedro

from contexts.groups import expanded_buses_with_local_tram
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    York is expanded in the bus group.
    The player expands the tram group.

    Expected result: York stays collapsed in the tram group.
    """

    subject = 'expand trams after expanding buses in same town'

    def given_local_tram_and_buses(self):
        self.game = expanded_buses_with_local_tram()

    def when_expand_trams(self):
        self.response = LineManagerApi(self.game).click('+  Trams  (1)  ·  1  veh.')

    def then_it_should_keep_the_tram_subgroup_closed(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (2)  ·  2  veh.',
            '      −  York  (2)  ·  2  veh.',
            1,
            2,
            '+  Intercity  (1)  ·  1  veh.',
            '−  Trams  (1)  ·  1  veh.',
            '      +  York  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
