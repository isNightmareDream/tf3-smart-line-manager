import vedro

from contexts.network import fetched_commands, precolored_line_with_the_suggested_name
from interfaces.network import NetworkApi
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
        A new line already carries the color the mod would pick.
        The player applies its suggested name.
        The game checks for changed names.

        Expected result: the line keeps its color and the scan sends no commands.
    """
    subject = "scan line whose color already matches the suggestion"

    def given_precolored_line(self):
        self.game = precolored_line_with_the_suggested_name(
            name='York · Bus: Center — North 2',
            color=(0.85, 0.1275, 0.1275),
        )

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_send_no_color_command(self):
        assert fetched_commands(self.game) == CommandsSchema.len(0)
