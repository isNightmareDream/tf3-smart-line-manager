import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'find both terminals when the first stop is halfway along the route'

    def given_return_route(self):
        self.game = created_network_with_lines(count=1)
        for i, label in enumerate('CDEDCBABC', 1):
            station = 11000 + ord(label)
            self.game.names[station] = label
            self.game.stationTowns[station] = 10001
            self.game.routes[1].stops[i] = self.game.stop(station)

    def when_preview(self):
        self.name = self.game.rename(1)

    def then_use_the_turnarounds(self):
        assert self.name == 'York · Bus 01: A — E'
