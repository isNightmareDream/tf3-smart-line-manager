import vedro
from d42 import schema

from contexts.naming import classified_shared_station_with_one_town
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    The first station in a shared station group belongs to no town.
    The player groups the lines and previews the route name.

    Expected result: Both the group and the name identify the York–Leeds line as intercity.
    """

    subject = 'resolve a shared station town'

    def given_classified_shared_station_with_one_town(self):
        self.game, self.intercity = classified_shared_station_with_one_town()

    def when_preview_name(self):
        self.preview = NetworkApi(self.game).preview_name(line_id=1)

    def then_classification_should_identify_intercity_service(self):
        assert self.intercity == schema.bool(True)

    def and_the_preview_should_show_both_towns(self):
        assert self.preview == schema.str('Intercity · Bus 01: York — Leeds')
