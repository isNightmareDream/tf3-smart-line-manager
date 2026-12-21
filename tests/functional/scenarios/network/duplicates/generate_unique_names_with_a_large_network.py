import vedro

from contexts.network import fetched_network_stats, previewed_all_but_last_line
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema, NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
    The player has previewed all but one of the 1,000 line names.
    The player previews the last line’s name.

    Expected result: All names are unique and existing stop numbers stay the same.
    """

    subject = 'generate unique names with a large network'

    def given_partial_preview(self):
        self.game, self.last_id, self.names = previewed_all_but_last_line(count=1000)

    def when_preview_last_line(self):
        self.response = NetworkApi(self.game).complete_preview(line_id=self.last_id, names=self.names)

    def then_it_should_generate_unique_names(self):
        assert self.response == LineNamesSchema % [
            'York · Bus 01: Center — North',
            'York · Bus 02: Center — North',
            'York · Bus 03: Center — North 2',
            'Manual 4',
            *(f'York · Bus {number:02}: Center — North' for number in range(4, 1000)),
        ]

    def and_it_should_build_the_station_index_once(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {
            'reads': 1000,
            'maps': 1,
            'builds': 1,
            'towns': 0,
            'commands': 0,
        }
