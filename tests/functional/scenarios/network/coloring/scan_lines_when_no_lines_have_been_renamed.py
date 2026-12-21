import vedro

from contexts.network import created_network_with_lines, fetched_network_stats
from interfaces.network import NetworkApi
from schemas.network import NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
    The player has yet to rename any lines.
    The game checks line names for the first time.

    Expected result: The game skips network analysis and coloring.
    """

    subject = 'scan lines when no lines have been renamed ({setting})'

    @vedro.params('enabled', 2)
    @vedro.params('disabled', 1)
    @vedro.params('unset', None)
    def __init__(self, setting, colors):
        self.setting = setting
        self.colors = colors

    def given_network(self):
        self.game = created_network_with_lines(count=1000, colors=self.colors)

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_skip_analysis(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {
            'reads': 0,
            'maps': 0,
            'builds': 0,
            'towns': 0,
            'commands': 0,
        }
