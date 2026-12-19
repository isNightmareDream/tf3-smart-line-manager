import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'reuse shared stop geography only within the current network snapshot'

    def given_two_lines_with_identical_stop_names(self):
        self.game = created_network_with_lines(count=2)
        self.game.names[10002] = self.game.names[10003] = 'Square'
        self.game.position(10002, 0, 0)
        self.game.position(10003, 0, 700)

    def when_previewing_the_first_line(self):
        self.name = self.game.rename(1)

    def then_each_stop_and_town_should_be_read_once(self):
        assert self.name == 'York · Bus: Center — North'
        assert dict(self.game.geoReads) == {'names': 3, 'positions': 2, 'centers': 1}

    def and_the_next_snapshot_should_pick_up_changes(self):
        self.game.names[10001] = 'Leeds'
        self.game.position(10003, 700, 0)
        self.game.advance(250_000)
        assert self.game.rename(1) == 'Leeds · Bus: Center — East'

    def and_replacing_a_stop_should_drop_the_old_location(self):
        self.game.names[10004] = 'Square'
        self.game.routes[1].stops[2] = self.game.stop(10004)
        self.game.position(10004, -700, 0)
        self.game.advance(250_000)
        assert self.game.rename(1) == 'Leeds · Bus: Center — West'
