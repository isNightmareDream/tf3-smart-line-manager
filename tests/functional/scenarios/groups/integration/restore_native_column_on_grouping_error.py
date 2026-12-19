import vedro

from contexts.groups import created_line_manager


class Scenario(vedro.Scenario):
    subject = 'restore the native column and filter when grouping fails'

    def given_unavailable_classification(self):
        self.manager = created_line_manager()
        self.manager.ui.failBuild()

    def when_opening_the_filtered_list(self):
        self.rows = self.manager.rows(hidden=1)

    def then_the_native_list_should_still_work(self):
        observed = self.manager.ui.observed
        assert observed.originalRenderer and observed.originalFilter
        assert not observed.groupingEnabled
        assert self.rows == [2, 3, 4, 5, 99]
        assert 'classification unavailable' in observed.warning

    def and_grouping_should_recover_on_the_next_render(self):
        self.manager.ui.observed.failBuild = False
        self.manager.rows()
        assert self.manager.ui.observed.groupingEnabled
