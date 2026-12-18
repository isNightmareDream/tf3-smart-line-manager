import vedro

from contexts.network import created_network_with_lines, fetched_network_stats
from interfaces.network import NetworkApi
from schemas.network import NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
        The player has not renamed any lines.
        The game checks line names for the first time.

        Expected result: no lines are analyzed or recolored.
    """
    subject = "scan lines when no lines have been renamed ({setting})"

    @vedro.params('enabled', 1)
    @vedro.params('disabled', 0)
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
