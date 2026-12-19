import vedro

from contexts.groups import created_line_manager
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The network has local buses, an intercity bus and a freight truck.
    The player expands all groups.

    Expected result: the selected grouping mode lists each line once and keeps the depot last.
    """

    subject = 'expand all groups with grouping mode {mode}'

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
        self.manager = created_line_manager(mode=self.index)

    def when_expand_all_groups(self):
        self.response = self.manager.press('toggle-all')

    def then_it_should_group_the_lines(self):
        assert self.response == GroupRowsSchema % self.expected

    def and_it_should_request_a_redraw(self):
        assert self.manager.rerender_requested is True

    def and_it_should_skip_name_generation(self):
        assert self.manager.ui.observed.withNames is False

    def and_it_should_only_request_cargo_in_cargo_mode(self):
        assert self.manager.ui.observed.withCargo == (self.index == GroupingMode.CARGO)

    def and_it_should_sort_by_the_first_column(self):
        assert list(self.manager.ui.observed.sort.values()) == [1, True]

    def and_it_should_offer_to_collapse_all(self):
        assert self.manager.control_tooltip('toggle-all') == 'Collapse all'
