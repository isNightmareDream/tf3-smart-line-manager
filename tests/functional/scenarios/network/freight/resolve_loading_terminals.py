import vedro
from d42 import schema

from contexts.freight import created_shared_loading_group
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    Coal can be loaded at different stations and terminals.
    The player previews the line name.

    Expected result: The name omits coal only if all possible sources confirm it as the cargo.
    """

    subject = 'resolve loading terminals ({case})'

    @vedro.params('primary mine', 0, None, [], '')
    @vedro.params('primary freight terminal', 1, None, [], ' (Coal)')
    @vedro.params('second mine', 1, 1, [], '')
    @vedro.params('second producer makes grain', 1, 2, [], ' (Coal)')
    @vedro.params('alternative at the same mine', 0, None, [(0, 1)], '')
    @vedro.params('alternative freight terminal', 0, None, [(1, 0)], ' (Coal)')
    @vedro.params('alternative coal mine', 0, 1, [(1, 0)], '')
    @vedro.params('last alternative makes grain', 0, 2, [(0, 1), (1, 0)], ' (Coal)')
    @vedro.params('unknown station', 2, 1, [], ' (Coal)')
    @vedro.params('unknown alternative station', 0, 1, [(2, 0)], ' (Coal)')
    @vedro.params('unknown alternative terminal', 0, 1, [(1, 2)], ' (Coal)')
    @vedro.params('automatic mixed group', -1, None, [], ' (Coal)')
    @vedro.params('automatic coal group', -1, 1, [], '')
    def __init__(self, case, station, product, alternatives, suffix):
        self.case, self.station, self.product = case, station, product
        self.alternatives, self.suffix = alternatives, suffix

    def given_created_shared_loading_group(self):
        self.game = created_shared_loading_group(self.station, self.product, self.alternatives)

    def when_preview_name(self):
        self.preview = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_label_should_depend_on_the_possible_sources(self):
        assert self.preview == schema.str(f'Intercity · Truck 01: Coal Mine → York{self.suffix}')
