import vedro

from contexts.network import fetched_network_stats, renamed_lines_in_bulk
from interfaces.network import NetworkApi
from schemas.network import NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
        The player applied the suggested names to 1,000 lines.
        The game checks for changed names.

        Expected result: each changed line is colored once only when coloring is enabled.
    """
    subject = "scan lines after a bulk rename ({setting}, {scan})"

    @vedro.params('enabled', 1, 'first scan', 0, 2, 1, 999)
    @vedro.params('enabled', 1, 'second scan', 1, 2, 1, 999)
    @vedro.params('disabled', 0, 'first scan', 0, 1, 0, 0)
    @vedro.params('disabled', 0, 'second scan', 1, 1, 0, 0)
    @vedro.params('unset', None, 'first scan', 0, 1, 0, 0)
    @vedro.params('unset', None, 'second scan', 1, 1, 0, 0)
    def __init__(self, setting, colors, scan, previous_scans, passes, towns, commands):
        self.setting = setting
        self.colors = colors
        self.scan = scan
        self.previous_scans = previous_scans
        self.passes = passes
        self.towns = towns
        self.commands = commands

    def given_renamed_lines(self):
        self.game = renamed_lines_in_bulk(colors=self.colors, previous_scans=self.previous_scans)

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_apply_the_color_setting_once(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {
            'reads': 1000 * self.passes,
            'maps': self.passes,
            'builds': self.passes,
            'towns': self.towns,
            'commands': self.commands,
        }
