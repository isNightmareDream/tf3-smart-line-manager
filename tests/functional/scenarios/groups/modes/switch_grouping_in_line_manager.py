from itertools import product

import vedro
from d42 import schema

from contexts.groups import opened_line_manager
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupRowsSchema


def all_transitions(fn):
    for initial, target in product(GroupingMode, repeat=2):
        case = f'{initial.name.lower()} to {target.name.lower()}'
        fn = vedro.params(case, initial, target)(fn)
    return fn


class Scenario(vedro.Scenario):
    """
    The Line Manager is open in the configured starting view.
    The player selects a view, which may be the current one.

    Expected result: The same window immediately shows the list in the selected view.
    """

    subject = 'switch grouping in line manager ({case})'

    @all_transitions
    def __init__(self, case, initial, target):
        self.case = case
        self.initial = initial
        self.target = target
        expected_rows = {
            GroupingMode.VEHICLE: [
                '+  Buses  (3)  ·  3  veh.',
                '+  Intercity  (1)  ·  1  veh.',
                '+  Trucks  (1)  ·  1  veh.',
                '+  Depots  (1)',
            ],
            GroupingMode.TOWN: [
                '+  Intercity  (1)  ·  1  veh.',
                '+  York  (3)  ·  3  veh.',
                '+  Zurich  (1)  ·  1  veh.',
                '+  Depots  (1)',
            ],
            GroupingMode.SERVICE: [
                '+  Freight  (1)  ·  1  veh.',
                '+  Passengers  (4)  ·  4  veh.',
                '+  Depots  (1)',
            ],
            GroupingMode.CARGO: [
                '+  Coal  (1)  ·  1  veh.',
                '+  Passengers  (4)  ·  4  veh.',
                '+  Depots  (1)',
            ],
            GroupingMode.OFF: [2, 1, 3, 4, 5, 99],
        }
        self.expected = expected_rows[target]

    def given_line_manager(self):
        self.game = opened_line_manager(mode=self.initial)
        self.starting_mode = self.game.ui.observed.mode

    def when_switch_grouping(self):
        self.response = LineManagerApi(self.game).choose_grouping(self.target)

    def then_it_should_request_a_redraw(self):
        assert self.game.rerender_requested == schema.bool(True)

    def and_it_should_start_from_the_configured_mode(self):
        assert self.starting_mode == schema.int(self.initial)

    def and_it_should_select_the_requested_grouping(self):
        assert self.game.ui.observed.mode == schema.int(self.target)

    def and_it_should_show_the_selected_view(self):
        assert self.response == GroupRowsSchema % self.expected
