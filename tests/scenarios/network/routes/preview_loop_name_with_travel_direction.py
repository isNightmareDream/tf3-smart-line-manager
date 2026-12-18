import vedro

from contexts.naming import created_line_around_square
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
        A bus follows a loop around a square.
        The player previews the suggested name.

        Expected result: the arrow shows the direction of travel around the loop.
    """
    subject = 'preview loop name with travel direction (clockwise={clockwise}, closed={closed})'

    @vedro.params(True, True, '↻')
    @vedro.params(False, True, '↺')
    @vedro.params(True, False, '↻')
    @vedro.params(False, False, '↺')
    def __init__(self, clockwise, closed, arrow):
        self.clockwise, self.closed, self.arrow = clockwise, closed, arrow

    def given_loop(self):
        self.game = created_line_around_square(self.clockwise, self.closed)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_show_the_direction(self):
        assert self.response == LineNameSchema % f'York · Bus: Loop {self.arrow}'
