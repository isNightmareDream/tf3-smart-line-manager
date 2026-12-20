import vedro

from contexts.network import created_network_with_lines, fetched_commands
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    subject = 'ignore a stale suggestion after a route loses its distinguishing landmark'

    def given_a_preview_and_an_initial_color_scan(self):
        self.game = created_network_with_lines(count=3)
        self.game.names[10009] = 'Museum'
        self.game.stationTowns[10009] = 10001
        for station in (10002, 10003, 10009):
            self.game.constructions[station] = -1
        self.game.routes[2].stops[2] = self.game.stop(10009)
        self.game.routes[2].stops[3] = self.game.stop(10003)
        self.calls = self.game.trackNaming()
        self.game.tick()
        self.game.names[1] = self.game.rename(1)
        self.old = self.game.rename(2)
        self.game.tick()
        self.initial = fetched_commands(self.game)
        self.before = self.calls.total

    def when_applying_the_outdated_name_then_the_current_one(self):
        self.game.routes[1].stops[2] = self.game.stop(10009)
        self.game.routes[1].stops[3] = self.game.stop(10003)
        self.game.names[2] = self.old
        self.game.tick()

        self.after_stale = fetched_commands(self.game)
        self.updated_calls = self.calls.total
        self.game.names[2] = 'York · Bus 02: Center — North'
        self.game.tick()

    def then_the_outdated_name_should_not_trigger_coloring(self):
        assert self.old == 'York · Bus 02: Center — North via Museum'
        assert self.updated_calls == self.before + 1
        assert self.initial == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': 1, 'color': [0.85, 0.1275, 0.1275]},
        ]
        assert self.after_stale == self.initial

    def and_applying_the_current_name_should_color_only_the_renamed_line(self):
        assert self.calls.total == self.updated_calls
        assert fetched_commands(self.game) == CommandsSchema % [
            *self.initial,
            {'type': CommandType.COLOR, 'lineId': 2, 'color': [0.85, 0.1275, 0.1275]},
        ]
