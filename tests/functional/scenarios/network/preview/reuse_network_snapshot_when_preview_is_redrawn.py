import vedro

from contexts.network import fetched_network_stats, redrawn_line_preview
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema, NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
    The player has a network of 1,000 lines and an open preview.
    The same preview is redrawn within the cache lifetime.

    Expected result: the network is analyzed only once.
    """

    subject = 'reuse network snapshot when preview is redrawn'

    def given_recent_preview(self):
        self.game = redrawn_line_preview(count=10, interval=20_000)

    def when_redraw_preview(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_analyze_the_network_once(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {
            'reads': 1000,
            'maps': 1,
            'builds': 1,
            'towns': 0,
            'commands': 0,
        }

    def and_it_should_keep_the_suggested_name(self):
        assert self.response == LineNameSchema % 'York · Bus 01: Center — North'

    def and_it_should_read_the_fleet_in_one_call(self):
        assert self.game.fleetReads.maps == 1
        assert self.game.fleetReads.lines == 0
