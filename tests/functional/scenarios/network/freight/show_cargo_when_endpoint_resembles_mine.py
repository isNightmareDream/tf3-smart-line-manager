import vedro
from d42 import schema

from contexts.freight import created_local_route_with_intermediate_mine
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    A local truck line loads coal at an intermediate mine called Forest.
    The player previews the line name. Another stop shares part or all of the mine's name.

    Expected result: The name includes the cargo because neither endpoint is the mine.
    """

    subject = 'show cargo when endpoint resembles mine ({endpoint})'

    @vedro.params('Forest Hills')
    @vedro.params('Forest')
    def __init__(self, endpoint):
        self.endpoint = endpoint

    def given_local_route_with_intermediate_mine(self):
        self.game = created_local_route_with_intermediate_mine(self.endpoint)

    def when_preview_name(self):
        self.preview = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_name_should_include_coal(self):
        assert self.preview == schema.str(f'Leeds · Truck 01: {self.endpoint} — Depot (Coal)')
