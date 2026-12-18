import vedro

from contexts.groups import created_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
        The Intercity group contains one route.
        The player expands Intercity.

        Expected result: the manager should show the line directly below the group.
    """
    subject = "expand intercity group with one line"

    def given_created_line_manager(self):
        self.manager = created_line_manager()

    def when_expand_intercity_group(self):
        self.response = self.manager.click('+  Intercity  (1)')

    def then_it_should_show_the_line_directly_below_the_group(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)',
            '−  Intercity  (1)',
            4,
            '+  Trucks  (1)',
            '+  Depots  (1)',
        ]
