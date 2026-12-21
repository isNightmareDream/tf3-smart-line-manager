import vedro

from contexts.network import fetched_commands, fetched_network_stats, renamed_lines_in_bulk
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema, NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
    Of 1,000 lines, only the fourth has no stops and keeps its old name.
    The game checks the lines after a bulk rename.

    Expected result: With automatic coloring on, each renamed line gets a color once. With it off, the game sends no
    color commands.
    """

    subject = 'scan lines after a bulk rename ({setting}, {scan})'

    @vedro.params('enabled', 2, 'first scan', 0, 2, 1, 999)
    @vedro.params('enabled', 2, 'second scan', 1, 2, 1, 999)
    @vedro.params('disabled', 1, 'first scan', 0, 1, 0, 0)
    @vedro.params('disabled', 1, 'second scan', 1, 1, 0, 0)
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
        self.expected_ids = [1, 2, 3, *range(5, 1001)][: self.commands]
        self.game = renamed_lines_in_bulk(colors=self.colors, previous_scans=self.previous_scans)

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_each_eligible_line_should_receive_exactly_one_bus_color_command_when_enabled(self):
        assert sorted(fetched_commands(self.game), key=lambda cmd: cmd['lineId']) == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': line_id, 'color': [0.85, 0.1275, 0.1275]}
            for line_id in self.expected_ids
        ]

    def and_the_second_scan_should_not_rebuild_the_network(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {
            'reads': 1000 * self.passes,
            'maps': self.passes,
            'builds': self.passes,
            'towns': self.towns,
            'commands': self.commands,
        }
