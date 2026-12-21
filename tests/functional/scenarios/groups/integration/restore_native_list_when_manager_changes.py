import vedro
from d42 import schema

from contexts.groups import fetched_log_messages, omitted_manager_field
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Required data was missing for several list refreshes.
    The Line Manager refreshes the list once the data returns.

    Expected result: Groups reappear. The log shows one warning about the failure and a recovery message.
    """

    subject = 'restore native list when manager changes ({case})'

    @vedro.params('common params', 'commonParams')
    @vedro.params('line and depot list api', 'lineAndDepotListApi')
    @vedro.params('line manager state ref', 'lineManagerStateRef')
    @vedro.params('line list entities selected', 'lineListEntitiesSelected')
    @vedro.params('switch mode', 'switchMode')
    @vedro.params('scroll to row', 'scrollToRow')
    @vedro.params('row keys', 'rowKeys')
    @vedro.params('fn user filter', 'fnUserFilter')
    def __init__(self, case, field):
        self.field = field
        self.case = case

    def given_repeated_renders_without_a_required_field(self):
        self.game, self.initial, self.log, self.warning_count = omitted_manager_field(self.field)

    def when_the_required_field_returns(self):
        self.rows = LineManagerApi(self.game).rows()

    def then_repeated_failures_should_produce_one_warning(self):
        assert self.warning_count == schema.int(1)

    def and_it_should_report_the_missing_field_and_recovery(self):
        assert fetched_log_messages(self.log) == schema.list(
            [
                schema.str.regex(
                    rf'\A(?=[\s\S]*warning: \[SLM\] Manager list failed:)(?=[\s\S]*{self.field})'
                ),
                schema.str('message: [SLM] Manager list recovered'),
                ...,
            ]
        )

    def and_grouping_should_resume_when_the_field_returns(self):
        assert self.rows == GroupRowsSchema % self.initial
