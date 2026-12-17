import vedro

from contexts.groups import created_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
        The Trucks group contains one route.
        The player expands Trucks.

        Expected result: the manager should show the line directly below the group.
    """
    subject = "expand trucks group with one line"

    def given_created_line_manager(self):
        self.manager = created_line_manager()

    def when_expand_trucks_group(self):
        self.response = self.manager.click('+  Trucks  (1)')

    def then_it_should_show_the_line_directly_below_the_group(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)',
            '+  Intercity  (1)',
            '−  Trucks  (1)',
            3,
            99,
        ]
