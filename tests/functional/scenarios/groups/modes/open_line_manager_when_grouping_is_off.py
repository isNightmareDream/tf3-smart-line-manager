import vedro
from d42 import schema

from contexts.groups import created_line_manager, fetched_control_labels
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupRowsSchema, NativeListSchema


class Scenario(vedro.Scenario):
    """
    Grouping is off.
    The player opens the Line Manager.

    Expected result: The default table and filter remain in place. Only the section buttons are available.
    """

    subject = 'open line manager when grouping is off'

    def given_disabled_grouping(self):
        self.game = created_line_manager(mode=GroupingMode.OFF)

    def when_open_line_manager(self):
        self.response = LineManagerApi(self.game).rows()

    def then_it_should_keep_the_native_list(self):
        assert dict(self.game.ui.observed) == NativeListSchema % {
            'originalRenderer': True,
            'originalFilter': True,
            'groupingEnabled': False,
        }

    def and_it_should_preserve_the_original_keys(self):
        assert list(self.game.ui.observed.rowKeys.values()) == GroupRowsSchema % [2, 1, 3, 4, 5, 99, 100]

    def and_it_should_show_the_visible_rows_in_order(self):
        assert self.response == GroupRowsSchema % [2, 1, 3, 4, 5, 99]

    def and_it_should_show_only_the_section_toggles(self):
        assert fetched_control_labels(self.game) == schema.list(schema.str) % [
            'toggle-vehicles',
            'toggle-stops',
        ]

    def and_it_should_skip_network_analysis(self):
        assert self.game.ui.observed.builds == schema.int(0)
