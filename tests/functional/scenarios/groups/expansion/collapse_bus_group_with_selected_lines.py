import vedro

from contexts.groups import selected_bus_lines
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player selected two buses in York.
    The player collapses the bus group.

    Expected result: the collapsed heading shows the hidden selection count.
    """

    subject = 'collapse bus group with selected lines'

    def given_selected_lines(self):
        self.manager = selected_bus_lines()

    def when_collapse_bus_group(self):
        self.response = self.manager.click('−  Buses  (3)  ·  3  veh.')

    def then_it_should_show_the_selected_count(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh. · Selected: 2',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
