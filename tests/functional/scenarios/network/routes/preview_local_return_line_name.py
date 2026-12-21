import vedro

from contexts.naming import created_local_return_line
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    A bus runs from the town center through the northern district to the port and returns the same way.
    The player previews the line name.

    Expected result: The name lists the port as the terminus.
    """

    subject = 'preview local return line name (closed={closed}, assigned={assigned})'

    @vedro.params(True, True, 'York · Bus 01: Center — Port')
    @vedro.params(False, True, 'York · Bus 01: Center — Port')
    @vedro.params(True, False, 'Center · Bus 01 — Port')
    @vedro.params(False, False, 'Center · Bus 01 — Port')
    def __init__(self, closed, assigned, expected):
        self.closed = closed
        self.assigned = assigned
        self.expected = expected

    def given_local_line(self):
        self.game = created_local_return_line(self.closed, self.assigned)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_include_the_turnaround_stop(self):
        assert self.response == LineNameSchema % self.expected
