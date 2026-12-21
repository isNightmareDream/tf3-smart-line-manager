import vedro
from d42 import schema

from contexts.groups import collapsed_group_after_editing_line
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player has collapsed the group containing the line being edited.
    The player opens the same line for editing again.

    Expected result: The group expands and the list scrolls to the line.
    """

    subject = 'edit same line after collapsing its group'

    def given_collapsed_group(self):
        self.game, self.line_id = collapsed_group_after_editing_line()

    def when_edit_same_line(self):
        self.response = LineManagerApi(self.game).edit_line(self.line_id)

    def then_it_should_reopen_the_group(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      −  York  (2)  ·  2  veh.',
            self.line_id,
            2,
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]

    def and_it_should_scroll_to_the_line(self):
        assert self.game.ui.observed.scrolledTo == schema.int(self.line_id)

    def and_it_should_schedule_a_redraw(self):
        assert self.game.rerender_requested == schema.bool(True)
