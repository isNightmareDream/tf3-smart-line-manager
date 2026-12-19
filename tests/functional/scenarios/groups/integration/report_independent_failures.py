import vedro

from contexts.groups import created_line_manager


class Scenario(vedro.Scenario):
    subject = 'track vehicle count and grouping failures independently across refreshes'

    def given_unavailable_fleet_counts(self):
        self.manager = created_line_manager()
        self.log = self.manager.ui.captureLog()
        self.state = self.manager.ui.observed
        self.state.failMap = True
        self.manager.rows()
        self.manager.refresh()

    def when_grouping_fails_and_then_recovers(self):
        self.state.failBuild = True
        self.manager.refresh()
        self.manager.rows()
        self.state.failBuild = False
        self.rows = self.manager.rows()

    def then_only_grouping_has_recovered(self):
        assert self.rows[0] == '+  Buses  (3)'
        assert len(self.log) == 3
        assert self.log[1].startswith('warning: [SLM] Fleet counts failed:')
        assert self.log[2].startswith('warning: [SLM] Line grouping failed:')
        assert self.log[3] == 'message: [SLM] Line grouping recovered'

    def and_fleet_counts_should_recover_separately(self):
        self.state.failMap = False
        self.manager.refresh()
        self.manager.refresh()
        assert self.manager.rows()[0] == '+  Buses  (3)  ·  3  veh.'
        assert len(self.log) == 4
        assert self.log[4] == 'message: [SLM] Fleet counts recovered'
