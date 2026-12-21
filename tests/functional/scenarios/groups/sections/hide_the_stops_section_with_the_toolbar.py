import vedro
from d42 import schema

from contexts.groups import created_line_manager, fetched_control_tooltip, fetched_section_classes
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The Line Manager shows grouped lines.
    The player hides stops using the toolbar button.

    Expected result: The stops section disappears and the button offers to show it.
    """

    subject = 'hide the stops section with the toolbar'

    def given_manager(self):
        self.game = created_line_manager()

    def when_hide_stops(self):
        LineManagerApi(self.game).press('toggle-stops')

    def then_it_should_flag_the_stops_section(self):
        assert fetched_section_classes(self.game) == schema.list(schema.str) % ['slm-hide-stops']

    def and_it_should_offer_to_restore_the_section(self):
        assert fetched_control_tooltip(self.game, 'toggle-stops') == schema.str('Show stops')
