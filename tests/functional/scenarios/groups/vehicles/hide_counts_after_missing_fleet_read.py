import vedro
from d42 import schema

from contexts.groups import failed_missing_fleet_read, fetched_log_messages, fetched_vehicle_types
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.groups import VehicleTypesSchema


class Scenario(vedro.Scenario):
    """
    Vehicle data for one line is unavailable both in the full list and through a separate lookup.
    The Line Manager regroups the lines.

    Expected result: The first line keeps its type. Counts are hidden and the log reports the failure.
    """

    subject = 'hide counts after a missing fleet read ({mode})'

    @vedro.params('vehicle')
    @vedro.params('cargo')
    def __init__(self, mode):
        self.mode = mode.upper()

    def given_unavailable_fleet_data(self):
        self.game, self.log = failed_missing_fleet_read(self.mode)

    def when_rebuilding_groups(self):
        self.groups = NetworkApi(self.game).build_groups(self.mode)

    def then_it_should_read_only_the_required_fleets(self):
        assert self.game.fleetReads.lines == schema.int(2)

    def and_it_should_classify_the_lines(self):
        assert fetched_vehicle_types(self.groups) == VehicleTypesSchema % {1: VehicleType.BUS}

    def and_it_should_hide_vehicle_counts(self):
        assert self.groups.vehicles == schema.none

    def and_it_should_report_the_line_fleet_failure(self):
        assert fetched_log_messages(self.log) == schema.list(
            [schema.str.contains('line fleet unavailable'), ...]
        )
