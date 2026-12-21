import vedro
from d42 import schema

from contexts.coloring import retried_coloring_after_partial_failures
from contexts.network import fetched_commands
from interfaces.network import NetworkApi
from library.enums.command_type import CommandType
from schemas.network import CommandsSchema


class Scenario(vedro.Scenario):
    """
    The game tries to color two lines, but only the first changes color.
    The game checks again once the problem is fixed.

    Expected result: The log shows one warning and one recovery message. The second line gets its color.
    """

    subject = 'report partial line color failure'

    def given_retried_coloring_after_partial_failures(self):
        self.game, self.log, self.before_recovery, self.warnings = retried_coloring_after_partial_failures()

    def when_scan_lines(self):
        NetworkApi(self.game).scan_lines()

    def then_the_failure_should_be_reported_once(self):
        assert self.warnings == schema.list(
            [schema.str.contains('warning: [SLM] Line coloring failed: line 2:')]
        )

    def and_the_warning_should_identify_the_failed_command(self):
        assert self.warnings == schema.list([schema.str.contains('color command failed')])

    def and_only_the_first_line_should_be_colored_before_recovery(self):
        assert self.before_recovery == CommandsSchema % [
            {'type': CommandType.COLOR, 'lineId': 1, 'color': [0.85, 0.1275, 0.1275]},
            {'type': CommandType.COLOR, 'lineId': 1, 'color': [0.85, 0.1275, 0.1275]},
        ]

    def and_recovery_should_be_reported_once(self):
        assert list(self.log.values()) == schema.list(schema.str) % [
            *self.warnings,
            'message: [SLM] Line coloring recovered',
        ]

    def and_the_second_line_should_receive_its_color(self):
        assert fetched_commands(self.game) == CommandsSchema % [
            *self.before_recovery,
            {'type': CommandType.COLOR, 'lineId': 2, 'color': [0.85, 0.1275, 0.1275]},
        ]
