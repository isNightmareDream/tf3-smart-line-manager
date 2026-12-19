import vedro

from contexts.groups import expanded_bus_group
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    York and Zurich appear under buses.
    The player expands York.

    Expected result: the manager should show both lines before the next town.
    """

    subject = 'expand town with multiple bus lines'

    def given_expanded_bus_group(self):
        self.manager = expanded_bus_group()

    def when_expand_town(self):
        self.response = self.manager.click('      +  York  (2)  ·  2  veh.')

    def then_it_should_show_both_lines_before_the_next_town(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      −  York  (2)  ·  2  veh.',
            1,
            2,
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
