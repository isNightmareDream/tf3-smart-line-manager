import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'report color recovery only after a successful coloring batch'

    def given_two_lines_and_a_failed_color_command(self):
        self.game = created_network_with_lines(count=2)
        self.log = self.game.captureLog()
        self.game.tick()
        self.game.failColor(2)

    def when_coloring_both_lines_twice(self):
        for _ in range(2):
            for line in (1, 2):
                self.game.names[line] = self.game.rename(line)
            self.game.tick()
            self.game.tick()
            for line in (1, 2):
                self.game.names[line] = 'Manual'
            self.game.tick()

    def then_neither_an_idle_scan_nor_a_partial_success_should_clear_the_failure(self):
        assert len(self.log) == 1
        assert self.log[1].startswith('warning: [SLM] Line coloring failed: line 2:')
        assert 'color command failed' in self.log[1]
        assert len(self.game.commands) == 2

    def and_a_successful_batch_should_report_recovery_once(self):
        self.game.failColor(None)
        self.game.names[2] = self.game.rename(2)
        self.game.tick()
        self.game.tick()
        assert len(self.log) == 2
        assert self.log[2] == 'message: [SLM] Line coloring recovered'
