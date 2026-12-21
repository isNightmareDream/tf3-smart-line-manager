import vedro
from d42 import schema

from contexts.network import fetched_network_stats
from contexts.preview import redrawn_preview_until_expiry
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema, NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
    The game continuously redraws the preview window.
    The player renames a stop and keeps the preview open.

    Expected result: The old name stays visible until exactly 250,000 µs after the window opens, when the new name
    appears.
    """

    subject = 'refresh preview during continuous redraws'

    def given_continuously_redrawn_preview(self):
        self.game, self.names = redrawn_preview_until_expiry()

    def when_redraw_preview_at_expiry(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_keep_the_old_name_until_expiry(self):
        assert self.names == schema.list(LineNameSchema % 'York · Bus 01: Center — North').len(2)

    def and_it_should_show_the_renamed_stop_at_expiry(self):
        assert self.response == LineNameSchema % 'York · Bus 01: Center — Harbor'

    def and_it_should_rebuild_the_snapshot_once(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {'builds': 2}
