import vedro

from contexts.groups import hidden_sections_with_one_selected_line


class Scenario(vedro.Scenario):
    """
    The player has hidden both lower sections and selects a single line.
    The manager redraws the window.

    Expected result: the hidden sections unfold to show the line's details.
    """

    subject = 'reveal hidden sections for a selected line'

    def given_hidden_sections_and_one_line(self):
        self.manager = hidden_sections_with_one_selected_line()

    def when_redraw_window(self):
        self.manager.rows()

    def then_it_should_drop_the_hidden_flags(self):
        assert self.manager.applied_classes() == []
