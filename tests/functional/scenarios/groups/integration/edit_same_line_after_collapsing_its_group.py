import vedro
from d42 import schema

from contexts.groups import collapsed_group_after_editing_line
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player collapses the group containing the line being edited and clicks Edit on the same line again.

    Expected result: the group reopens and the list scrolls to the line.
    """

    subject = 'edit same line after collapsing its group'

    def given_collapsed_group(self):
        self.manager = collapsed_group_after_editing_line()
        self.line_id = 1

    def when_edit_same_line(self):
        self.response = self.manager.edit_line(self.line_id)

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
        assert self.manager.ui.observed.scrolledTo == schema.int(self.line_id)

    def and_it_should_schedule_a_redraw(self):
        assert self.manager.rerender_requested is True
