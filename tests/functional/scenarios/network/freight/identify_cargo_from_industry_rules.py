import vedro
from d42 import schema

from contexts.freight import previewed_industry_line
from interfaces.network import NetworkApi
from schemas.network import ClassifyLinesResponseSchema


class Scenario(vedro.Scenario):
    """
    The line allows coal loading, but the origin’s name alone does not identify the cargo.
    The player groups the lines by cargo.

    Expected result: Both the name and the group indicate coal. The game logs no warnings.
    """

    subject = 'identify cargo from industry rules ({case})'

    @vedro.params('different product', [2], False, 'Coal Mine')
    @vedro.params('multiple products', [1, 2], False, 'Coal Mine')
    @vedro.params('no products', [], False, 'Coal Mine')
    @vedro.params('custom coal producer', [1], True, 'North Terminal')
    @vedro.params('custom mixed producer', [1, 2], True, 'North Terminal')
    def __init__(self, case, outputs, custom, origin):
        self.case, self.outputs, self.custom, self.origin = case, outputs, custom, origin

    def given_previewed_industry_line(self):
        self.game, self.preview, self.warnings = previewed_industry_line(self.outputs, self.custom)

    def when_classify_lines(self):
        self.lines = NetworkApi(self.game).classify_lines(with_cargo=True)

    def then_the_preview_should_show_coal(self):
        assert self.preview == schema.str(f'Intercity · Truck 01: {self.origin} → York (Coal)')

    def and_the_preview_should_issue_no_warnings(self):
        assert self.warnings == schema.list.len(0)

    def and_the_line_should_be_grouped_under_coal(self):
        assert self.lines == ClassifyLinesResponseSchema % [{'cargo': 'Coal'}]
