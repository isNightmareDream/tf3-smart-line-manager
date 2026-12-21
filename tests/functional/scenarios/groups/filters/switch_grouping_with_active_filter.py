import vedro

from contexts.groups import filtered_line_manager
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    A filter hides the first line.
    The player changes the grouping mode.

    Expected result: Only matching entries appear in the new list.
    """

    subject = 'switch grouping with active filter ({case})'

    @vedro.params(
        'service',
        GroupingMode.SERVICE,
        [
            '−  Freight  (1)  ·  1  veh.',
            '      −  Trucks  (1)  ·  1  veh.',
            3,
            '−  Passengers  (3)  ·  3  veh.',
            '      −  Intercity  (1)  ·  1  veh.',
            4,
            '      −  Local  (2)  ·  2  veh.',
            2,
            5,
            '−  Depots  (1)',
            99,
        ],
    )
    @vedro.params('no grouping', GroupingMode.OFF, [2, 3, 4, 5, 99])
    def __init__(self, case, mode, expected):
        self.case = case
        self.mode = mode
        self.expected = expected

    def given_active_filter(self):
        self.game = filtered_line_manager()

    def when_switch_grouping(self):
        self.response = LineManagerApi(self.game).choose_grouping(self.mode)

    def then_it_should_keep_the_filter(self):
        assert self.response == GroupRowsSchema % self.expected
