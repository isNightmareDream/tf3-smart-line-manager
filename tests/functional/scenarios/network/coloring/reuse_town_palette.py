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

    def when_towns_are_reordered_replaced_and_added(self):
        self.ids[1], self.ids[7] = self.ids[7], self.ids[1]
        self.repeated = dict(self.game.palette())
        self.center_reads = self.game.geoReads.centers
        self.ids[14] = 10015
        self.game.townCenter(10015, 0, 0)
        self.replaced = dict(self.game.palette())
        self.ids[15] = 10016
        self.game.townCenter(10016, 0, 0)
        self.expanded = dict(self.game.palette())

    def then_no_centers_should_be_read_again(self):
        hues = [0, 6, 3, 9, 1, 2, 11, 4, 7, 1, 9, 10, 5, 8]
        assert self.initial == dict(enumerate(hues, start=10001))
        assert self.repeated == self.initial
        assert self.center_reads == 14

    def and_a_replacement_with_the_same_count_should_refresh_the_palette(self):
        expected = self.initial.copy()
        del expected[10014]
        assert self.replaced == {**expected, 10015: 4}

    def and_a_new_town_should_preserve_existing_hues(self):
        assert self.expanded == {**self.replaced, 10016: 8}
