import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'reuse shared stop geography only within the current network snapshot'

    def given_two_lines_with_identical_stop_names(self):
        self.game = created_network_with_lines(count=2)
        self.game.names[10002] = self.game.names[10003] = 'Square'
        self.game.position(10002, 0, 0)
        self.game.position(10003, 0, 700)

    def when_the_town_and_stop_change_between_previews(self):
        self.initial = self.game.rename(1)
        self.reads = dict(self.game.geoReads)
        self.game.names[10001] = 'Leeds'
        self.game.position(10003, 700, 0)
        self.game.advance(250_000)
        self.moved = self.game.rename(1)
        self.game.names[10004] = 'Square'
        self.game.routes[1].stops[2] = self.game.stop(10004)
        self.game.position(10004, -700, 0)
        self.game.advance(250_000)
        self.replaced = self.game.rename(1)

    def then_each_stop_and_town_should_be_read_once(self):
        assert self.initial == 'York · Bus 01: Center — North'
        assert self.reads == {'names': 5, 'positions': 2, 'centers': 1}

    def and_later_previews_should_use_current_locations(self):
        assert self.moved == 'Leeds · Bus 01: Center — East'
        assert self.replaced == 'Leeds · Bus 01: Center — West'
