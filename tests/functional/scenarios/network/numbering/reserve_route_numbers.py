import vedro

from contexts.numbering import previewed_in_reverse_order
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema


class Scenario(vedro.Scenario):
    """
    Some of the three line names include route numbers.
    The player previews the names in reverse order and then in forward order.

    Expected result: Valid numbers stay in place. The preview order has no effect on how free numbers are assigned.
    """

    subject = 'reserve route numbers ({case})'

    @vedro.params('new route fills gap', 'Manual', 'York · BU01: Old', 'York · Bus 03: Old', [2, 1, 3])
    @vedro.params('copied number', 'York · BU03: Old', 'York · BU03: Old', 'Manual', [3, 1, 2])
    @vedro.params('vehicle change', 'York · EB07: Old', 'York · BU07: Old', 'York | EB09 | Old', [1, 7, 9])
    @vedro.params('town change', 'Leeds · BU07: Old', 'York · BU07: Old', 'York | BU09 | Old', [1, 7, 9])
    @vedro.params('manual digits', 'Manual 42', 'York · Bus: North 2', 'York · Bus 100: Old', [1, 2, 100])
    def __init__(self, case, first, second, third, numbers):
        self.case = case
        self.names = [first, second, third]
        self.numbers = numbers

    def given_reverse_order_preview(self):
        self.game, self.preview = previewed_in_reverse_order(self.names)

    def when_preview_names(self):
        self.repeated = NetworkApi(self.game).preview_names([1, 2, 3])

    def then_the_first_preview_should_respect_existing_numbers(self):
        assert self.preview == LineNamesSchema % [
            f'York · Bus {self.numbers[0]:02}: Center — North',
            f'York · Bus {self.numbers[1]:02}: Center — North',
            f'York · Bus {self.numbers[2]:02}: Center — North 2',
        ]

    def and_preview_order_should_not_affect_numbers(self):
        assert self.repeated == LineNamesSchema % self.preview
