import vedro

from contexts.groups import created_line_manager


class Scenario(vedro.Scenario):
    """
    The player has hidden the vehicle section.
    The player hides the stops section as well.

    Expected result: both sections carry their own hidden flags independently.
    """

    subject = 'hide the sections independently'

    def given_hidden_vehicle_section(self):
        self.manager = created_line_manager()
        self.manager.press('toggle-vehicles')

    def when_hide_stops(self):
        self.manager.press('toggle-stops')

    def then_it_should_flag_both_sections(self):
        assert self.manager.applied_classes() == [
            'slm-hide-vehicles',
            'slm-hide-stops',
        ]
