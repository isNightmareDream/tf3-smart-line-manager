import vedro
from d42 import schema

from contexts.naming import created_shifted_return
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    The first stop is midway between two turnaround points.
    The player previews the line name.

    Expected result: The name shows turnaround points A and E as the endpoints.
    """

    subject = 'preview a shifted return'

    def given_created_shifted_return(self):
        self.game = created_shifted_return()

    def when_preview_name(self):
        self.name = NetworkApi(self.game).preview_name(line_id=1)

    def then_use_the_turnarounds(self):
        assert self.name == schema.str('York · Bus 01: A — E')
