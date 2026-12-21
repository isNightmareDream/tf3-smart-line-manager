import vedro
from d42 import schema

from contexts.freight import previewed_industry_line
from interfaces.network import NetworkApi
from schemas.network import ClassifyLinesResponseSchema


class Scenario(vedro.Scenario):
    """
    The mine’s production rules are unavailable. The line allows coal loading.
    The player groups the lines by cargo.

    Expected result: Both the name and the group indicate coal. The log warns that the rules are unavailable.
    """

    subject = 'identify cargo when industry rules are unavailable'

    def given_a_mine_without_production_rules(self):
        self.game, self.preview, self.warnings = previewed_industry_line(outputs=None, custom=False)

    def when_classify_lines(self):
        self.lines = NetworkApi(self.game).classify_lines(with_cargo=True)

    def then_the_preview_should_show_coal(self):
        assert self.preview == schema.str('Intercity · Truck 01: Coal Mine → York (Coal)')

    def and_the_warning_should_identify_the_missing_rules(self):
        assert self.warnings == schema.list(
            [schema.str.contains('warning: [SLM] Line naming / Industry outputs failed:'), ...]
        )

    def and_the_line_should_be_grouped_under_coal(self):
        assert self.lines == ClassifyLinesResponseSchema % [{'cargo': 'Coal'}]
