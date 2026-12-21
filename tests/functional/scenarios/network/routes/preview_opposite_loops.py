import vedro
from d42 import schema

from contexts.naming import created_opposite_loops
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    Two loops serve the airport in opposite directions.
    The player previews the line name.

    Expected result: Both names include the airport and their arrows point in opposite directions.
    """

    subject = 'preview opposite loops'

    def given_created_opposite_loops(self):
        self.game = created_opposite_loops()

    def when_preview_names(self):
        self.names = NetworkApi(self.game).preview_names([1, 2])

    def then_keep_both_directions(self):
        assert self.names == schema.list(schema.str) % [
            'York · Bus 01: Airport Loop ↻',
            'York · Bus 02: Airport Loop ↺',
        ]
