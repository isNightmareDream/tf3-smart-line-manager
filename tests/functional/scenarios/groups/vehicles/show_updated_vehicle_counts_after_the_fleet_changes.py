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
        self.before = self.manager.rows()
        self.initial_reads = self.manager.ui.observed.fleetReads

    def when_refresh_timer_fires(self):
        self.manager.refresh()
        self.response = self.manager.rows()

    def then_the_previous_counts_should_be_cached_until_refresh(self):
        assert self.initial_reads == 1
        assert self.before == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]

    def and_it_should_count_the_new_vehicle(self):
        assert self.manager.ui.observed.fleetReads == 2
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  4  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
