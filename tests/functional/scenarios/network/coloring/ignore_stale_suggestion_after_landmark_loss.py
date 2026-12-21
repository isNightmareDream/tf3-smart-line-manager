import vedro
from d42 import schema

from contexts.coloring import applied_current_name_after_stale_suggestion
from contexts.network import fetched_commands
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
    The museum stop no longer distinguishes the two lines.
    The player applies the old suggestion to the second line, then the updated one.

    Expected result: The second line gets a color only after the player applies the updated name.
    """

    subject = 'ignore a stale suggestion after landmark loss'

    def given_applied_current_name_after_stale_suggestion(self):
        self.game, self.calls, self.old, self.initial, self.before, self.after_stale, self.updated_calls = (
            applied_current_name_after_stale_suggestion()
        )

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_the_old_suggestion_should_include_the_museum(self):
        assert self.old == schema.str('York · Bus 02: Center — North via Museum')

    def and_only_one_name_should_be_recalculated(self):
        assert self.updated_calls == schema.int(self.before + 1)

    def and_only_the_first_line_should_be_colored_initially(self):
        assert self.initial == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': 1, 'color': [0.85, 0.1275, 0.1275]},
        ]

    def and_the_stale_name_should_not_trigger_coloring(self):
        assert self.after_stale == CommandsSchema % self.initial

    def and_the_current_name_should_reuse_the_calculation(self):
        assert self.calls.total == schema.int(self.updated_calls)

    def and_only_the_second_line_should_receive_a_new_color(self):
        assert fetched_commands(self.game) == CommandsSchema % [
            *self.initial,
            {'type': CommandType.COLOR, 'lineId': 2, 'color': [0.85, 0.1275, 0.1275]},
        ]
