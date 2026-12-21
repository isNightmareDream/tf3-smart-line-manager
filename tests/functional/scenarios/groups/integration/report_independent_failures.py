import vedro
from d42 import schema

from contexts.groups import fetched_log_messages, restored_grouping_without_counts
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    Grouping has recovered, but vehicle counts are still unavailable.
    The Line Manager refreshes the list.

    Expected result: Groups appear without vehicle counts. The log reports only the recovery of grouping.
    """

    subject = 'report independent failures'

    def given_grouping_available_again_without_counts(self):
        self.game, self.log = restored_grouping_without_counts()

    def when_redrawing_the_list(self):
        self.rows = LineManagerApi(self.game).rows()

    def then_the_bus_group_should_have_no_vehicle_count(self):
        assert self.rows == schema.list([schema.str('+  Buses  (3)'), ...])

    def and_only_grouping_should_report_recovery(self):
        assert fetched_log_messages(self.log) == schema.list(
            [
                schema.str.contains('warning: [SLM] Fleet counts failed:'),
                schema.str.contains('warning: [SLM] Line grouping failed:'),
                schema.str('message: [SLM] Line grouping recovered'),
            ]
        )
