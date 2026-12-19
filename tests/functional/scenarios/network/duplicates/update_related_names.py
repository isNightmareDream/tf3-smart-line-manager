import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'renumber unchanged lines when a neighboring route releases a reserved name'

    def given_a_reserved_suffix(self):
        self.game = created_network_with_lines(count=3)
        self.calls = self.game.trackNaming()
        assert self.game.rename(2) == 'York · Bus: Center — North 3'
        assert self.calls.total == 3

    def when_one_route_joins_the_other_two(self):
        self.game.routes[3].stops[2] = self.game.stop(10003)
        self.game.advance(250_000)
        self.names = [self.game.rename(i) for i in (1, 2, 3)]

    def then_only_that_route_should_need_a_new_base_name(self):
        assert self.calls.total == 4
        assert self.names == [
            'York · Bus: Center — North',
            'York · Bus: Center — North 2',
            'York · Bus: Center — North 3',
        ]
        full = self.game.fullNames()
        assert self.names == [full[i].generatedName for i in (1, 2, 3)]

    def and_removing_a_route_should_release_its_number(self):
        self.game.routes[1] = None
        self.game.advance(250_000)
        assert self.game.rename(2) == 'York · Bus: Center — North'
        assert self.game.rename(3) == 'York · Bus: Center — North 2'
