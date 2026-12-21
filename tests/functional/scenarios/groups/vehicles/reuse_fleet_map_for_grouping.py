import vedro
from d42 import optional

from contexts.groups import created_network_with_trams, fetched_fleet_reads, fetched_vehicle_types
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.groups import VehicleCountsSchema, VehicleTypesSchema
from schemas.network import FleetReadsSchema


class Scenario(vedro.Scenario):
    """
    The first line has one bus and the second has two trams.
    The Line Manager groups the lines.

    Expected result: The full list provides vehicle types and counts without separate lookups.
    """

    subject = 'reuse fleet map for grouping ({mode})'

    @vedro.params('vehicle')
    @vedro.params('cargo')
    def __init__(self, mode):
        self.mode = mode.upper()

    def given_two_lines_with_different_fleets(self):
        self.game = created_network_with_trams()

    def when_groups_are_built(self):
        self.groups = NetworkApi(self.game).build_groups(self.mode)

    def then_it_should_read_only_the_required_fleets(self):
        assert fetched_fleet_reads(self.game) == FleetReadsSchema % {'maps': 1, 'lines': 0}

    def and_it_should_classify_the_lines(self):
        assert fetched_vehicle_types(self.groups) == VehicleTypesSchema % {
            1: VehicleType.BUS,
            2: VehicleType.TRAM,
        }

    def and_it_should_count_vehicles_per_line(self):
        assert dict(self.groups.vehicles) == VehicleCountsSchema % {1: 1, 2: 2, 3: optional.absent}
