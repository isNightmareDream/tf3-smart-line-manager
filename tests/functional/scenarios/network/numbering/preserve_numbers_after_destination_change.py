import vedro
from d42 import schema

from contexts.numbering import previewed_routes_after_destination_change
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema


class Scenario(vedro.Scenario):
    """
    Three bus lines already have numbers in the preview.
    The game recalculates names after one line changes its terminus.

    Expected result: The numbers stay the same and a full recalculation matches the preview.
    """

    subject = 'preserve route numbers after a destination change'

    def given_previewed_routes_after_destination_change(self):
        self.game, self.original, self.initial_calls, self.names, self.updated_calls = (
            previewed_routes_after_destination_change()
        )

    def when_rebuild_names(self):
        self.rebuilt = NetworkApi(self.game).rebuild_names()

    def then_all_three_names_should_be_calculated_initially(self):
        assert self.initial_calls == schema.int(3)

    def and_only_one_name_should_be_recalculated(self):
        assert self.updated_calls == schema.int(4)

    def and_the_initial_names_should_be_numbered(self):
        assert self.original == LineNamesSchema % [
            'York · Bus 01: Center — North',
            'York · Bus 02: Center — North',
            'York · Bus 03: Center — North 2',
        ]

    def and_the_new_destination_should_preserve_numbers(self):
        assert self.names == LineNamesSchema % [
            'York · Bus 01: Center — North',
            'York · Bus 02: Center — North',
            'York · Bus 03: Center — North',
        ]

    def and_rebuilding_should_match_the_preview(self):
        assert self.rebuilt == LineNamesSchema % self.names
