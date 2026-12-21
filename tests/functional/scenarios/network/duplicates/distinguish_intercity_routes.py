import vedro
from d42 import schema

from contexts.naming import created_routes_with_shared_hub
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    Two lines between York and Hull share a hub but pass through different intermediate towns.
    The player previews the line name.

    Expected result: One name shows the route via Derby and the other via Selby.
    """

    subject = 'distinguish intercity routes'

    def given_created_routes_with_shared_hub(self):
        self.game = created_routes_with_shared_hub()

    def when_preview_names(self):
        self.names = NetworkApi(self.game).preview_names([1, 2])

    def then_each_name_should_identify_its_own_branch(self):
        assert self.names == schema.list(schema.str) % [
            'Intercity · Bus 01: York — Hull via Derby',
            'Intercity · Bus 02: York — Hull via Selby',
        ]
