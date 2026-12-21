import vedro
from d42 import schema

from contexts.naming import created_numbered_stop_without_position
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    Stop 12 has no known coordinates.
    The player previews the line name.

    Expected result: The stop keeps its original name, “Stop 12”.
    """

    subject = 'keep a numbered stop name without position'

    def given_created_numbered_stop_without_position(self):
        self.game = created_numbered_stop_without_position()

    def when_preview_name(self):
        self.preview = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_stop_name_should_remain_visible(self):
        assert self.preview == schema.str('York · Bus 01: Center — Остановка 12')
