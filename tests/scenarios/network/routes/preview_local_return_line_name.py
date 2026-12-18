import vedro

from contexts.naming import created_local_return_line
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
        A bus runs from the town center through the northern district to the port and retraces its route.
        The player previews the suggested name.

        Expected result: the name shows the port as the destination.
    """
    subject = 'preview local return line name (closed={closed})'

    @vedro.params(True)
    @vedro.params(False)
    def __init__(self, closed):
        self.closed = closed

    def given_local_line(self):
        self.game = created_local_return_line(self.closed)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_include_the_turnaround_stop(self):
        assert self.response == LineNameSchema % 'York · Bus: Center — Port'
