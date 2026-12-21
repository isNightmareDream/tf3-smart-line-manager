import vedro
from d42 import schema

from contexts.groups import created_line_manager, fetched_section_classes, hidden_sections
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The player has hidden both lower sections and selected two lines.
    The Line Manager refreshes the window.

    Expected result: Both sections stay hidden while multiple lines are selected.
    """

    subject = 'keep hidden sections folded for multiple selected lines'

    def given_hidden_sections_and_two_lines(self):
        self.game = hidden_sections(created_line_manager(), selected=(1, 2))

    def when_redraw_window(self):
        LineManagerApi(self.game).rows()

    def then_it_should_keep_the_hidden_flags(self):
        assert fetched_section_classes(self.game) == schema.list(schema.str) % [
            'slm-hide-vehicles',
            'slm-hide-stops',
        ]
