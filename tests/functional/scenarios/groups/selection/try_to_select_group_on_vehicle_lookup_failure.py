import vedro
from d42 import schema

from contexts.groups import failed_vehicle_lookup, fetched_selection
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    Vehicles cannot be retrieved for one of York’s lines.
    The player tries to select the York group.

    Expected result: The line and vehicle selections stay unchanged and a warning appears.
    """

    subject = 'try to select a group on vehicle lookup failure'

    def given_unavailable_vehicles(self):
        self.game = failed_vehicle_lookup()

    def when_selecting_york(self):
        LineManagerApi(self.game).select_group('      +  York  (2)')

    def then_selection_should_remain_unchanged(self):
        assert fetched_selection(self.game) == schema.list.len(0)

    def and_vehicles_should_not_change(self):
        assert self.game.ui.observed.fleetUpdates == schema.int(0)

    def and_it_should_report_the_lookup_failure(self):
        assert self.game.ui.observed.warning == schema.str.contains('vehicle read failed')
