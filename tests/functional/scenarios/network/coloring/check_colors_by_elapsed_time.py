import vedro

from contexts.network import created_network_with_lines, fetched_commands
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    subject = 'check colors after half a second regardless of frame count'

    def given_renamed_line(self):
        self.game = created_network_with_lines(count=1)
        self.game.frame()
        self.game.names[1] = self.game.rename(1)

    def when_many_frames_pass_and_the_interval_expires(self):
        self.game.advance(499_999)
        for _ in range(120):
            self.game.frame()

        self.before = fetched_commands(self.game)
        self.game.advance(1)
        self.game.frame()

    def then_the_color_should_only_change_at_the_boundary(self):
        assert self.before == CommandsSchema.len(0)
        assert fetched_commands(self.game) == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': 1, 'color': [0.85, 0.1275, 0.1275]},
        ]
