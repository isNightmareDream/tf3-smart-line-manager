import vedro
from d42 import schema

from contexts.groups import fetched_selection, filtered_line_manager


class Scenario(vedro.Scenario):
    """
    A filter hides the first line of the York subgroup.
    The player uses the select control of the visible subgroup.

    Expected result: only the lines matching the filter become selected.
    """

    subject = 'select only matching lines when a filter is active'

    def given_filtered_manager(self):
        self.manager = filtered_line_manager()

    def when_select_york(self):
        self.manager.select_group('      −  York  (1)', parent='−  Buses  (2)')

    def then_it_should_select_only_visible_lines(self):
        assert fetched_selection(self.manager) == schema.list(
            [
                schema.int(2),
            ]
        )
