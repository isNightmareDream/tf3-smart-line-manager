import vedro

from contexts.groups import switched_to_ungrouped_view
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
        The player temporarily disabled grouping in town view.
        A new session starts with the same mod settings.

        Expected result: the configured town view replaces the temporary choice.
    """
    subject = "restart session after disabling grouping"

    def given_disabled_grouping(self):
        self.manager = switched_to_ungrouped_view()

    def when_restart_session(self):
        self.manager.restart_session()

    def then_it_should_use_the_configured_view(self):
        assert self.manager.ui.observed.mode == GroupingMode.TOWN
