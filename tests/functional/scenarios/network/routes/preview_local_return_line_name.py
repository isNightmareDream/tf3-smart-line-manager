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

    subject = 'preview local return line name (closed={closed}, assigned={assigned})'

    @vedro.params(True, True)
    @vedro.params(False, True)
    @vedro.params(True, False)
    @vedro.params(False, False)
    def __init__(self, closed, assigned):
        self.closed = closed
        self.assigned = assigned

    def given_local_line(self):
        self.game = created_local_return_line(self.closed)
        if not self.assigned:
            for station in (10002, 10003, 10004):
                self.game.stationTowns[station] = None

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_include_the_turnaround_stop(self):
        expected = 'York · Bus 01: Center — Port' if self.assigned else 'Center · Bus 01 — Port'
        assert self.response == LineNameSchema % expected
