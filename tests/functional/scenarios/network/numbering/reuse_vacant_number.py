import vedro

from contexts.numbering import created_network_with_vacant_number
from interfaces.network import NetworkApi
from schemas.network import LineNamesSchema


class Scenario(vedro.Scenario):
    """
    The player has deleted the second bus line and created a new one.
    The player previews the line name.

    Expected result: The new line gets number 02 and the others keep their numbers.
    """

    subject = 'reuse a vacant number'

    def given_a_new_line_after_removing_the_second_bus(self):
        self.game = created_network_with_vacant_number()

    def when_previewing_the_remaining_lines(self):
        self.names = NetworkApi(self.game).preview_names([4, 3, 1])

    def then_only_the_new_line_should_receive_number_two(self):
        assert self.names == LineNamesSchema % [
            'York · BU01: Center — North',
            'York · BU03: Center — North 2',
            'York · BU02: Center — North',
        ]
