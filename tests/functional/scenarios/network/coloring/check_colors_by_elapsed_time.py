import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'check colors after half a second regardless of frame count'

    def given_renamed_line(self):
        self.game = created_network_with_lines(count=1)
        self.game.frame()
        self.game.names[1] = self.game.rename(1)

    def when_many_frames_pass_before_the_interval(self):
        self.game.advance(499_999)
        for _ in range(120):
            self.game.frame()

    def then_the_color_should_only_change_at_the_boundary(self):
        assert len(self.game.commands) == 0
        self.game.advance(1)
        self.game.frame()
        assert len(self.game.commands) == 1
