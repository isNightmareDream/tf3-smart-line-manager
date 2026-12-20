import vedro

from contexts.network import created_network_with_shared_station


class Scenario(vedro.Scenario):
    subject = 'resolve the town of a shared station when its first member has no town'

    def given_a_town_on_the_second_member_only(self):
        self.game = created_network_with_shared_station()
        self.game.stationTowns[10003] = None

    def when_classifying_and_previewing(self):
        self.intercity = self.game.classify()[1].intercity
        self.preview = self.game.rename(1)

    def then_both_should_identify_intercity_service(self):
        assert self.intercity is True
        assert self.preview == 'Intercity · Bus 01: York — Leeds'
