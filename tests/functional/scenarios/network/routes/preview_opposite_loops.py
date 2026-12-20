import vedro

from contexts.naming import created_line_around_square


class Scenario(vedro.Scenario):
    subject = 'opposite loops share the airport landmark but have separate route numbers'

    def given_two_opposite_loops(self):
        self.game = created_line_around_square(clockwise=True, closed=True, count=2)
        self.game.names[10004] = 'Airport'
        for i, station in enumerate((10004, 10003, 10002, 10005, 10004), 1):
            self.game.routes[2].stops[i] = self.game.stop(station)

    def when_previewing_both(self):
        self.names = [self.game.rename(i) for i in (1, 2)]

    def then_keep_both_directions(self):
        assert self.names == ['York · Bus 01: Airport Loop ↻', 'York · Bus 02: Airport Loop ↺']
