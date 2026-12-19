import vedro

from contexts.groups import opened_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    subject = 'keep groups collapsed when a deleted line remains in the native list'

    def given_collapsed_groups(self):
        self.manager = opened_line_manager()

    def when_a_line_disappears_before_the_next_step(self):
        self.manager.ui.observed.deleted = 1
        self.rows = self.manager.rows()

    def then_deletion_should_not_activate_search_expansion(self):
        assert self.rows == GroupRowsSchema % [
            '+  Buses  (2)  ·  2  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
