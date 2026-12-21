import vedro
from d42 import schema

from contexts.groups import failed_fleet_map, fetched_fleet_reads, fetched_vehicle_types
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.groups import VehicleTypesSchema
from schemas.network import FleetReadsSchema


class Scenario(vedro.Scenario):
    """
    The full vehicle list is unavailable and the second line now has a bus.
    The Line Manager regroups the lines.

    Expected result: The line’s vehicles determine its type. Vehicle counts are hidden.
    """

    subject = 'classify lines after fleet map failure ({mode})'

    @vedro.params('vehicle')
    @vedro.params('cargo')
    def __init__(self, mode):
        self.mode = mode.upper()

    def given_unavailable_fleet_data(self):
        self.game = failed_fleet_map(self.mode)

    def when_rebuilding_groups(self):
        self.groups = NetworkApi(self.game).build_groups(self.mode)

    def then_it_should_read_only_the_required_fleets(self):
        assert fetched_fleet_reads(self.game) == FleetReadsSchema % {'maps': 2, 'lines': 2}

    def and_it_should_classify_the_lines(self):
        assert fetched_vehicle_types(self.groups) == VehicleTypesSchema % {2: VehicleType.BUS}

    def and_it_should_hide_vehicle_counts(self):
        assert self.groups.vehicles == schema.none
