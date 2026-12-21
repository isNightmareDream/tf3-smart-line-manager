import vedro
from d42 import schema

from contexts.groups import (
    expanded_bus_group,
    fetched_control_tooltip,
    fetched_section_classes,
    hidden_sections,
)
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The bus group is expanded and both lower sections are hidden.
    The player reopens the Line Manager.

    Expected result: Both sections are visible and the bus group stays expanded.
    """

    subject = 'reopen manager after hiding sections'

    def given_hidden_sections(self):
        self.game = hidden_sections(expanded_bus_group())

    def when_reopening(self):
        self.rows = LineManagerApi(self.game).reopen()

    def then_the_new_window_should_show_both_sections(self):
        assert fetched_section_classes(self.game) == schema.list.len(0)

    def and_it_should_offer_to_hide_vehicles(self):
        assert fetched_control_tooltip(self.game, 'toggle-vehicles') == schema.str('Hide vehicles')

    def and_it_should_offer_to_hide_stops(self):
        assert fetched_control_tooltip(self.game, 'toggle-stops') == schema.str('Hide stops')

    def and_the_bus_group_should_stay_open(self):
        assert self.rows == schema.list([schema.str.regex(r'\A−  Buses'), ...])
