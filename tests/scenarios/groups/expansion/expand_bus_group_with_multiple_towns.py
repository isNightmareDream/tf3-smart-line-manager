import vedro

from contexts.groups import created_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
        Local buses serve two towns.
        The player expands buses.

        Expected result: both towns appear with collapsed lists of lines.
    """
    subject = "expand bus group with multiple towns"

    def given_line_manager(self):
        self.manager = created_line_manager()

    def when_expand_buses(self):
        self.response = self.manager.click('+  Buses  (3)')

    def then_it_should_show_collapsed_towns(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)',
            '      +  York  (2)',
            '      +  Zurich  (1)',
            '+  Intercity  (1)',
            '+  Trucks  (1)',
            '+  Depots  (1)',
        ]
