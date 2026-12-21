import vedro
from d42 import schema

from contexts.groups import collapsed_group_after_editing_line
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player has collapsed the group containing the line being edited.
    The Line Manager refreshes the list.

    Expected result: The group stays collapsed and the list does not scroll again.
    """

    subject = 'refresh list after collapsing the group of the edited line'

    def given_collapsed_group(self):
        self.game, _ = collapsed_group_after_editing_line()

    def when_redraw_list(self):
        self.response = LineManagerApi(self.game).rows()

    def then_it_should_keep_the_group_closed(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh. · Selected: 1',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]

    def and_it_should_scroll_only_once(self):
        assert self.game.ui.observed.scrolls == schema.int(1)
