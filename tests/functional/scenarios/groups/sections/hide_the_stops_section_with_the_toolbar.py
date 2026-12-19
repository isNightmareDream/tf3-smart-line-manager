import vedro

from contexts.groups import created_line_manager


class Scenario(vedro.Scenario):
    """
    The player is viewing grouped lines.
    The player hides the stops section with the toolbar icon.

    Expected result: the manager window flags the stops section as hidden.
    """

    subject = 'hide the stops section with the toolbar'

    def given_manager(self):
        self.manager = created_line_manager()

    def when_hide_stops(self):
        self.manager.press('toggle-stops')

    def then_it_should_flag_the_stops_section(self):
        assert self.manager.applied_classes() == ['slm-hide-stops']

    def and_it_should_offer_to_restore_the_section(self):
        assert self.manager.control_tooltip('toggle-stops') == 'Show stops'
