import vedro

from contexts.network import fetched_network_stats, previewed_all_but_last_line
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema, NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
        The player has previewed all but one of 1,000 lines.
        The player previews the last line.

        Expected result: all names are unique and existing station numbers are reserved.
    """
    subject = "generate unique names with a large network"

    def given_partial_preview(self):
        self.game, self.last_id, self.names = previewed_all_but_last_line(count=1000)

    def when_preview_last_line(self):
        self.response = NetworkApi(self.game).complete_preview(line_id=self.last_id, names=self.names)

    def then_it_should_generate_unique_names(self):
        assert self.response == LineNamesSchema % [
            'York · Bus: Center — North',
            'York · Bus: Center — North 3',
            'York · Bus: Center — North 2',
            'Manual 4',
            *(f'York · Bus: Center — North {suffix}' for suffix in range(4, 1000)),
        ]

    def and_it_should_build_the_station_index_once(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {
            'reads': 1000,
            'maps': 1,
            'builds': 1,
            'towns': 0,
            'commands': 0,
        }
