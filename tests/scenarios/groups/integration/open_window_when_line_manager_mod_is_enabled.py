import vedro
from d42 import schema

from contexts.groups import created_line_manager


class Scenario(vedro.Scenario):
    """
        The player has enabled the mod and opens a game window.

        Expected result: the mod enables moving and resizing only for the line manager.
    """
    subject = 'open window when line manager mod is enabled ({window_id})'

    @vedro.params('menu.management', True)
    @vedro.params('menu.statistics.window', False)
    def __init__(self, window_id, managed):
        self.window_id, self.managed = window_id, managed

    def given_manager(self):
        self.manager = created_line_manager()

    def when_open_window(self):
        self.response = self.manager.open_window(self.window_id)

    def then_it_should_set_resize_permission(self):
        assert self.response['resizable'] == schema.bool(self.managed)

    def and_it_should_set_move_permission(self):
        assert self.response['movable'] == schema.bool(self.managed)

    def and_it_should_use_the_expected_title_bar(self):
        assert self.response['compact'] == schema.bool(not self.managed)
