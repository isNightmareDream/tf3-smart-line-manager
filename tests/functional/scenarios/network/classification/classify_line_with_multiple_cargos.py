import vedro

from contexts.network import created_freight_line_with_two_cargos
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.network import ClassifyLinesResponseSchema


class Scenario(vedro.Scenario):
    """
    A truck can load grain at two stops and coal at one.
    The player groups the lines by cargo.

    Expected result: The line appears once in the grain group.
    """

    subject = 'classify line with multiple cargos'

    def given_freight_line(self):
        self.game = created_freight_line_with_two_cargos()

    def when_classify_lines(self):
        self.response = NetworkApi(self.game).classify_lines(with_cargo=True)

    def then_it_should_identify_the_primary_cargo(self):
        assert self.response == ClassifyLinesResponseSchema % [
            {
                'lineId': 1,
                'pax': False,
                'intercity': False,
                'carrier': 5,
                'vehicle': VehicleType.TRUCK,
                'town': 10001,
                'townName': 'York',
                'cargo': 'Grain',
            },
        ]
