import vedro

from contexts.network import created_network_with_second_passenger_slot
from interfaces.network import NetworkApi
from schemas.network import ClassifyLinesResponseSchema


class Scenario(vedro.Scenario):
    """
    Mail comes before passengers in the cargo list.
    The player groups the lines by cargo.

    Expected result: The first line carries mail and the second carries passengers.
    """

    subject = 'classify cargo with nonzero passenger id'

    def given_created_network_with_second_passenger_slot(self):
        self.game = created_network_with_second_passenger_slot()

    def when_classify_lines(self):
        self.lines = NetworkApi(self.game).classify_lines(with_cargo=True)

    def then_cargo_and_passengers_are_distinct(self):
        assert self.lines == ClassifyLinesResponseSchema % [{'pax': False, 'cargo': 'Mail'}, {'pax': True}]
