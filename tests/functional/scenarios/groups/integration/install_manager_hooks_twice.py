import vedro

from contexts.groups import opened_line_manager


class Scenario(vedro.Scenario):
    subject = 'install the manager hooks twice without wrapping the builtins again'

    def given_open_manager(self):
        self.manager = opened_line_manager()

    def when_installing_again(self):
        self.unchanged = self.manager.ui.reinstall()

    def then_the_original_hooks_should_remain_installed(self):
        assert self.unchanged
        self.manager.rows()
        assert self.manager.ui.observed.groupingEnabled
