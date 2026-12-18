import vedro

from contexts.groups import created_line_manager, fetched_grouping_options
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupingOptionsSchema


class Scenario(vedro.Scenario):
    """
        The player opens the manager.

        Expected result: the selector offers all five modes in settings order.
    """
    subject = "open line manager with grouping options"

    def given_line_manager(self):
        self.manager = created_line_manager()

    def when_open_line_manager(self):
        self.manager.rows()

    def then_it_should_offer_the_grouping_modes(self):
        assert fetched_grouping_options(self.manager) == GroupingOptionsSchema % [
            {'value': GroupingMode.VEHICLE, 'label': 'By vehicle'},
            {'value': GroupingMode.TOWN, 'label': 'By town'},
            {'value': GroupingMode.SERVICE, 'label': 'By service'},
            {'value': GroupingMode.CARGO, 'label': 'By cargo'},
            {'value': GroupingMode.OFF, 'label': 'No grouping'},
        ]
