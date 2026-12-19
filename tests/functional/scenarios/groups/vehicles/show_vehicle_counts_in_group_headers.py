import vedro

from contexts.groups import created_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Every line runs one vehicle.
    The player opens the manager in the vehicle view.

    Expected result: each line group shows its vehicle count; the depot group does not.
    """

    subject = 'show vehicle counts in group headers'

    def given_manager(self):
        self.manager = created_line_manager()

    def when_open_manager(self):
        self.response = self.manager.rows()

    def then_it_should_count_vehicles_per_group(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
