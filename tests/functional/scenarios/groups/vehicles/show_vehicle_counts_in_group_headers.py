import vedro

from contexts.groups import created_manager_with_mixed_fleet_sizes
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The first line has three vehicles and the third has two.
    The player opens the Line Manager with lines grouped by vehicle type.

    Expected result: Line group headers show vehicle counts. The depot header has no vehicle count.
    """

    subject = 'show vehicle counts in group headers'

    def given_manager(self):
        self.game = created_manager_with_mixed_fleet_sizes()

    def when_open_manager(self):
        self.response = LineManagerApi(self.game).rows()

    def then_it_should_count_vehicles_per_group(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  5  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  2  veh.',
            '+  Depots  (1)',
        ]
