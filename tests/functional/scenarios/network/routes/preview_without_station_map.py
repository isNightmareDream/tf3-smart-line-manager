import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'preserve the current name when the station map is unavailable'

    def given_unavailable_station_map(self):
        self.game = created_network_with_lines(count=1)
        self.log = self.game.captureLog()
        self.restore = self.game.failStationMap()

    def when_the_station_map_recovers_and_fails_again(self):
        self.previews = [self.game.rename(1)]
        self.game.advance(250_000)
        self.previews.append(self.game.rename(1))
        self.warning_count = len(self.log)
        self.restore()
        for _ in range(2):
            self.game.advance(250_000)
            self.previews.append(self.game.rename(1))
        self.game.failStationMap()
        self.game.advance(250_000)
        self.previews.append(self.game.rename(1))

    def then_only_failed_previews_should_keep_the_current_name(self):
        assert self.previews == [
            'Manual 1',
            'Manual 1',
            'York · Bus 01: Center — North',
            'York · Bus 01: Center — North',
            'Manual 1',
        ]

    def and_repeated_failure_should_log_once(self):
        assert self.warning_count == 1
        assert self.log[1].startswith('warning: [SLM] Name preview failed:')
        assert 'station map unavailable' in self.log[1]

    def and_recovery_should_allow_a_new_warning(self):
        assert len(self.log) == 3
        assert self.log[2] == 'message: [SLM] Name preview recovered'
        assert self.log[3] == self.log[1]
