import vedro
from d42 import schema

from contexts.groups import created_line_manager, fetched_section_classes, hidden_sections
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The player has hidden both lower sections and selected one line.
    The Line Manager refreshes the window.

    Expected result: Both sections expand to show the line details.
    """

    subject = 'reveal hidden sections for a selected line'

    def given_hidden_sections_and_one_line(self):
        self.game = hidden_sections(created_line_manager(), selected=(1,))

    def when_redraw_window(self):
        LineManagerApi(self.game).rows()

    def then_it_should_drop_the_hidden_flags(self):
        assert fetched_section_classes(self.game) == schema.list.len(0)
