import vedro

from contexts.network import created_network_for_coloring, fetched_commands
from interfaces.network import NetworkApi
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
        A line belongs to a loaded network or has a manual name.
        The game scans the player's lines.

        Expected result: the scan sends no commands.
    """
    subject = "scan line when color should be preserved ({case})"

    @vedro.params('loading a save', False, 'York · Bus: Center — North')
    @vedro.params('adding a manually named line', True, 'Manual 2')
    @vedro.params('switching player', True, 'York · Bus: Center — North 2', True)
    def __init__(self, case, initial_scan, name, switch_player=False):
        self.case = case
        self.initial_scan = initial_scan
        self.name = name
        self.switch_player = switch_player

    def given_line(self):
        self.game = created_network_for_coloring(self.initial_scan, self.name, self.switch_player)

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_it_should_send_no_commands(self):
        assert fetched_commands(self.game) == CommandsSchema.len(0)
