import vedro

from contexts.network import (
    created_network_with_industry_stop,
    created_network_with_nearby_town,
    created_network_with_numbered_places,
    created_network_with_shared_station,
)
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    The route has station data that affects its town or stop labels.
    The player previews the generated name.

    Expected result: the name uses the correct towns and unique stop labels.
    """

    subject = 'preview line name with station data ({case})'

    @vedro.params('a shared station', created_network_with_shared_station, 'York · Bus 01: Center — North')
    @vedro.params('a nearby town', created_network_with_nearby_town, 'Intercity · Bus 01: Leeds — York')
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
