import vedro

from contexts.groups import opened_line_manager


class Scenario(vedro.Scenario):
    subject = 'update selection counts without rereading line components'

    def given_collapsed_groups(self):
        self.manager = opened_line_manager()
        self.reads = self.manager.ui.observed.componentReads

    def when_selecting_a_line(self):
        self.manager.ui.selectLine(1)
        self.rows = self.manager.rows()

    def then_the_count_should_follow_the_selection(self):
        assert self.rows[0].endswith('Selected: 1')
        self.manager.ui.clearSelection()
        assert 'Selected' not in self.manager.rows()[0]

    def and_the_snapshot_should_be_reused(self):
        assert self.manager.ui.observed.componentReads == self.reads
        assert self.manager.ui.observed.builds == 1
        assert self.manager.ui.observed.treeBuilds == 1
