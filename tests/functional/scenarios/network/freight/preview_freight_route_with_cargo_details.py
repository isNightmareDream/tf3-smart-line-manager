import vedro

from contexts.naming import (
    created_freight_line_from_mine,
    created_freight_line_with_intermediate_stop,
    created_freight_line_with_tied_cargos,
    created_intercity_coal_line,
)
from contexts.network import created_freight_line_with_two_cargos
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    The freight line has rules for which cargo types can be loaded at each stop.
    The player previews the suggested name.

    Expected result: the name shows the main cargo unless the source makes it obvious, and direction when known.
    """

    subject = 'preview freight route with cargo details ({case})'

    @vedro.params('single product', created_freight_line_from_mine, 'Intercity · Truck 01: Mine → York')
    @vedro.params('intercity', created_intercity_coal_line, 'Intercity · Truck 01: Leeds → York (Coal)')
    @vedro.params(
        'three stops', created_freight_line_with_intermediate_stop, 'York · Truck 01: Depot — Port (Coal)'
    )
    @vedro.params(
        'tied cargo', created_freight_line_with_tied_cargos, 'York · Truck 01: Port → Depot (Coal, +1)'
    )
    @vedro.params(
        'most stops', created_freight_line_with_two_cargos, 'York · Truck 01: Center — North (Grain, +1)'
    )
    def __init__(self, case, create_line, expected):
        self.case, self.create_line, self.expected = case, create_line, expected

    def given_freight_line(self):
        self.game = self.create_line()

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_show_the_freight_route(self):
        assert self.response == LineNameSchema % self.expected
