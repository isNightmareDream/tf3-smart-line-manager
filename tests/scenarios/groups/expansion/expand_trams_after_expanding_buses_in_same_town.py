import vedro

from contexts.groups import expanded_buses_with_local_tram
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
        The player expanded York under Buses.
        The player expands Trams in the same town.

        Expected result: York under Trams stays collapsed independently of Buses.
    """
    subject = "expand trams after expanding buses in same town"

    def given_local_tram_and_buses(self):
        self.manager = expanded_buses_with_local_tram()

    def when_expand_trams(self):
        self.response = self.manager.click('+  Trams  (1)')

    def then_it_should_keep_the_tram_subgroup_closed(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (2)', '      −  York  (2)', 1, 2, '+  Intercity  (1)',
            '−  Trams  (1)', '      +  York  (1)', '+  Trucks  (1)', '+  Depots  (1)',
        ]
