import vedro

from contexts.groups import filtered_line_manager
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
        The player expanded buses and applied a filter.
        The player clears the filter.

        Expected result: only the previously expanded group stays open.
    """
    subject = "clear filter after expanding buses"

    def given_filtered_lines(self):
        self.manager = filtered_line_manager()

    def when_clear_filter(self):
        self.response = self.manager.rows()

    def then_it_should_restore_the_previous_view(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)', '      +  York  (2)', '      +  Zurich  (1)',
            '+  Intercity  (1)', '+  Trucks  (1)', '+  Depots  (1)',
        ]
