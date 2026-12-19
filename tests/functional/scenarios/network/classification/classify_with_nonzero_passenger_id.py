import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'classify a cargo slot before the passenger slot'

    def given_passengers_in_the_second_slot(self):
        self.game = created_network_with_lines(count=2)
        self.game.setPassengerId(1)
        for stop in self.game.routes[2].stops.values():
            stop.stopConfig.load[1], stop.stopConfig.load[2] = False, True

    def when_classifying_lines(self):
        self.lines = self.game.classifyWithCargo()

    def then_cargo_and_passengers_are_distinct(self):
        assert not self.lines[1].pax
        assert self.lines[1].cargo == 'Mail'
        assert self.lines[2].pax
