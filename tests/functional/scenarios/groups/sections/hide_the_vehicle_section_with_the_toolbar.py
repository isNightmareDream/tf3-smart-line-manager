import vedro
from d42 import schema

from contexts.groups import created_line_manager, fetched_control_tooltip, fetched_section_classes
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The Line Manager shows grouped lines.
    The player hides vehicles using the toolbar button.

    Expected result: The vehicles section disappears and the button offers to show it.
    """

    subject = 'hide the vehicle section with the toolbar'

    def given_manager(self):
        self.game = created_line_manager()

    def when_hide_vehicles(self):
        LineManagerApi(self.game).press('toggle-vehicles')

    def then_it_should_flag_the_vehicle_section(self):
        assert fetched_section_classes(self.game) == schema.list(schema.str) % ['slm-hide-vehicles']

    def and_it_should_offer_to_restore_the_section(self):
        assert fetched_control_tooltip(self.game, 'toggle-vehicles') == schema.str('Show vehicles')
