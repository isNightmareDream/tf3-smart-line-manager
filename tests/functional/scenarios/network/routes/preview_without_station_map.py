import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'preserve the current name when the station map is unavailable'

    def given_unavailable_station_map(self):
        self.game = created_network_with_lines(count=1)
        self.log = self.game.captureLog()
        self.restore = self.game.failStationMap()

    def when_previewing_the_line(self):
        self.preview = self.game.rename(1)

    def then_the_existing_name_is_preserved(self):
        assert self.preview == 'Manual 1'

    def and_repeated_failure_should_log_once(self):
        self.game.advance(250_000)
        self.game.rename(1)
        assert len(self.log) == 1
        assert self.log[1].startswith('warning: [SLM] Name preview failed:')
        assert 'station map unavailable' in self.log[1]

    def and_recovery_should_allow_a_new_warning(self):
        self.restore()
        for _ in range(2):
            self.game.advance(250_000)
            self.game.rename(1)
        self.game.failStationMap()
        self.game.advance(250_000)
        self.game.rename(1)
        assert len(self.log) == 3
        assert self.log[2] == 'message: [SLM] Name preview recovered'
        assert self.log[3] == self.log[1]
