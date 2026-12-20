import vedro

from contexts.groups import hidden_sections_with_one_selected_line


class Scenario(vedro.Scenario):
    """
    The player has hidden both lower sections and viewed a single line.
    The player clears the selection.

    Expected result: the sections fold back into their hidden state.
    """

    subject = 'fold hidden sections back when the selection clears'

    def given_one_selected_line_revealing_both_sections(self):
        self.manager = hidden_sections_with_one_selected_line()
        self.manager.rows()
        self.revealed = self.manager.applied_classes()

    def when_clearing_the_selection(self):
        self.manager.ui.clearSelection()
        self.manager.rows()

    def then_it_should_restore_the_hidden_flags(self):
        assert self.revealed == []
        assert self.manager.applied_classes() == [
            'slm-hide-vehicles',
            'slm-hide-stops',
        ]
