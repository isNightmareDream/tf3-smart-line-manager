import vedro
from d42 import schema

from contexts.groups import fetched_section_classes, revealed_sections
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    Both hidden lower sections have temporarily opened for the selected line.
    The player clears the selection.

    Expected result: Both sections are hidden again.
    """

    subject = 'fold hidden sections back when the selection clears'

    def given_one_selected_line_revealing_both_sections(self):
        self.game, self.revealed = revealed_sections()

    def when_clearing_the_selection(self):
        LineManagerApi(self.game).clear_selection()

    def then_both_sections_should_have_been_visible(self):
        assert self.revealed == schema.list.len(0)

    def and_it_should_restore_the_hidden_flags(self):
        assert fetched_section_classes(self.game) == schema.list(schema.str) % [
            'slm-hide-vehicles',
            'slm-hide-stops',
        ]
