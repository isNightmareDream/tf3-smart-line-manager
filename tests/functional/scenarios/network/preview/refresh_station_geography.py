import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'refresh missing coordinates and removed station constructions on the next preview'

    def given_two_shared_stops_without_coordinates(self):
        self.game = created_network_with_lines(count=2)
        for station in (10002, 10003):
            self.game.constructions[station] = -1
            self.game.names[station] = 'Square'

    def when_coordinates_appear_and_a_construction_is_removed(self):
        self.initial = self.game.rename(1)
        self.reads = dict(self.game.geoReads)
        self.game.position(10002, 0, 0)
        self.game.position(10003, 0, 700)
        self.game.advance(250_000)
        self.located = self.game.rename(1)
        self.game.constructions[10003] = None
        self.game.names[10003] = 'Garden'
        self.game.advance(250_000)
        self.removed = self.game.rename(1)

    def then_the_station_index_should_supply_both_lines(self):
        assert self.initial == 'York · Bus 01: Square'
        assert self.reads['positions'] == 2
        assert self.reads['centers'] == 2

    def and_the_preview_should_track_each_change(self):
        assert self.located == 'York · Bus 01: Center — North'
        assert self.removed == 'York · Bus 01: Square — Garden'
