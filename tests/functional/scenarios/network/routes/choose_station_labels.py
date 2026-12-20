import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'choose station labels ({case})'

    @vedro.params('rail stations', 'York', 'York', 'RailStation — North MainStation')
    @vedro.params('named stop', 'York — University', 'York', 'University — North MainStation')
    def __init__(self, case, first, last, expected):
        self.case, self.first, self.last, self.expected = case, first, last, expected

    def given_two_rail_stations(self):
        self.game = created_network_with_lines(count=1)
        self.game.names[10002], self.game.names[10003] = self.first, self.last
        self.game.constructions[10002] = self.game.constructions[10003] = 20009
        self.game.position(10002, 0, 0)
        self.game.position(10003, 0, 800)

    def when_previewing_the_route(self):
        self.name = self.game.rename(1)

    def then_use_the_name_or_the_station_location(self):
        assert self.name == f'York · Bus 01: {self.expected}'
