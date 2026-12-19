import vedro

from contexts.groups import expanded_bus_group, fetched_select_controls


class Scenario(vedro.Scenario):
    """
    The player has expanded Buses in the vehicle view.
    The player looks at the group headings.

    Expected result: only leaf groups carry the select control; parents and depots do not.
    """

    subject = 'render parent groups without a select control'

    def given_expanded_buses(self):
        self.manager = expanded_bus_group()

    def when_open_manager(self):
        self.manager.rows()

    def then_it_should_offer_selection_for_leaves_only(self):
        assert fetched_select_controls(self.manager) == {
            'buses': False,
            'york': True,
            'depots': False,
        }
