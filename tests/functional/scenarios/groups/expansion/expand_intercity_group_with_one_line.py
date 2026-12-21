import vedro

from contexts.groups import created_line_manager
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The network has one intercity line.
    The player expands the intercity group.

    Expected result: The subgroup for the line’s vehicle type appears.
    """

    subject = 'expand intercity group with one line'

    def given_created_line_manager(self):
        self.game = created_line_manager()

    def when_expand_intercity_group(self):
        self.response = LineManagerApi(self.game).click('+  Intercity  (1)  ·  1  veh.')

    def then_it_should_show_the_vehicle_subgroup(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '−  Intercity  (1)  ·  1  veh.',
            '      +  Buses  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
