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

    @vedro.params('explicit return', 'York', 'Hull', True, 'Intercity · Bus 01: York — Hull via Leeds')
    @vedro.params('implicit return', 'York', 'Hull', False, 'Intercity · Bus 01: York — Hull via Leeds')
    @vedro.params('45 characters', 'Zürich', 'Málaga', True, 'Intercity · Bus 01: Zürich — Málaga via Leeds')
    @vedro.params('46 characters', 'Zürich', 'München', True, 'Intercity · Bus 01: Zürich — München')
    @vedro.params('no via', 'Zürich', 'San Luis Obispo', True, 'Intercity · Bus 01: Zürich — San Luis Obispo')
    @vedro.params(
        'keep prefix',
        'Mönchengladbach',
        'San Luis Obispo',
        True,
        'Intercity · Bus 01: Mönchengladbach — San Luis Obispo',
    )
    @vedro.params(
        'keep long town names',
        'Saint-Rémy-de-Provence',
        'San Luis Obispo',
        True,
        'Intercity · Bus 01: Saint-Rémy-de-Provence — San Luis Obispo',
    )
    @vedro.params(
        'keep both ends',
        'Saint-Rémy-de-Provence',
        'Frankfurt (Oder)',
        True,
        'Intercity · Bus 01: Saint-Rémy-de-Provence — Frankfurt (Oder)',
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
