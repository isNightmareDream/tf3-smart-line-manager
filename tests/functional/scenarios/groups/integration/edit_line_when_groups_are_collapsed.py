import vedro
from d42 import schema

from contexts.groups import created_line_manager
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    All groups are collapsed.
    The player clicks the edit button on a line’s info panel.

    Expected result: Only groups containing that line expand. The list scrolls to the line.
    """

    subject = 'edit line when groups are collapsed ({case})'

    @vedro.params(
        'vehicle',
        GroupingMode.VEHICLE,
        1,
        [
            '−  Buses  (3)  ·  3  veh.',
            '      −  York  (2)  ·  2  veh.',
            1,
            2,
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ],
    )
    @vedro.params(
        'intercity',
        GroupingMode.VEHICLE,
        4,
        [
            '+  Buses  (3)  ·  3  veh.',
            '−  Intercity  (1)  ·  1  veh.',
            '      −  Buses  (1)  ·  1  veh.',
            4,
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ],
    )
    @vedro.params(
        'town',
        GroupingMode.TOWN,
        3,
        [
            '+  Intercity  (1)  ·  1  veh.',
            '−  York  (3)  ·  3  veh.',
            '      +  Buses  (2)  ·  2  veh.',
            '      −  Trucks  (1)  ·  1  veh.',
            3,
            '+  Zurich  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ],
    )
    @vedro.params(
        'service',
        GroupingMode.SERVICE,
        4,
        [
            '+  Freight  (1)  ·  1  veh.',
            '−  Passengers  (4)  ·  4  veh.',
            '      −  Intercity  (1)  ·  1  veh.',
            4,
            '      +  Local  (3)  ·  3  veh.',
            '+  Depots  (1)',
        ],
    )
    @vedro.params(
        'cargo',
        GroupingMode.CARGO,
        3,
        [
            '−  Coal  (1)  ·  1  veh.',
            '      −  Trucks  (1)  ·  1  veh.',
            3,
            '+  Passengers  (4)  ·  4  veh.',
            '+  Depots  (1)',
        ],
    )
    def __init__(self, case, mode, line_id, expected):
        self.case, self.mode, self.line_id, self.expected = case, mode, line_id, expected

    def given_manager(self):
        self.game = created_line_manager(mode=self.mode)

    def when_edit_line(self):
        self.response = LineManagerApi(self.game).edit_line(self.line_id)

    def then_it_should_request_a_redraw(self):
        assert self.game.rerender_requested == schema.bool(True)

    def and_it_should_reveal_only_the_target_branch(self):
        assert self.response == GroupRowsSchema % self.expected

    def and_it_should_scroll_to_the_line(self):
        assert self.game.ui.observed.scrolledTo == schema.int(self.line_id)
