import vedro

from contexts.groups import created_line_manager, fetched_grouping_options
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupingOptionsSchema


class Scenario(vedro.Scenario):
    """
    Five line views are available.
    The player opens the Line Manager.

    Expected result: The view selector lists all five options in the order shown in the settings.
    """

    subject = 'open line manager with grouping options'

    def given_line_manager(self):
        self.game = created_line_manager()

    def when_open_line_manager(self):
        LineManagerApi(self.game).rows()

    def then_it_should_offer_the_grouping_modes(self):
        assert fetched_grouping_options(self.game) == GroupingOptionsSchema % [
            {'value': GroupingMode.VEHICLE, 'label': 'By vehicle'},
            {'value': GroupingMode.TOWN, 'label': 'By town'},
            {'value': GroupingMode.SERVICE, 'label': 'By service'},
            {'value': GroupingMode.CARGO, 'label': 'By cargo'},
            {'value': GroupingMode.OFF, 'label': 'No grouping'},
        ]
