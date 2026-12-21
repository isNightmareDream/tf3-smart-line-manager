import vedro
from d42 import schema

from contexts.groups import opened_line_manager
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The Line Manager is already open.
    The mod installs the Line Manager event handlers again.

    Expected result: The original handlers remain in place and grouping works.
    """

    subject = 'install manager hooks twice'

    def given_open_manager(self):
        self.game = opened_line_manager()

    def when_installing_again(self):
        self.unchanged = LineManagerApi(self.game).reinstall()

    def then_the_original_hooks_should_remain_installed(self):
        assert self.unchanged == schema.bool(True)

    def and_grouping_should_remain_enabled(self):
        assert self.game.ui.observed.groupingEnabled == schema.bool(True)
