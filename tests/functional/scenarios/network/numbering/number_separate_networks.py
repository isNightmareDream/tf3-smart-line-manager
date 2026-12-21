import vedro

from contexts.numbering import created_two_town_network
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema


class Scenario(vedro.Scenario):
    """
    Two towns have several modes of transport and intercity lines.
    The player previews the names in reverse order.

    Expected result: Numbering starts at 1 for each town and mode of transport. Intercity lines share one sequence.
    """

    subject = 'number separate networks independently'

    def given_two_towns_and_a_mixed_fleet(self):
        self.game = created_two_town_network()

    def when_previewing_the_fifth_bus_in_york_first(self):
        self.names = NetworkApi(self.game).preview_names(list(range(10, 0, -1)))

    def then_each_series_should_start_at_one(self):
        assert self.names == LineNamesSchema % [
            'York · BU01: Center — North',
            'York · EB01: Center — North',
            'Leeds · BU01: Port — Market',
            'Leeds · BU02: Port — Market',
            'Intercity · BU01: York — Leeds',
            'Intercity · BU02: Leeds — York',
            'York · BU02: Center — North',
            'York · BU03: Center — North',
            'York · BU04: Center — North',
            'York · BU05: Center — North',
        ]
