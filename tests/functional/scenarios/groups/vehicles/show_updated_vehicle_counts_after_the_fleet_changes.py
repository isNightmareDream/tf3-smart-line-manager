import vedro
from d42 import schema

from contexts.groups import resized_fleet_on_first_line
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    A vehicle joined the first line while the Line Manager was open.
    The list refresh timer fires.

    Expected result: The old counts remain until the refresh. The bus group then includes the new vehicle.
    """

    subject = 'show updated vehicle counts after the fleet changes'

    def given_opened_manager_with_resized_fleet(self):
        self.game, self.before, self.initial_reads = resized_fleet_on_first_line()

    def when_refresh_timer_fires(self):
        self.response = LineManagerApi(self.game).refresh()

    def then_it_should_have_read_the_fleet_once_before_refresh(self):
        assert self.initial_reads == schema.int(1)

    def and_the_previous_counts_should_be_cached_until_refresh(self):
        assert self.before == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]

    def and_it_should_read_the_fleet_again_on_refresh(self):
        assert self.game.ui.observed.fleetReads == schema.int(2)

    def and_it_should_count_the_new_vehicle(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  4  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
