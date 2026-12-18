import vedro

from contexts.network import fetched_commands, scanned_new_line
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
        The first scan colored a new line.
        The game scans the unchanged network again.

        Expected result: the command history stays unchanged.
    """
    subject = "scan line after applying color"

    def given_colored_line(self):
        self.previous_commands = [
            {'type': CommandType.COLOR, 'lineId': 2, 'color': [0.85, 0.1275, 0.1275]},
        ]
        self.game = scanned_new_line(name='York · Bus: Center — North 2')

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_not_repeat_the_command(self):
        assert fetched_commands(self.game) == CommandsSchema % self.previous_commands
