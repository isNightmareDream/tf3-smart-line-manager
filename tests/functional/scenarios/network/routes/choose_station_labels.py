import vedro
from d42 import schema

from contexts.naming import created_rail_stations
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    Stations along the route use either the town name or a name of their own.
    The player previews the line name.

    Expected result: The label uses the stop’s own name or the station’s location and type.
    """

    subject = 'choose station labels ({case})'

    @vedro.params('rail stations', 'York', 'York', 'RailStation — North MainStation')
    @vedro.params('named stop', 'York — University', 'York', 'University — North MainStation')
    def __init__(self, case, first, last, expected):
        self.case, self.first, self.last, self.expected = case, first, last, expected

    def given_created_rail_stations(self):
        self.game = created_rail_stations(self.first, self.last)

    def when_preview_name(self):
        self.name = NetworkApi(self.game).preview_name(line_id=1)

    def then_use_the_name_or_the_station_location(self):
        assert self.name == schema.str(f'York · Bus 01: {self.expected}')
