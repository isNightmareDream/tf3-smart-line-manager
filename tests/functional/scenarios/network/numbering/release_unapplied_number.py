import vedro

from contexts.numbering import removed_first_route_after_preview
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema


class Scenario(vedro.Scenario):
    """
    The player has previewed three line names without applying them.
    The player deletes the first line and previews the remaining two again.

    Expected result: The remaining lines get numbers 01 and 02.
    """

    subject = 'release an unapplied number'

    def given_removed_first_route_after_preview(self):
        self.game, self.before = removed_first_route_after_preview()

    def when_preview_names(self):
        self.after = NetworkApi(self.game).preview_names([2, 3])

    def then_the_preview_should_reserve_the_first_number(self):
        assert self.before == LineNamesSchema % [
            'York · Bus 02: Center — North',
            'York · Bus 03: Center — North 2',
        ]

    def and_deleting_the_route_should_release_its_number(self):
        assert self.after == LineNamesSchema % [
            'York · Bus 01: Center — North',
            'York · Bus 02: Center — North 2',
        ]
