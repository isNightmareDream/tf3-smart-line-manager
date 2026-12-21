import vedro
from d42 import schema

from contexts.groups import restored_classification
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    Line types can be identified again after an error.
    The Line Manager refreshes the list.

    Expected result: Grouping works again.
    """

    subject = 'recover grouping after classification failure'

    def given_classification_available_again(self):
        self.game = restored_classification()

    def when_redrawing_the_list(self):
        LineManagerApi(self.game).rows()

    def then_grouping_should_resume(self):
        assert self.game.ui.observed.groupingEnabled == schema.bool(True)
