import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'prefer a distinctive intermediate town over the busiest shared town'

    def given_two_routes_with_a_shared_hub(self):
        self.game = created_network_with_lines(count=2)
        for line, via in enumerate(('Derby', 'Selby'), 1):
            for i, town in enumerate(('York', 'Leeds', 'Leeds', via, 'Hull'), 1):
                station = 11000 + line * 10 + i
                city = 12000 + ['York', 'Leeds', 'Derby', 'Selby', 'Hull'].index(town)
                self.game.names[city] = town
                self.game.stationTowns[station] = city
                self.game.routes[line].stops[i] = self.game.stop(station)

    def when_previewing_both(self):
        self.names = [self.game.rename(i) for i in (1, 2)]

    def then_each_name_should_identify_its_own_branch(self):
        assert self.names == [
            'Intercity · Bus 01: York — Hull via Derby',
            'Intercity · Bus 02: York — Hull via Selby',
        ]
