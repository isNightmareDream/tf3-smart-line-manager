import vedro

from contexts.network import created_line_with_transport
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    The player has enabled short vehicle codes in the mod settings.
    The line's fleet uses a distinct vehicle type.

    Expected result: the name uses the short code of the vehicle type.
    """

    subject = 'preview line name with short vehicle codes ({case})'

    @vedro.params('bus', VehicleType.BUS, 'York · BU01: Center — North')
    @vedro.params('electric bus', VehicleType.ELECTRIC_BUS, 'York · EB01: Center — North')
    @vedro.params('helicopter', VehicleType.HELICOPTER, 'York · HE01: Center — North')
    def __init__(self, case, fleet, expected):
        self.case = case
        self.fleet = fleet
        self.expected = expected

    def given_line(self):
        self.game = created_line_with_transport('shared', 'shared', (self.fleet,), codes=2)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_use_the_short_code(self):
        assert self.response == LineNameSchema % self.expected
