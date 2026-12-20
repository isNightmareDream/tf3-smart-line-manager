import vedro

from contexts.network import fetched_commands, fetched_network_stats, renamed_lines_in_bulk
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
    The player applied suggestions to 1,000 lines. Line 4 has no stops and keeps its name.
    The game checks for changed names.

    Expected result: each changed line is colored once only when coloring is enabled.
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
        self.game = renamed_lines_in_bulk(colors=self.colors, previous_scans=self.previous_scans)

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_each_eligible_line_should_receive_exactly_one_bus_color_command_when_enabled(self):
        commands = sorted(fetched_commands(self.game), key=lambda cmd: cmd['lineId'])
        assert len(commands) == self.commands
        if not self.commands:
            return
        expected_ids = (i for i in range(1, 1001) if i != 4)
        for line_id, command in zip(expected_ids, commands, strict=True):
            assert command == {
                'type': CommandType.COLOR,
                'lineId': line_id,
                'color': [0.85, 0.1275, 0.1275],
            }

    def and_the_second_scan_should_not_rebuild_the_network(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {
            'reads': 1000 * self.passes,
            'maps': self.passes,
            'builds': self.passes,
            'towns': self.towns,
            'commands': self.commands,
        }
