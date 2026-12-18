import vedro

from contexts.naming import created_lines_via_landmarks
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
        Two bus lines share their endpoints. Their intermediate stops are either shared or have long names.
        The player previews the suggested name for the second line.

        Expected result: the second line's name ends with a numeric suffix.
    """
    subject = 'preview duplicate line name when no landmark is suitable ({case})'

    @vedro.params('shared stop', [('Port',), ('Port',)])
    @vedro.params('long stops', [('International Airport',), ('Central Railway Station',)])
    def __init__(self, case, routes):
        self.case, self.routes = case, routes

    def given_duplicate_lines(self):
        self.game = created_lines_via_landmarks(self.routes)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=2)

    def then_it_should_number_the_line(self):
        assert self.response == LineNameSchema % 'York · Bus: West — East 2'
