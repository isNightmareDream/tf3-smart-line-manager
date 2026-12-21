import vedro
from d42 import schema

from contexts.groups import changed_network, fetched_entity_ids
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    Lines or depots in expanded groups have changed.
    The Line Manager refreshes the list before the timer fires.

    Expected result: The current lines and depots appear in the correct order.
    """

    subject = 'update cached group rows ({change})'

    @vedro.params('rename', [2, 1, 5, 4, 3, 99])
    @vedro.params('add depot', [1, 2, 5, 4, 3, 98, 99])
    @vedro.params('replace depot', [1, 2, 5, 4, 3, 98])
    @vedro.params('deleted line still in native list', [2, 5, 4, 3, 99])
    def __init__(self, change, expected):
        self.change = change
        self.expected = expected

    def given_changed_network_with_expanded_groups(self):
        self.game = changed_network(self.change)

    def when_redrawing_the_list(self):
        self.rows = LineManagerApi(self.game).rows()

    def then_the_visible_entities_should_be_current(self):
        assert fetched_entity_ids(self.rows) == schema.list(schema.int.min(1)) % self.expected
