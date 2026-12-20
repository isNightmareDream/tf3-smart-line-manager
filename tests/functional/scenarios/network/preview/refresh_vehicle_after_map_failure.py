import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'recheck the vehicle type when the fleet map fails and recovers'

    def given_a_preview_of_bus_lines(self):
        self.game = created_network_with_lines(count=2)
        self.log = self.game.captureLog()
        self.initial = self.game.rename(1)

    def when_the_vehicle_changes_during_a_map_failure_and_after_recovery(self):
        self.game.fleetReads.fail = True
        self.game.setTransport('tram', 'tram', 'Tram')
        self.game.advance(250_000)
        self.name = self.game.rename(1)
        self.fallback_reads = self.game.fleetReads.lines
        self.game.fleetReads.fail = False
        self.game.setTransport('road', 'road', 'Bus')
        self.game.advance(250_000)
        self.recovered = self.game.rename(1)

    def then_per_line_reads_should_supply_the_current_vehicle(self):
        assert self.initial == 'York · Bus 01: Center — North'
        assert self.name == 'York · Tram 01: Center — North'
        assert self.fallback_reads == 2
        assert len(self.log) == 2
        assert self.log[1].startswith('warning: [SLM] Naming fleets failed:')

    def and_the_recovered_map_should_replace_the_fallback(self):
        assert self.recovered == 'York · Bus 01: Center — North'
        assert self.game.fleetReads.lines == 2
        assert self.log[2] == 'message: [SLM] Naming fleets recovered'
