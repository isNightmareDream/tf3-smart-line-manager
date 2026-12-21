import vedro
from d42 import schema

from contexts.groups import fetched_log_messages, opened_window_without_content
from interfaces.line_manager import LineManagerApi
from schemas.groups import WindowWithoutContentSchema


class Scenario(vedro.Scenario):
    """
    The Line Manager window has no content.
    The game renders the window again.

    Expected result: The window settings stay unchanged. The log shows one warning about missing content.
    """

    subject = 'leave a window without content unchanged'

    def given_a_manager_window_without_content(self):
        self.game, self.log, self.params = opened_window_without_content()

    def when_the_window_is_rendered_again(self):
        self.window = LineManagerApi(self.game).render_window(self.params)

    def then_the_original_options_should_be_preserved(self):
        assert self.window == WindowWithoutContentSchema % {
            'id': 'menu.management',
            'tool': 'management',
            'compact': True,
        }

    def and_it_should_warn_only_once(self):
        assert fetched_log_messages(self.log) == schema.list(
            [
                schema.str.contains('Manager window failed: missing content'),
            ]
        )
