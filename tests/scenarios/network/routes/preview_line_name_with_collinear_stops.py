import vedro

from contexts.naming import created_line_along_straight_road
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
        All stops on the line lie on a straight line.
        The player previews the suggested name.

        Expected result: only a route that ends at its first stop is labeled as a loop, without a direction arrow.
    """
    subject = 'preview line name with collinear stops (closed={closed})'

    @vedro.params(True, 'Loop')
    @vedro.params(False, 'Center — Port')
    def __init__(self, closed, route):
        self.closed, self.route = closed, route

    def given_line(self):
        self.game = created_line_along_straight_road(self.closed)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_omit_the_direction_arrow(self):
        assert self.response == LineNameSchema % f'York · Bus: {self.route}'
