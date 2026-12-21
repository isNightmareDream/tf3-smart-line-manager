import vedro

from contexts.network import created_line_with_transport
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    The line has stops and may or may not have vehicles assigned.
    The player previews the line name.

    Expected result: The assigned vehicles determine the mode of transport. Without vehicles, the game checks which
    mode all stops support.
    """

    subject = 'preview line name with vehicle and stop types ({case})'

    @vedro.params('electric bus', 'shared', 'shared', [VehicleType.ELECTRIC_BUS], VehicleType.ELECTRIC_BUS)
    @vedro.params('tram', 'shared', 'shared', [VehicleType.TRAM], VehicleType.TRAM)
    @vedro.params(
        'mixed buses', 'shared', 'road', [VehicleType.ELECTRIC_BUS, VehicleType.BUS], VehicleType.BUS
    )
    @vedro.params('helicopter', 'airport', 'airport', [VehicleType.HELICOPTER], VehicleType.HELICOPTER)
    @vedro.params('plane', 'airport', 'airport', [VehicleType.PLANE], VehicleType.PLANE)
    @vedro.params(
        'mixed air', 'airport', 'airport', [VehicleType.PLANE, VehicleType.HELICOPTER], VehicleType.AIR
    )
    @vedro.params('road only', 'shared', 'road', [], VehicleType.BUS)
    @vedro.params('tram only', 'tram', 'shared', [], VehicleType.TRAM)
    @vedro.params('shared stops', 'shared', 'shared', [], VehicleType.LINE)
    @vedro.params('helipad', 'airport', 'helipad', [], VehicleType.HELICOPTER)
    @vedro.params('runway', 'runway', 'airport', [], VehicleType.PLANE)
    @vedro.params('shared airports', 'airport', 'airport', [], VehicleType.AIR)
    def __init__(self, case, first, last, fleet, expected):
        self.case = case
        self.first, self.last = first, last
        self.fleet, self.expected = fleet, expected

    def given_line(self):
        self.game = created_line_with_transport(self.first, self.last, self.fleet)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_name_the_transport(self):
        assert self.response == LineNameSchema % f'York · {self.expected} 01: Center — North'
