import vedro

from contexts.naming import created_return_line
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
        A bus passes through an intermediate town and returns along the same route.
        The player previews the suggested name.

        Expected result: the name keeps both endpoint towns and drops optional details when space is limited.
    """
    subject = 'preview return line name ({case})'

    @vedro.params('explicit return', 'York', 'Hull', True, 'Intercity · Bus: York — Hull via Leeds')
    @vedro.params('implicit return', 'York', 'Hull', False, 'Intercity · Bus: York — Hull via Leeds')
    @vedro.params('45 characters', 'Москва', 'Краснодар', True, 'Intercity · Bus: Москва — Краснодар via Leeds')
    @vedro.params('46 characters', 'Москва', 'Красноярск', True, 'Intercity · Bus: Москва — Красноярск')
    @vedro.params('no via', 'Москва', 'Санкт-Петербург', True, 'Intercity · Bus: Москва — Санкт-Петербург')
    @vedro.params('no prefix', 'Нижний Новгород', 'Санкт-Петербург', True, 'Bus: Нижний Новгород — Санкт-Петербург')
    @vedro.params(
        'ends only',
        'Петропавловск-Камчатский',
        'Санкт-Петербург',
        True,
        'Петропавловск-Камчатский — Санкт-Петербург',
    )
    def __init__(self, case, origin, destination, closed, expected):
        self.case, self.origin, self.destination = case, origin, destination
        self.closed, self.expected = closed, expected

    def given_return_line(self):
        self.game = created_return_line(self.origin, self.destination, self.closed)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_preserve_both_ends(self):
        assert self.response == LineNameSchema % self.expected
