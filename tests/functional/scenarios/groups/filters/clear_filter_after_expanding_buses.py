import vedro

from contexts.groups import filtered_line_manager
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player has expanded the bus group and applied a filter.
    The player clears the filter.

    Expected result: Only the bus group stays expanded.
    """

    subject = 'clear filter after expanding buses'

    def given_filtered_lines(self):
        self.game = filtered_line_manager()

    def when_clear_filter(self):
        self.response = LineManagerApi(self.game).rows()

    def then_it_should_restore_the_previous_view(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      +  York  (2)  ·  2  veh.',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
