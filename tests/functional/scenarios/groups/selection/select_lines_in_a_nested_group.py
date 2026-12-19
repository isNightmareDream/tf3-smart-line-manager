import vedro
from d42 import schema

from contexts.groups import expanded_intercity_group, fetched_selection


class Scenario(vedro.Scenario):
    """
    The player has expanded the Intercity group.
    The player uses the select control of its vehicle subgroup.

    Expected result: the intercity line becomes selected.
    """

    subject = 'select lines in a nested group'

    def given_expanded_intercity(self):
        self.manager = expanded_intercity_group()

    def when_select_intercity_buses(self):
        self.manager.select_group('      +  Buses  (1)')

    def then_it_should_select_the_intercity_line(self):
        assert fetched_selection(self.manager) == schema.list(
            [
                schema.int(4),
            ]
        )
