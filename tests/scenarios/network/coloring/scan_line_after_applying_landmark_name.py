import vedro

from contexts.naming import applied_landmark_name
from contexts.network import fetched_commands
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
        Two bus lines share their endpoints. The player applies a suggested name that includes an intermediate stop.
        The game checks for changes to line names.

        Expected result: only the renamed bus line receives the town color.
    """
    subject = 'scan line after applying landmark name'

    def given_renamed_line(self):
        self.game = applied_landmark_name()

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_color_only_the_renamed_line(self):
        assert fetched_commands(self.game) == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': 2, 'color': [0.85, 0.1275, 0.1275]},
        ]
