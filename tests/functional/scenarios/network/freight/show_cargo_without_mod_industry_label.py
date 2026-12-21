import vedro
from d42 import schema

from contexts.freight import removed_localized_mine_label
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    The line name uses the mod’s translation for the mine.
    The player previews the name again once the translation is unavailable.

    Expected result: The name explicitly mentions coal even if the origin’s name stays the same.
    """

    subject = 'show cargo without a mod industry label ({case})'

    @vedro.params('station name', 'Северный терминал', None, 'Северный терминал')
    @vedro.params('same text as the translation', 'Шахта', None, 'Шахта')
    @vedro.params('game translation', 'Северный терминал', 'Угольная шахта', 'Угольная шахта')
    def __init__(self, case, station, translation, expected):
        self.case, self.station, self.translation, self.expected = case, station, translation, expected

    def given_removed_localized_mine_label(self):
        self.game, self.initial = removed_localized_mine_label(self.station, self.translation)

    def when_preview_name(self):
        self.preview = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_mine_label_should_imply_coal(self):
        assert self.initial == schema.str('Intercity · Truck 01: Шахта → York')

    def and_the_fallback_name_should_include_coal(self):
        assert self.preview == schema.str(f'Intercity · Truck 01: {self.expected} → York (Coal)')
