import vedro
from d42 import schema

from contexts.groups import fetched_log_messages, restored_fleet_counts
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    Grouping works again and vehicle data is available again.
    The Line Manager refreshes the list.

    Expected result: The header shows the vehicle count again and the log records the recovery.
    """

    subject = 'recover fleet counts after grouping'

    def given_fleet_counts_available_again(self):
        self.game, self.log = restored_fleet_counts()

    def when_refreshing_again(self):
        self.rows = LineManagerApi(self.game).refresh()

    def then_the_header_should_show_vehicle_counts(self):
        assert self.rows == schema.list([schema.str('+  Buses  (3)  ·  3  veh.'), ...])

    def and_it_should_report_fleet_recovery_last(self):
        assert fetched_log_messages(self.log) == schema.list(
            [
                schema.str,
                schema.str,
                schema.str,
                schema.str('message: [SLM] Fleet counts recovered'),
            ]
        )
