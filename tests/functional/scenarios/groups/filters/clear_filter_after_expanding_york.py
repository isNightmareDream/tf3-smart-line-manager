import vedro

from contexts.groups import filtered_expanded_york
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player has expanded York’s bus lines and filtered one out.
    The player clears the filter.

    Expected result: Both York lines appear. Other subgroups stay collapsed.
    """

    subject = 'clear filter after expanding york'

    def given_filtered_york(self):
        self.game = filtered_expanded_york()

    def when_clearing_filter(self):
        self.rows = LineManagerApi(self.game).rows()

    def then_york_should_reopen_with_both_lines(self):
        assert self.rows == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      −  York  (2)  ·  2  veh.',
            1,
            2,
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
