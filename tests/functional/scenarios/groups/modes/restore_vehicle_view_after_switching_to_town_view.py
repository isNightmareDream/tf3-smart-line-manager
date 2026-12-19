import vedro

from contexts.groups import switched_to_town_view
from library.enums.grouping_mode import GroupingMode
from schemas.groups import GroupRowsSchema


class Scenario(vedro.Scenario):
    """
    York was expanded under Buses before switching to town view.
    The player returns to vehicle view.

    Expected result: the original bus and town groups are still expanded.
    """

    subject = 'restore vehicle view after switching to town view'

    def given_town_view(self):
        self.manager = switched_to_town_view()

    def when_restore_vehicle_view(self):
        self.response = self.manager.choose_grouping(GroupingMode.VEHICLE)

    def then_it_should_restore_the_expanded_groups(self):
        assert self.response == GroupRowsSchema % [
            '−  Buses  (3)  ·  3  veh.',
            '      −  York  (2)  ·  2  veh.',
            1,
            2,
            '      +  Zurich  (1)  ·  1  veh.',
            '+  Intercity  (1)  ·  1  veh.',
            '+  Trucks  (1)  ·  1  veh.',
            '+  Depots  (1)',
        ]
