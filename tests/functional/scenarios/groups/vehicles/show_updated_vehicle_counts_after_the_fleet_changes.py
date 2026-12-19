import vedro

from contexts.groups import resized_fleet_on_first_line
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The manager is open and the first line has received an extra vehicle.
    The periodic refresh updates the line list.

    Expected result: the bus group header counts the new vehicle.
    """

    subject = 'show updated vehicle counts after the fleet changes'

    def given_opened_manager_with_resized_fleet(self):
        self.manager = resized_fleet_on_first_line()

    def when_refresh_timer_fires(self):
        assert self.manager.rows()[0] == '+  Buses  (3)  ·  3  veh.'
        assert self.manager.ui.observed.fleetReads == 1
        self.manager.refresh()
        self.response = self.manager.rows()

    def then_it_should_count_the_new_vehicle(self):
        assert self.manager.ui.observed.fleetReads == 2
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  4  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
