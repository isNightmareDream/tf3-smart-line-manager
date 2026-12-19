import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'color freight and intercity lines without enumerating towns'

    def given_intercity_passenger_and_freight_lines(self):
        self.game = created_network_with_lines(count=2)
        self.game.names[10005] = 'Port'
        self.game.names[10006] = 'Leeds'
        for line in (1, 2):
            self.game.routes[line].stops[2] = self.game.stop(10005)
        for stop in self.game.routes[2].stops.values():
            stop.stopConfig.load[1] = False
            stop.stopConfig.load[2] = True
        self.game.tick()

    def when_applying_both_suggestions(self):
        for line in (1, 2):
            self.game.names[line] = self.game.rename(line)
        self.game.tick()

    def then_passengers_should_be_white_and_freight_gray(self):
        colors = {cmd.lineId: list(cmd.color.values()) for cmd in self.game.commands.values()}
        assert colors == {1: [1, 1, 1], 2: [0.5, 0.5, 0.5]}
        assert self.game.stats().towns == 0
