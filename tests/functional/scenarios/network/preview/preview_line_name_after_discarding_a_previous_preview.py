import vedro

from contexts.network import discarded_preview_with_damaged_name, fetched_network_stats
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema, NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
    During the first preview, an unselected line had a corrupted Cyrillic name.
    The player closes the preview without applying the name and reopens it.

    Expected result: The preview suggests a name for the selected line. The game sends no commands to change lines.
    """

    subject = 'preview line name after discarding a previous preview'

    def given_discarded_preview(self):
        self.game = discarded_preview_with_damaged_name()

    def when_preview_line_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_suggest_a_line_name(self):
        assert self.response == LineNameSchema % 'York · Bus 01: Center — North'

    def and_it_should_not_send_any_commands(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {'commands': 0}
