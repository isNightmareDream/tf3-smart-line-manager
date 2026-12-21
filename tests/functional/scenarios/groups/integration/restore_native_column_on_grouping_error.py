import vedro
from d42 import schema

from contexts.groups import failed_classification
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema, NativeListSchema


class Scenario(vedro.Scenario):
    """
    Line types cannot be identified.
    The player opens the filtered list.

    Expected result: The default list works with the filter applied and the log shows a warning about the error.
    """

    subject = 'restore native column on grouping error'

    def given_unavailable_classification(self):
        self.game = failed_classification()

    def when_opening_the_filtered_list(self):
        self.rows = LineManagerApi(self.game).rows(hidden=1)

    def then_it_should_keep_the_native_list(self):
        assert dict(self.game.ui.observed) == NativeListSchema % {
            'originalRenderer': True,
            'originalFilter': True,
            'groupingEnabled': False,
        }

    def and_it_should_filter_the_rows(self):
        assert self.rows == GroupRowsSchema % [2, 3, 4, 5, 99]

    def and_it_should_report_the_failure(self):
        assert self.game.ui.observed.warning == schema.str.contains('classification unavailable')
