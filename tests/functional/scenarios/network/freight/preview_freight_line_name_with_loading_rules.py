import vedro

from contexts.naming import created_coal_line
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    Coal loading restrictions apply on the line between the depot and the port.
    The player previews the line name.

    Expected result: A direction arrow appears only if coal can be loaded at exactly one end of the route.
    """

    subject = 'preview freight line name with loading rules ({case})'

    @vedro.params('outbound', True, False, 'Depot → Port')
    @vedro.params('inbound', False, True, 'Port → Depot')
    @vedro.params('both ways', True, True, 'Depot — Port')
    @vedro.params('zero capacity', True, True, 'Depot → Port', True)
    def __init__(self, case, start, end, route, limited=False):
        self.case, self.start, self.end, self.route = case, start, end, route
        self.limited = limited

    def given_freight_line(self):
        self.game = created_coal_line(self.start, self.end, limited=self.limited)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_show_the_cargo_route(self):
        assert self.response == LineNameSchema % f'York · Truck 01: {self.route} (Coal)'
