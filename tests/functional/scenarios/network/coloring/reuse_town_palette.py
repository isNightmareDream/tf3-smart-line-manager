import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'reuse the palette across enumeration orders and refresh it when town IDs change'

    def given_fourteen_towns(self):
        self.game = created_network_with_lines(count=1)
        self.ids = self.game.townIds
        for i in range(1, 15):
            self.ids[i] = 10000 + i
            self.game.townCenter(self.ids[i], i * i % 17, i % 3)
        self.initial = dict(self.game.palette())
        assert [self.initial[self.ids[i]] for i in range(1, 15)] == [
            0,
            6,
            3,
            9,
            1,
            2,
            11,
            4,
            7,
            1,
            9,
            10,
            5,
            8,
        ]

    def when_enumeration_order_changes(self):
        self.ids[1], self.ids[7] = self.ids[7], self.ids[1]
        self.repeated = dict(self.game.palette())

    def then_no_centers_should_be_read_again(self):
        assert self.repeated == self.initial
        assert self.game.geoReads.centers == 14

    def and_a_replacement_with_the_same_count_should_refresh_the_palette(self):
        self.ids[14] = 10015
        updated = dict(self.game.palette())
        assert 10014 not in updated
        assert 10015 in updated
        for town in range(10001, 10014):
            assert updated[town] == self.initial[town]

    def and_a_new_town_should_preserve_existing_hues(self):
        previous = dict(self.game.palette())
        self.ids[15] = 10016
        updated = dict(self.game.palette())
        assert 10016 in updated
        assert all(updated[town] == hue for town, hue in previous.items())
