import vedro

from contexts.network import created_network_with_lines
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.network import ClassifyLinesResponseSchema


class Scenario(vedro.Scenario):
    """
        Three lines have stops and the fourth has none.
        The player groups the lines.

        Expected result: only the three routes with stops are classified.
    """
    subject = "classify lines when a route has no stops"

    def given_network(self):
        self.game = created_network_with_lines()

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
                'intercity': False,
            },
            {
                'lineId': 2,
                'town': 10001,
                'townName': 'York',
                'vehicle': VehicleType.BUS,
                'carrier': 5,
                'pax': True,
                'intercity': False,
            },
            {
                'lineId': 3,
                'town': 10001,
                'townName': 'York',
                'vehicle': VehicleType.BUS,
                'carrier': 5,
                'pax': True,
                'intercity': False,
            },
        ]
