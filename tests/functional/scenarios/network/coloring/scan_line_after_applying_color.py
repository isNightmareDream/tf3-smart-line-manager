import vedro
from d42 import fake, schema

from contexts.network import fetched_commands, fetched_line_color, scanned_new_line
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
    A command to color a new line is pending.
    The game checks the lines again on the next simulation step.

    Expected result: The color is applied once. The game sends no duplicate command.
    """

    subject = 'scan line after applying color'

    def given_colored_line(self):
        self.expected_color = [0.85, 0.1275, 0.1275]
        self.previous_commands = fake(
            CommandsSchema
            % [
                {'type': CommandType.COLOR, 'lineId': 2, 'color': self.expected_color},
            ]
        )
        self.game, self.queued, self.initial_color = scanned_new_line(name='York · Bus 02: Center — North')

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_the_color_should_be_queued(self):
        assert self.queued == CommandsSchema % self.previous_commands

    def and_the_color_should_not_apply_immediately(self):
        assert self.initial_color == schema.none

    def and_the_next_step_should_apply_the_color(self):
        assert fetched_line_color(self.game, line_id=2) == schema.list(schema.float) % self.expected_color

    def and_the_command_should_not_repeat(self):
        assert fetched_commands(self.game) == CommandsSchema % self.previous_commands
