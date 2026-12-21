import vedro

from contexts.naming import created_line_between_same_named_stations
from contexts.network import (
    created_line_with_deleted_town,
    created_network_with_industry_stop,
    created_network_with_nearby_town,
    created_network_with_numbered_places,
    created_network_with_shared_station,
)
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    Station data along the route affects the choice of town and stop labels.
    The player previews the line name.

    Expected result: The name reflects the towns served and distinguishes stops with identical names.
    """

    subject = 'preview line name with station data ({case})'

    @vedro.params('a shared station', created_network_with_shared_station, 'York · Bus 01: Center — North')
    @vedro.params(
        'two stations named Market', created_line_between_same_named_stations, 'York · Bus 01: Center — East'
    )
    @vedro.params('a nearby town', created_network_with_nearby_town, 'Intercity · Bus 01: Leeds — York')
    @vedro.params('a deleted town', created_line_with_deleted_town, 'Intercity · Bus 01: Leeds — York')
    @vedro.params(
        'an unindexed industry', created_network_with_industry_stop, 'Intercity · Bus 01: Leeds — York'
    )
    @vedro.params('a reserved place', created_network_with_numbered_places, 'Leeds · Bus 01: North — North 3')
    def __init__(self, case, create_network, expected):
        self.case = case
        self.create_network = create_network
        self.expected = expected

    def given_network(self):
        self.game = self.create_network()

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_show_the_route(self):
        assert self.response == LineNameSchema % self.expected
