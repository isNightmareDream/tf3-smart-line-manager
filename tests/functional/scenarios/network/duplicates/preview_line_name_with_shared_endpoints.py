import vedro

from contexts.naming import created_lines_with_shared_endpoints
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    Two routes share their endpoints and a railway station. One then serves the port and the other the town center.
    The player previews the suggested name.

    Expected result: the name includes the stop that distinguishes the route.
    """

    subject = 'preview line name with shared endpoints (line={line_id})'

    @vedro.params(1, 'Port')
    @vedro.params(2, 'Center')
    def __init__(self, line_id, landmark):
        self.line_id, self.landmark = line_id, landmark

    def given_lines(self):
        self.game = created_lines_with_shared_endpoints()

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=self.line_id)

    def then_it_should_show_the_distinct_stop(self):
        assert (
            self.response == LineNameSchema % f'York · Bus {self.line_id:02}: West — East via {self.landmark}'
        )
