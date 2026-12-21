import vedro
from d42 import schema

from contexts.groups import (
    created_network_with_trams,
    fetched_fleet_reads,
    fetched_vehicle_total,
    fetched_vehicle_types,
)
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.groups import VehicleCountsSchema, VehicleTypesSchema
from schemas.network import FleetReadsSchema


class Scenario(vedro.Scenario):
    """
    The full vehicle list lacks data for the second line. The third line has no vehicles.
    The Line Manager groups the lines.

    Expected result: Only the second line needs a separate lookup. Vehicle types and counts are correct.
    """

    subject = 'complete partial fleet map ({mode})'

    @vedro.params('vehicle')
    @vedro.params('cargo')
    def __init__(self, mode):
        self.mode = mode.upper()

    def given_a_missing_fleet_and_an_explicitly_empty_fleet(self):
        self.game = created_network_with_trams(partial=True)

    def when_building_the_groups(self):
        self.groups = NetworkApi(self.game).build_groups(self.mode)

    def then_it_should_read_only_the_required_fleets(self):
        assert fetched_fleet_reads(self.game) == FleetReadsSchema % {'maps': 1, 'lines': 1}

    def and_it_should_classify_the_lines(self):
        assert fetched_vehicle_types(self.groups) == VehicleTypesSchema % {2: VehicleType.TRAM}

    def and_it_should_count_vehicles_per_line(self):
        assert dict(self.groups.vehicles) == VehicleCountsSchema % {1: 1, 2: 2, 3: 0}

    def and_it_should_count_all_vehicles_across_groups(self):
        assert fetched_vehicle_total(self.groups) == schema.int(3)
