import vedro

from contexts.groups import created_line_manager
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The truck group contains one line.
    The player expands the truck group.

    Expected result: The line appears under its town of origin.
    """

    subject = 'expand trucks group with one line'

    def given_created_line_manager(self):
        self.game = created_line_manager()

    def when_expand_trucks_group(self):
        self.response = LineManagerApi(self.game).click('+  Trucks  (1)  ·  1  veh.')

    def then_it_should_show_the_origin_town(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '−  Trucks  (1)  ·  1  veh.',
            '      +  York  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
