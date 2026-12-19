import vedro
from d42 import schema

from contexts.groups import fetched_selection, selected_york_lines
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Every line of the York subgroup is already selected.
    The player uses the select control of the subgroup.

    Expected result: the subgroup's lines leave the selection.
    """

    subject = 'deselect a fully selected group'

    def given_fully_selected_subgroup(self):
        self.manager = selected_york_lines()

    def when_select_york(self):
        self.response = self.manager.select_group('      +  York  (2)')

    def then_it_should_clear_the_subgroup_lines(self):
        assert fetched_selection(self.manager) == schema.list.len(0)
        observed = self.manager.ui.observed
        assert observed.removed and observed.fleetUpdates == 1
        assert sorted(observed.fleet.values()) == [101, 201]

    def and_it_should_drop_the_selected_counts(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      +  York  (2)  ·  2  veh.',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
