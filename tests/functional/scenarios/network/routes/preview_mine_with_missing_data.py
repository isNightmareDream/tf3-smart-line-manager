import vedro
from d42 import schema

from contexts.naming import created_mine_with_missing_data
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    Some production or loading data is unavailable at a coal mine.
    The player previews the line name.

    Expected result: The name still mentions coal. The game logs no warnings.
    """

    subject = 'preview mine with missing data ({missing})'

    @vedro.params('industry')
    @vedro.params('stock')
    @vedro.params('station')
    @vedro.params('terminals')
    def __init__(self, missing):
        self.missing = missing

    def given_mine(self):
        self.game, self.log = created_mine_with_missing_data(self.missing)

    def when_preview_name(self):
        self.preview = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_preview_should_show_coal(self):
        assert self.preview == LineNameSchema % 'Intercity · Truck 01: Coal Mine → York (Coal)'

    def and_the_log_should_remain_empty(self):
        assert list(self.log.values()) == schema.list.len(0)
