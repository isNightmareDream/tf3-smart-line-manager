import vedro
from d42 import schema

from contexts.freight import created_three_stop_mine_route
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    An intercity line carries coal and lists towns along its route.
    The player previews the line name.

    Expected result: The name explicitly lists coal alongside the York–Leeds route.
    """

    subject = 'show cargo when the industry is not displayed'

    def given_created_three_stop_mine_route(self):
        self.game = created_three_stop_mine_route()

    def when_preview_name(self):
        self.preview = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_cargo_should_remain_visible(self):
        assert self.preview == schema.str('Intercity · Truck 01: York — Leeds (Coal)')
