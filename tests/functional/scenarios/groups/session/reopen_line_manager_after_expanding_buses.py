import vedro

from contexts.groups import expanded_bus_group
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The player expanded the bus group in the previous window.
    The player reopens the Line Manager in the same session.

    Expected result: The bus group stays expanded.
    """

    subject = 'reopen line manager after expanding buses'

    def given_expanded_buses(self):
        self.game = expanded_bus_group()

    def when_reopen_line_manager(self):
        self.response = LineManagerApi(self.game).reopen()

    def then_it_should_restore_the_expanded_group(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      +  York  (2)  ·  2  veh.',
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
