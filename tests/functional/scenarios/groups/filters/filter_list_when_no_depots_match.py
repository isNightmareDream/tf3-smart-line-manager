import vedro

from contexts.groups import created_line_manager
from interfaces.line_manager import LineManagerApi
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    The list contains several lines and one depot.
    The player applies a filter that excludes the depot.

    Expected result: The empty depot group disappears.
    """

    subject = 'filter list when no depots match'

    def given_manager(self):
        self.game = created_line_manager()

    def when_filter_list(self):
        self.response = LineManagerApi(self.game).rows(hidden=99)

    def then_it_should_show_only_line_groups(self):
        assert self.response == GroupRowsSchema % [
            '+  Buses  (3)  ·  3  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
        ]
