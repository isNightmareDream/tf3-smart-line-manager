import vedro

from contexts.network import fetched_commands, precolored_line_with_the_suggested_name
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
    The line’s color differs from the suggested color.
    The player applies the suggested name and the game checks the lines.

    Expected result: The color changes if any channel differs by at least 0.002.
    """

    subject = 'scan line with color deviation ({deviation})'

    @vedro.params((-0.0021, 0, 0), 1)
    @vedro.params((0.0019, 0, 0), 0)
    @vedro.params((0.002, 0, 0), 1)
    @vedro.params((0.0021, 0, 0), 1)
    @vedro.params((0.1, 0, 0), 1)
    @vedro.params((0, 0.0021, 0), 1)
    @vedro.params((0, 0, 0.0021), 1)
    def __init__(self, deviation, command_count):
        self.deviation = deviation
        self.command_count = command_count

    def given_precolored_line(self):
        self.target = [0.85, 0.1275, 0.1275]
        self.game = precolored_line_with_the_suggested_name(
            name='York · Bus 02: Center — North',
            color=tuple(value + delta for value, delta in zip(self.target, self.deviation)),
        )

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_correct_only_colors_outside_the_tolerance(self):
        assert fetched_commands(self.game) == CommandsSchema % (
            [{'type': CommandType.COLOR, 'lineId': 2, 'color': self.target}] * self.command_count
        )
