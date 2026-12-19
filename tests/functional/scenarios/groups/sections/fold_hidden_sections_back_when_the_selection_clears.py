import vedro

from contexts.groups import hidden_sections_with_cleared_selection


class Scenario(vedro.Scenario):
    """
    The player has hidden both lower sections and viewed a single line.
    The player clears the selection.

    Expected result: the sections fold back into their hidden state.
    """

    subject = 'fold hidden sections back when the selection clears'

    def given_hidden_sections_and_cleared_selection(self):
        self.manager = hidden_sections_with_cleared_selection()

    def when_redraw_window(self):
        self.manager.rows()

    def then_it_should_restore_the_hidden_flags(self):
        assert self.manager.applied_classes() == [
            'slm-hide-vehicles',
            'slm-hide-stops',
        ]
