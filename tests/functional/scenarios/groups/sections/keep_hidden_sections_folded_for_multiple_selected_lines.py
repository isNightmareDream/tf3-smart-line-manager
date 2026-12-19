import vedro

from contexts.groups import hidden_sections_with_two_selected_lines


class Scenario(vedro.Scenario):
    """
    The player has hidden both lower sections and selects two lines for a bulk action.
    The manager redraws the window.

    Expected result: the sections stay folded while several lines are selected.
    """

    subject = 'keep hidden sections folded for multiple selected lines'

    def given_hidden_sections_and_two_lines(self):
        self.manager = hidden_sections_with_two_selected_lines()

    def when_redraw_window(self):
        self.manager.rows()

    def then_it_should_keep_the_hidden_flags(self):
        assert self.manager.applied_classes() == [
            'slm-hide-vehicles',
            'slm-hide-stops',
        ]
