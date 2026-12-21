import vedro

from contexts.network import created_network_with_lines
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    The player has selected a separator in the mod settings.
    The player previews the line name.

    Expected result: The selected separator appears between the two parts of the name.
    """

    subject = 'preview line name with a separator option ({separator})'

    @vedro.params('classic', 1, 'York · Bus 01: Center — North')
    @vedro.params('colon', 2, 'York : Bus 01 : Center — North')
    @vedro.params('pipe', 3, 'York | Bus 01 | Center — North')
    def __init__(self, separator, index, expected):
        self.separator = separator
        self.index = index
        self.expected = expected

    def given_network(self):
        self.game = created_network_with_lines(
            count=1,
            colors=1,
            codes=1,
            separator_index=self.index,
        )

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_use_the_chosen_separator(self):
        assert self.response == LineNameSchema % self.expected
