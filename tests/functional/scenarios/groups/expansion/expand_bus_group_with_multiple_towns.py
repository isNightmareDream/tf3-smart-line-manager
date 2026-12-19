import vedro

from contexts.groups import created_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    Local buses serve two towns.
    The player expands buses.

    Expected result: both towns appear with collapsed lists of lines.
    """

    subject = 'expand bus group with multiple towns'

    def given_line_manager(self):
        self.manager = created_line_manager()

    def when_expand_buses(self):
        self.response = self.manager.click('+  Buses  (3)  ·  3  veh.')

    def then_it_should_show_collapsed_towns(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      +  York  (2)  ·  2  veh.',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
