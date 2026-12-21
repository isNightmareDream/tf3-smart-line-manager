import vedro
from d42 import schema

from contexts.groups import created_line_manager, fetched_control_tooltip
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupRowsSchema, SnapshotOptionsSchema


class Scenario(vedro.Scenario):
    """
    The network has local and intercity buses and a truck.
    The player expands all groups.

    Expected result: Each line appears once in the chosen grouping, with the depot last.
    """

    subject = 'expand all groups with grouping mode ({mode})'

    @vedro.params(
        'vehicle',
        GroupingMode.VEHICLE,
        [
            '−  Buses  (3)  ·  3  veh.',
            '      −  York  (2)  ·  2  veh.',
            1,
            2,
            '      −  Zurich  (1)  ·  1  veh.',
            5,
            '−  Intercity  (1)  ·  1  veh.',
            '      −  Buses  (1)  ·  1  veh.',
            4,
            '−  Trucks  (1)  ·  1  veh.',
            '      −  York  (1)  ·  1  veh.',
            3,
            '−  Depots  (1)',
            99,
        ],
    )
    @vedro.params(
        'town',
        GroupingMode.TOWN,
        [
            '−  Intercity  (1)  ·  1  veh.',
            '      −  Buses  (1)  ·  1  veh.',
            4,
            '−  York  (3)  ·  3  veh.',
            '      −  Buses  (2)  ·  2  veh.',
            1,
            2,
            '      −  Trucks  (1)  ·  1  veh.',
            3,
            '−  Zurich  (1)  ·  1  veh.',
            '      −  Buses  (1)  ·  1  veh.',
            5,
            '−  Depots  (1)',
            99,
        ],
    )
    @vedro.params(
        'service',
        GroupingMode.SERVICE,
        [
            '−  Freight  (1)  ·  1  veh.',
            '      −  Trucks  (1)  ·  1  veh.',
            3,
            '−  Passengers  (4)  ·  4  veh.',
            '      −  Intercity  (1)  ·  1  veh.',
            4,
            '      −  Local  (3)  ·  3  veh.',
            1,
            2,
            5,
            '−  Depots  (1)',
            99,
        ],
    )
    @vedro.params(
        'cargo',
        GroupingMode.CARGO,
        [
            '−  Coal  (1)  ·  1  veh.',
            '      −  Trucks  (1)  ·  1  veh.',
            3,
            '−  Passengers  (4)  ·  4  veh.',
            '      −  Buses  (4)  ·  4  veh.',
            1,
            2,
            4,
            5,
            '−  Depots  (1)',
            99,
        ],
    )
    def __init__(self, mode, index, expected):
        self.mode = mode
        self.index = index
        self.expected = expected

    def given_line_manager(self):
        self.game = created_line_manager(mode=self.index)

    def when_expand_all_groups(self):
        self.response = LineManagerApi(self.game).press('toggle-all')

    def then_it_should_group_the_lines(self):
        assert self.response == GroupRowsSchema % self.expected

    def and_it_should_request_a_redraw(self):
        assert self.game.rerender_requested == schema.bool(True)

    def and_it_should_request_only_the_required_line_data(self):
        assert dict(self.game.ui.observed) == SnapshotOptionsSchema % {
            'withNames': False,
            'withCargo': self.index == GroupingMode.CARGO,
        }

    def and_it_should_sort_by_the_first_column(self):
        assert list(self.game.ui.observed.sort.values()) == schema.list([schema.int(1), schema.bool(True)])

    def and_it_should_offer_to_collapse_all(self):
        assert fetched_control_tooltip(self.game, 'toggle-all') == schema.str('Collapse all')
