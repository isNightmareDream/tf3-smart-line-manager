import vedro

from contexts.network import fetched_commands, renamed_lines_in_bulk
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
    Automatic coloring is on. One of ten lines has no stops.
    The game checks line names after a bulk rename.

    Expected result: Each renamed line gets a color once. The game skips the line without stops.
    """

    subject = 'color each renamed line once'

    def given_renamed_lines(self):
        self.game = renamed_lines_in_bulk(colors=2, previous_scans=0, count=10)

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_color_each_renamed_line_once(self):
        assert fetched_commands(self.game) == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': line_id, 'color': [0.85, 0.1275, 0.1275]}
            for line_id in (10, 9, 8, 7, 6, 5, 3, 2, 1)
        ]
