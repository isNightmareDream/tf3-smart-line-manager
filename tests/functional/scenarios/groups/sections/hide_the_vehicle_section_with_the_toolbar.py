import vedro

from contexts.groups import created_line_manager


class Scenario(vedro.Scenario):
    """
    The player is viewing grouped lines.
    The player hides the vehicle section with the toolbar icon.

    Expected result: the manager window flags the section as hidden and offers to restore it.
    """

    subject = 'hide the vehicle section with the toolbar'

    def given_manager(self):
        self.manager = created_line_manager()

    def when_hide_vehicles(self):
        self.manager.press('toggle-vehicles')

    def then_it_should_flag_the_vehicle_section(self):
        assert self.manager.applied_classes() == ['slm-hide-vehicles']

    def and_it_should_offer_to_restore_the_section(self):
        assert self.manager.control_tooltip('toggle-vehicles') == 'Show vehicles'
