import vedro

from contexts.groups import created_line_manager


class Scenario(vedro.Scenario):
    """
    The player has hidden the vehicle section.
    The player restores it with the toolbar icon.

    Expected result: the manager window drops the hidden flag.
    """

    subject = 'restore a hidden section'

    def given_hidden_vehicle_section(self):
        self.manager = created_line_manager()
        self.manager.press('toggle-vehicles')
        self.hidden = self.manager.applied_classes()

    def when_show_vehicles(self):
        self.manager.press('toggle-vehicles')

    def then_it_should_drop_the_hidden_flag(self):
        assert self.hidden == ['slm-hide-vehicles']
        assert self.manager.applied_classes() == []
