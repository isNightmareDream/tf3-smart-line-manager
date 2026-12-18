import vedro

from contexts.network import fetched_commands, renamed_lines_in_bulk
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
        The player applied suggested names to ten lines with coloring enabled.
        The game checks for changed names.

        Expected result: every renamed line receives one color command in scan order;
        the line without stops is skipped.
    """
    subject = "color each renamed line once"

    def given_renamed_lines(self):
        self.game = renamed_lines_in_bulk(colors=1, previous_scans=0, count=10)

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_color_each_renamed_line_once(self):
        assert fetched_commands(self.game) == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': line_id, 'color': [0.85, 0.1275, 0.1275]}
            for line_id in range(10, 0, -1)
            if line_id != 4
        ]
