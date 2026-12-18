import vedro

from contexts.network import created_network_for_coloring, fetched_commands
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
        A new bus line received its generated name between scans.
        The game scans the player's lines.

        Expected result: the first scan sends exactly one color command for the new bus.
    """
    subject = "scan line for automatic coloring"

    def given_new_line_with_generated_name(self):
        self.game = created_network_for_coloring(initial_scan=True, name='York · Bus: Center — North 2')

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_apply_the_town_bus_color_to_the_new_line(self):
        assert fetched_commands(self.game) == CommandsSchema % [
            {
                'type': CommandType.COLOR,
                'lineId': 2,
                'color': [0.85, 0.1275, 0.1275]
            },
        ]
