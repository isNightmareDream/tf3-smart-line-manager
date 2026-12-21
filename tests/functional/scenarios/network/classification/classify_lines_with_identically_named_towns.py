import vedro

from contexts.network import created_network_with_same_named_towns
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.network import ClassifyLinesResponseSchema


class Scenario(vedro.Scenario):
    """
    One bus connects two different towns called York.
    The player groups the lines.

    Expected result: Only the line connecting those towns counts as intercity.
    """

    subject = 'classify lines with identically named towns'

    def given_network(self):
        self.game = created_network_with_same_named_towns()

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
