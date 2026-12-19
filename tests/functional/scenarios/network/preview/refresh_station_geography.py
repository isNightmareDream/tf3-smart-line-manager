import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'refresh missing coordinates and removed station constructions on the next preview'

    def given_two_shared_stops_without_coordinates(self):
        self.game = created_network_with_lines(count=2)
        for station in (10002, 10003):
            self.game.constructions[station] = -1
            self.game.names[station] = 'Square'

    def when_previewing_the_lines(self):
        self.name = self.game.rename(1)

    def then_the_station_index_should_supply_both_lines(self):
        assert self.name == 'York · Bus: Square'
        assert self.game.geoReads.positions == 2
        # One commercial and one industrial center for York.
        assert self.game.geoReads.centers == 2

    def and_new_coordinates_should_replace_the_fallback(self):
        self.game.position(10002, 0, 0)
        self.game.position(10003, 0, 700)
        self.game.advance(250_000)
        assert self.game.rename(1) == 'York · Bus: Center — North'

    def and_a_removed_construction_should_no_longer_supply_a_label(self):
        self.game.constructions[10003] = None
        self.game.names[10003] = 'Garden'
        self.game.advance(250_000)
        assert self.game.rename(1) == 'York · Bus: Center — Garden'
