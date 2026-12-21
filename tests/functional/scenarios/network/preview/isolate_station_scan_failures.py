import vedro
from d42 import schema

from contexts.preview import restored_station_for_all_scans
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    Data for one station is temporarily unavailable for naming and grouping.
    Once the data is available again, the game regroups the lines and recalculates their names.

    Expected result: Each operation reports the failure and recovery separately.
    """

    subject = 'isolate station scan failures'

    def given_restored_station_for_all_scans(self):
        self.game, self.log, self.naming_count, self.warning_count = restored_station_for_all_scans()

    def when_rebuilding_names(self):
        NetworkApi(self.game).rebuild_names()

    def then_naming_should_warn_once(self):
        assert self.naming_count == schema.int(1)

    def and_each_scan_should_warn_once(self):
        assert self.warning_count == schema.int(3)

    def and_each_scan_should_report_its_own_failure_and_recovery(self):
        assert list(self.log.values()) == schema.list(
            [
                schema.str.contains('warning: [SLM] Line naming / Station component failed: 20004:'),
                schema.str.contains('warning: [SLM] Line classification / Station component failed:'),
                schema.str.contains('warning: [SLM] Cargo classification / Station component failed:'),
                schema.str('message: [SLM] Cargo classification / Station component recovered'),
                schema.str('message: [SLM] Line classification / Station component recovered'),
                schema.str('message: [SLM] Line naming / Station component recovered'),
            ]
        )
