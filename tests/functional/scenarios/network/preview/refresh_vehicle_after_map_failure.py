import vedro
from d42 import schema

from contexts.preview import restored_fleet_map_after_vehicle_change
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    The vehicle overview is temporarily unavailable as a tram replaces a bus.
    The player previews the name during the outage and again once the overview and the bus are back.

    Expected result: The name reflects the current vehicle type. The log records the failure and recovery once each.
    """

    subject = 'refresh vehicle type after fleet map failure'

    def given_restored_fleet_map_after_vehicle_change(self):
        self.game, self.log, self.initial, self.name, self.fallback_reads = (
            restored_fleet_map_after_vehicle_change()
        )

    def when_preview_name(self):
        self.recovered = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_initial_name_should_show_a_bus(self):
        assert self.initial == schema.str('York · Bus 01: Center — North')

    def and_the_fallback_should_show_a_tram(self):
        assert self.name == schema.str('York · Tram 01: Center — North')

    def and_the_fallback_should_read_both_lines(self):
        assert self.fallback_reads == schema.int(2)

    def and_the_recovered_map_should_show_a_bus(self):
        assert self.recovered == schema.str('York · Bus 01: Center — North')

    def and_the_recovered_map_should_require_no_more_line_reads(self):
        assert self.game.fleetReads.lines == schema.int(2)

    def and_the_log_should_report_failure_and_recovery_once(self):
        assert list(self.log.values()) == schema.list(
            [
                schema.str.contains('warning: [SLM] Naming fleets failed:'),
                schema.str('message: [SLM] Naming fleets recovered'),
            ]
        )
