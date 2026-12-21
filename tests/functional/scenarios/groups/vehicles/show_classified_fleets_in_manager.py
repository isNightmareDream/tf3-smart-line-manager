import vedro

from contexts.groups import created_manager_with_trams, fetched_fleet_reads
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema
from schemas.network import FleetReadsSchema


class Scenario(vedro.Scenario):
    """
    One bus serves the first line and two trams serve the second.
    The player opens the Line Manager.

    Expected result: Separate bus and tram groups show their vehicle counts.
    """

    subject = 'show classified fleets in manager'

    def given_bus_and_tram_lines(self):
        self.game = created_manager_with_trams()

    def when_opening_manager(self):
        self.rows = LineManagerApi(self.game).rows()

    def then_headers_should_show_vehicle_types_and_counts(self):
        assert self.rows == GroupRowsSchema % [
            '+  Buses  (1)  ·  1  veh.',
            '+  Trams  (1)  ·  2  veh.',
        ]

    def and_one_fleet_map_should_supply_both(self):
        assert fetched_fleet_reads(self.game.ui.network) == FleetReadsSchema % {'maps': 1, 'lines': 0}
