import vedro

from contexts.network import (
    created_network_with_unassigned_start,
    fetched_network_stats,
)
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.network import ClassifyLinesResponseSchema, NetworkStatsSchema


class Scenario(vedro.Scenario):
    """
    The first stop belongs to no town. The next two are in York and Leeds.
    The player groups the lines.

    Expected result: The line is an intercity line starting in York.
    """

    subject = 'classify line with an unassigned first stop ({route})'

    @vedro.params('one way', False)
    @vedro.params('loop', True)
    def __init__(self, route, loop):
        self.route = route
        self.loop = loop

    def given_network(self):
        self.game = created_network_with_unassigned_start(loop=self.loop)

    def when_classify_lines(self):
        self.response = NetworkApi(self.game).classify_lines()

    def then_response_should_match_schema(self):
        assert self.response == ClassifyLinesResponseSchema % [
            {
                'lineId': 1,
                'town': 10001,
                'townName': 'York',
                'vehicle': VehicleType.BUS,
                'carrier': 5,
                'pax': True,
                'intercity': True,
            },
        ]

    def and_it_should_skip_station_naming(self):
        assert fetched_network_stats(self.game) == NetworkStatsSchema % {
            'reads': 1,
            'maps': 1,
            'builds': 0,
            'towns': 0,
            'commands': 0,
        }
