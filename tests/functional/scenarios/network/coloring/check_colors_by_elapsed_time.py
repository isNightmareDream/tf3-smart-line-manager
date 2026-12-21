import vedro

from contexts.coloring import reached_color_check_interval
from contexts.network import fetched_commands
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
    Just under half a second has passed since the line was renamed.
    The game processes the next frame exactly half a second after the rename.

    Expected result: The game issues the color command only when the half-second interval ends.
    """

    subject = 'check colors by elapsed time'

    def given_reached_color_check_interval(self):
        self.game, self.before = reached_color_check_interval()

    def when_process_frame(self):
        NetworkApi(self.game).process_frame()

    def then_no_command_should_precede_the_interval(self):
        assert self.before == CommandsSchema % []

    def and_the_boundary_should_trigger_coloring(self):
        assert fetched_commands(self.game) == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': 1, 'color': [0.85, 0.1275, 0.1275]},
        ]
