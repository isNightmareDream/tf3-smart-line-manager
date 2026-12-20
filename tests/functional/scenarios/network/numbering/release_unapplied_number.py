import vedro

from contexts.network import created_network_with_lines
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema


class Scenario(vedro.Scenario):
    subject = 'release preview-only numbers after deleting a route'

    def given_a_preview_without_applying_names(self):
        self.game = created_network_with_lines(count=3)
        self.api = NetworkApi(self.game)
        self.before = self.api.preview_names([2, 3])

    def when_removing_the_first_bus_and_refreshing(self):
        self.game.routes[1] = None
        self.game.advance(250_000)
        self.after = self.api.preview_names([2, 3])

    def then_the_remaining_routes_should_use_the_lowest_free_numbers(self):
        assert self.before == LineNamesSchema % [
            'York · Bus 02: Center — North',
            'York · Bus 03: Center — North 2',
        ]
        assert self.after == LineNamesSchema % [
            'York · Bus 01: Center — North',
            'York · Bus 02: Center — North 2',
        ]
