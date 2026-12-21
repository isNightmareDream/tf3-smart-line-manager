import vedro

from contexts.network import fetched_commands, precolored_line_with_the_suggested_name
from interfaces.network import NetworkApi
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
    The line already has the suggested color.
    The player applies the suggested name and the game checks the lines.

    Expected result: The line needs no further color change.
    """

    subject = 'scan line whose color already matches the suggestion'

    def given_precolored_line(self):
        self.game = precolored_line_with_the_suggested_name(
            name='York · Bus 02: Center — North',
            color=(0.85, 0.1275, 0.1275),
        )

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_send_no_color_command(self):
        assert fetched_commands(self.game) == CommandsSchema % []
