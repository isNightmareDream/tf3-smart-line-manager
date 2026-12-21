import vedro
from d42 import schema

from contexts.coloring import added_town_after_position_recovery
from interfaces.network import NetworkApi
from schemas.network import TownPaletteSchema


class Scenario(vedro.Scenario):
    """
    One town’s position is temporarily unavailable.
    Once the data is available again, the player adds a town and the game updates the palette.

    Expected result: The town gets a hue. The game logs recovery only after recalculating the palette.
    """

    subject = 'report town position failure'

    def given_added_town_after_position_recovery(self):
        self.game, self.log, self.palette, self.warnings, self.cached_count = (
            added_town_after_position_recovery()
        )

    def when_town_palette(self):
        NetworkApi(self.game).town_palette()

    def then_the_town_should_receive_a_hue(self):
        assert dict(self.palette) == TownPaletteSchema % {10001: 0}

    def and_the_position_failure_should_be_reported_once(self):
        assert self.warnings == schema.list(
            [schema.str.contains('warning: [SLM] Palette / Town positions failed: 10001:')]
        )

    def and_a_cached_palette_should_not_signal_recovery(self):
        assert self.cached_count == schema.int(1)

    def and_rebuilding_should_report_recovery(self):
        assert list(self.log.values()) == schema.list(
            [schema.str, schema.str('message: [SLM] Palette / Town positions recovered'), ...]
        )
