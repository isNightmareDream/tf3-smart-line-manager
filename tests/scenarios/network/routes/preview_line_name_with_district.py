import vedro

from contexts.naming import created_line_with_district
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
        A bus runs from the town center to one of eight districts.
        The player previews the suggested name.

        Expected result: the destination label shows its compass direction from the town center.
    """
    subject = 'preview line name with district (x={x}, y={y})'

    @vedro.params(1000, 414, 'East')
    @vedro.params(1000, 415, 'Northeast')
    @vedro.params(0, 800, 'North')
    @vedro.params(-800, 800, 'Northwest')
    @vedro.params(-800, 0, 'West')
    @vedro.params(-800, -800, 'Southwest')
    @vedro.params(0, -800, 'South')
    @vedro.params(800, -800, 'Southeast')
    def __init__(self, x, y, direction):
        self.x, self.y, self.direction = x, y, direction

    def given_line(self):
        self.game = created_line_with_district(self.x, self.y)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_show_the_district(self):
        assert self.response == LineNameSchema % f'York · Bus: Center — {self.direction}'
