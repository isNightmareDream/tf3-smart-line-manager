import vedro

from contexts.network import added_line_between_previews
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
        A second line was added while the previous preview was cached.
        The player previews the new line.

        Expected result: the preview includes the new line and resolves the duplicate name.
    """
    subject = "preview name after adding a line"

    def given_new_line(self):
        self.game = added_line_between_previews()

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=2)

    def then_it_should_number_the_new_line(self):
        assert self.response == LineNameSchema % 'York · Bus: Center — North 2'
