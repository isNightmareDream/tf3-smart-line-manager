import vedro

from contexts.groups import expanded_bus_group


class Scenario(vedro.Scenario):
    subject = 'reopen the manager with visible sections and the previous group expansion'

    def given_hidden_sections(self):
        self.manager = expanded_bus_group()
        self.manager.press('toggle-vehicles')
        self.manager.press('toggle-stops')

    def when_reopening(self):
        self.rows = self.manager.reopen()

    def then_the_new_window_should_show_both_sections(self):
        assert self.manager.applied_classes() == []
        assert self.manager.control_tooltip('toggle-vehicles') == 'Hide vehicles'
        assert self.manager.control_tooltip('toggle-stops') == 'Hide stops'

    def and_the_bus_group_should_stay_open(self):
        assert self.rows[0].startswith('−  Buses')
