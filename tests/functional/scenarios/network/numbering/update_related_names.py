import vedro

from contexts.network import created_network_with_lines
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema


class Scenario(vedro.Scenario):
    subject = 'preserve route numbers when another line changes its destination'

    def given_numbered_routes(self):
        self.game = created_network_with_lines(count=3)
        self.calls = self.game.trackNaming()
        self.api = NetworkApi(self.game)
        self.original = self.api.preview_names([1, 2, 3])
        self.initial_calls = self.calls.total

    def when_one_route_joins_the_other_two(self):
        self.game.routes[3].stops[2] = self.game.stop(10003)
        self.game.advance(250_000)
        self.names = self.api.preview_names([1, 2, 3])
        self.updated_calls = self.calls.total
        full = self.game.fullNames()
        self.rebuilt = [full[i].generatedName for i in (1, 2, 3)]

    def then_only_that_route_should_need_a_new_base_name(self):
        assert self.initial_calls == 3
        assert self.updated_calls == 4
        assert self.original == LineNamesSchema % [
            'York · Bus 01: Center — North',
            'York · Bus 02: Center — North',
            'York · Bus 03: Center — North 2',
        ]
        assert self.names == LineNamesSchema % [
            'York · Bus 01: Center — North',
            'York · Bus 02: Center — North',
            'York · Bus 03: Center — North',
        ]
        assert self.rebuilt == self.names
