import vedro
from d42 import schema

from contexts.groups import fetched_section_classes, reopened_manager_with_previous_callback
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The player has reopened the Line Manager.
    The hide vehicles button from the previous window fires.

    Expected result: Both sections stay visible in the new window.
    """

    subject = 'ignore a previous window toggle'

    def given_reopened_manager(self):
        self.game, self.previous_click = reopened_manager_with_previous_callback()

    def when_the_previous_callback_runs(self):
        LineManagerApi(self.game).invoke_callback(self.previous_click)

    def then_both_sections_should_stay_visible(self):
        assert fetched_section_classes(self.game) == schema.list.len(0)
