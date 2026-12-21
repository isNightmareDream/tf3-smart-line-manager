import vedro
from d42 import schema

from contexts.groups import created_line_manager, created_manager_without_settings
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
    The starting view is invalid or the settings are unavailable.
    The player opens the Line Manager.

    Expected result: Lines are grouped by vehicle type.
    """

    subject = 'try to open line manager with invalid settings ({case})'

    @vedro.params('below range', lambda: created_line_manager(mode=-1))
    @vedro.params('above range', lambda: created_line_manager(mode=6))
    @vedro.params('fractional', lambda: created_line_manager(mode=1.5))
    @vedro.params('non-numeric', lambda: created_line_manager(mode='invalid'))
    @vedro.params('unavailable settings api', created_manager_without_settings)
    def __init__(self, case, create_manager):
        self.case = case
        self.create_manager = create_manager

    def given_invalid_settings(self):
        self.game = self.create_manager()

    def when_open_line_manager(self):
        LineManagerApi(self.game).rows()

    def then_it_should_fall_back_to_vehicle_view(self):
        assert self.game.ui.observed.mode == schema.int(GroupingMode.VEHICLE)
