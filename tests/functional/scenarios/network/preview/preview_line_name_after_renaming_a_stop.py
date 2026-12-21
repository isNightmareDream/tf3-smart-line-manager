import vedro

from contexts.network import renamed_stop_after_preview
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
    The player renamed a stop while the preview was open.
    The player requests the line name again.

    Expected result: The old name remains until the preview expires, then the new name appears.
    """

    subject = 'preview line name after renaming a stop ({reason})'

    @vedro.params('cached preview', 1, 100_000, 'York · Bus 01: Center — North')
    @vedro.params('expired preview', 1, 250_000, 'York · Bus 01: Center — Harbor')
    @vedro.params('another line after expiry', 2, 500_000, 'York · Bus 02: Center — Harbor')
    def __init__(self, reason, line, delay, expected):
        self.reason = reason
        self.line = line
        self.delay = delay
        self.expected = expected

    def given_renamed_stop(self):
        self.game = renamed_stop_after_preview(delay=self.delay)

    def when_preview_line_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=self.line)

    def then_it_should_return_the_expected_name(self):
        assert self.response == LineNameSchema % self.expected
