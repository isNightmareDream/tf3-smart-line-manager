import vedro

from contexts.network import created_network_with_lines, fetched_commands
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    subject = 'report color recovery only after a successful coloring batch'

    def given_two_lines_and_a_failed_color_command(self):
        self.game = created_network_with_lines(count=2)
        self.log = self.game.captureLog()
        self.game.tick()
        self.game.failColor(2)

    def when_two_partial_failures_are_followed_by_a_successful_batch(self):
        for _ in range(2):
            for line in (1, 2):
                self.game.names[line] = self.game.rename(line)
            self.game.tick()
            self.game.tick()
            for line in (1, 2):
                self.game.names[line] = 'Manual'
            self.game.tick()

        self.before_recovery = fetched_commands(self.game)
        self.warnings = list(self.log.values())
        self.game.failColor(None)
        self.game.names[2] = self.game.rename(2)
        self.game.tick()
        self.game.tick()

    def then_neither_an_idle_scan_nor_a_partial_success_should_clear_the_failure(self):
        assert len(self.warnings) == 1
        assert self.warnings[0].startswith('warning: [SLM] Line coloring failed: line 2:')
        assert 'color command failed' in self.warnings[0]
        assert self.before_recovery == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': 1, 'color': [0.85, 0.1275, 0.1275]},
            {'type': CommandType.COLOR, 'lineId': 1, 'color': [0.85, 0.1275, 0.1275]},
        ]

    def and_a_successful_batch_should_report_recovery_once(self):
        assert list(self.log.values()) == [*self.warnings, 'message: [SLM] Line coloring recovered']
        assert fetched_commands(self.game) == CommandsSchema % [
            *self.before_recovery,
            {'type': CommandType.COLOR, 'lineId': 2, 'color': [0.85, 0.1275, 0.1275]},
        ]
