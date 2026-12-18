import vedro

from contexts.naming import created_lines_via_landmarks
from interfaces.network import NetworkApi
from schemas.network import LineNameSchema


class Scenario(vedro.Scenario):
    """
        Several bus lines share their endpoints but serve different intermediate stops.
        The player previews the suggested name.

        Expected result: the name favors a less common stop, taking landmark priority and name length into account.
    """
    subject = 'preview line name with competing landmarks ({case})'

    @vedro.params('rarity', [('RailStation', 'Port'), ('RailStation',), ('Center',)], 'Port')
    @vedro.params('priority', [('Center', 'Airport', 'RailStation'), ('Port',)], 'RailStation')
    @vedro.params('route order', [('Market', 'School'), ('Port',)], 'Market')
    @vedro.params('repeated visit', [('Market', 'Market', 'Park'), ('Port',)], 'Market')
    @vedro.params('long first choice', [('International Airport', 'Park'), ('Port',)], 'Park')
    def __init__(self, case, routes, landmark):
        self.case, self.routes, self.landmark = case, routes, landmark

    def given_lines(self):
        self.game = created_lines_via_landmarks(self.routes)

    def when_preview_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_include_the_best_landmark(self):
        assert self.response == LineNameSchema % f'York · Bus: West — East via {self.landmark}'
