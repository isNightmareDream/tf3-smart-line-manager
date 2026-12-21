import vedro

from contexts.groups import created_line_manager
from interfaces.line_manager import LineManagerApi
from schemas.groups import WindowOptionsSchema


class Scenario(vedro.Scenario):
    """
    The Line Manager mod is enabled.
    The player opens an in-game window.

    Expected result: Only the Line Manager window can be moved and resized.
    """

    subject = 'open window when line manager mod is enabled ({window_id})'

    @vedro.params('menu.management', True)
    @vedro.params('menu.statistics.window', False)
    def __init__(self, window_id, managed):
        self.window_id, self.managed = window_id, managed

    def given_manager(self):
        self.game = created_line_manager()

    def when_open_window(self):
        self.response = LineManagerApi(self.game).open_window(self.window_id)

    def then_it_should_apply_the_window_options(self):
        assert self.response == WindowOptionsSchema % {
            'resizable': self.managed,
            'movable': self.managed,
            'compact': not self.managed,
        }
