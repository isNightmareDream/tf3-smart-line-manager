import vedro
from d42 import schema

from contexts.groups import fetched_section_classes, hidden_vehicle_section
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The vehicles section is hidden.
    The player uses the toolbar button to show it.

    Expected result: The vehicles section is visible again.
    """

    subject = 'restore a hidden section'

    def given_hidden_vehicle_section(self):
        self.game = hidden_vehicle_section()
        self.hidden = fetched_section_classes(self.game)

    def when_show_vehicles(self):
        LineManagerApi(self.game).press('toggle-vehicles')

    def then_the_vehicle_section_should_have_been_hidden(self):
        assert self.hidden == schema.list(schema.str) % ['slm-hide-vehicles']

    def and_it_should_drop_the_hidden_flag(self):
        assert fetched_section_classes(self.game) == schema.list.len(0)
