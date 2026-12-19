import vedro

from contexts.groups import opened_line_manager


class Scenario(vedro.Scenario):
    subject = 'keep a previous window callback from changing the current window'

    def given_reopened_manager(self):
        self.manager = opened_line_manager()
        self.previous_click = self.manager.ui.controlClick('toggle-vehicles')
        self.manager.reopen()

    def when_the_previous_callback_runs(self):
        self.previous_click()
        self.manager.rows()

    def then_both_sections_should_stay_visible(self):
        assert self.manager.applied_classes() == []
