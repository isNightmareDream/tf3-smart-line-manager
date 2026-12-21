import vedro

from contexts.network import created_network_with_industry_stop
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.network import ClassifyLinesResponseSchema


class Scenario(vedro.Scenario):
    """
    An industry near Leeds belongs to no town.
    The player groups the lines.

    Expected result: The line is an intercity line starting in Leeds.
    """

    subject = 'classify line with an unassigned industry stop'

    def given_network(self):
        self.game = created_network_with_industry_stop()

    def when_classify_lines(self):
        self.response = NetworkApi(self.game).classify_lines()

    def then_response_should_match_schema(self):
        assert self.response == ClassifyLinesResponseSchema % [
            {
                'lineId': 1,
                'town': 10006,
                'townName': 'Leeds',
                'vehicle': VehicleType.BUS,
                'carrier': 5,
                'pax': True,
                'intercity': True,
            },
        ]
