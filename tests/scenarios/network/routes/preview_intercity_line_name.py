import vedro

from contexts.naming import created_intercity_loop
from contexts.network import (
    created_network_with_loop,
    created_network_with_same_named_towns,
    created_network_with_unassigned_start,
)
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
        A passenger line connects two towns.
        The player previews the suggested name.

        Expected result: the name shows both towns or identifies a loop and its direction when known.
    """
    subject = "preview intercity line name ({route})"

    @vedro.params('same town names', created_network_with_same_named_towns, 'York — York')
    @vedro.params('unassigned start', created_network_with_unassigned_start, 'York — Leeds')
    @vedro.params('loop', created_network_with_loop, 'York (Loop)')
    @vedro.params('clockwise loop', created_intercity_loop, 'York (Loop ↻)')
    def __init__(self, route, create_network, expected):
        self.route = route
        self.create_network = create_network
        self.expected = expected

    def given_intercity_route(self):
        self.game = self.create_network()

    def when_preview_line_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_include_the_route(self):
        assert self.response == LineNameSchema % f'Intercity · Bus: {self.expected}'
