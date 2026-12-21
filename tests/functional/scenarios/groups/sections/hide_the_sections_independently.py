import vedro
from d42 import schema

from contexts.groups import fetched_section_classes, hidden_vehicle_section
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The vehicles section is hidden.
    The player hides the stops section.

    Expected result: Both sections are hidden independently.
    """

    subject = 'hide the sections independently'

    def given_hidden_vehicle_section(self):
        self.game = hidden_vehicle_section()

    def when_hide_stops(self):
        LineManagerApi(self.game).press('toggle-stops')

    def then_it_should_flag_both_sections(self):
        assert fetched_section_classes(self.game) == schema.list(schema.str) % [
            'slm-hide-vehicles',
            'slm-hide-stops',
        ]
