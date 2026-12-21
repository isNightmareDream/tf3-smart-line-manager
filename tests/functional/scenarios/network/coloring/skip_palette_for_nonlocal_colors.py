import vedro

from contexts.coloring import renamed_nonlocal_lines
from contexts.network import fetched_commands, fetched_network_stats
from interfaces.network import NetworkApi
from schemas.network import LineColorsSchema, NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
    The player has renamed an intercity passenger line and a freight line.
    The game checks line names.

    Expected result: The passenger line turns white and the freight line turns gray. The game never requests the
    town list.
    """

    subject = 'skip town palette for nonlocal colors'

    def given_renamed_nonlocal_lines(self):
        self.game = renamed_nonlocal_lines()

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_passengers_should_be_white_and_freight_gray(self):
        assert {
            cmd['lineId']: cmd['color'] for cmd in fetched_commands(self.game, round_colors=False)
        } == LineColorsSchema % {1: [1, 1, 1], 2: [0.5, 0.5, 0.5]}

    def and_the_scan_should_skip_the_town_palette(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {'towns': 0}
