import vedro

from contexts.network import created_network_with_lines
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema


class Scenario(vedro.Scenario):
    subject = 'reserve route numbers before filling gaps ({case})'

    @vedro.params('new route fills gap', 'Manual', 'York · BU01: Old', 'York · Bus 03: Old', [2, 1, 3])
    @vedro.params('copied number', 'York · BU03: Old', 'York · BU03: Old', 'Manual', [3, 1, 2])
    @vedro.params('vehicle change', 'York · EB07: Old', 'York · BU07: Old', 'York | EB09 | Old', [1, 7, 9])
    @vedro.params('town change', 'Leeds · BU07: Old', 'York · BU07: Old', 'York | BU09 | Old', [1, 7, 9])
    @vedro.params('manual digits', 'Manual 42', 'York · Bus: North 2', 'York · Bus 100: Old', [1, 2, 100])
    def __init__(self, case, first, second, third, numbers):
        self.case = case
        self.names = [first, second, third]
        self.numbers = numbers

    def given_existing_names(self):
        self.game = created_network_with_lines(count=3)
        for i, name in enumerate(self.names, 1):
            self.game.names[i] = name

    def when_applying_a_reverse_order_preview_and_previewing_again(self):
        api = NetworkApi(self.game)
        self.preview = api.preview_names([3, 2, 1])
        for i, name in enumerate(self.preview, 1):
            self.game.names[i] = name
        self.game.advance(250_000)
        self.repeated = api.preview_names([1, 2, 3])

    def then_the_first_preview_should_respect_existing_numbers(self):
        first, second, third = self.numbers
        assert self.preview == LineNamesSchema % [
            f'York · Bus {first:02}: Center — North',
            f'York · Bus {second:02}: Center — North',
            f'York · Bus {third:02}: Center — North 2',
        ]

    def and_applying_names_should_not_change_the_next_preview(self):
        assert self.repeated == self.preview
