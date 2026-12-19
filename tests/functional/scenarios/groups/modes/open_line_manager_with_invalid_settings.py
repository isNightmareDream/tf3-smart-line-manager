from functools import partial

import vedro

from contexts.groups import created_line_manager, created_manager_without_settings
from library.enums.grouping_mode import GroupingMode


class Scenario(vedro.Scenario):
    """
    The starting view is invalid or the settings API is unavailable.
    The player opens the manager.

    Expected result: vehicle view is used as the fallback.
    """

    subject = 'open line manager with invalid settings ({case})'

    @vedro.params('below range', partial(created_line_manager, mode=-1))
    @vedro.params('above range', partial(created_line_manager, mode=6))
    @vedro.params('fractional', partial(created_line_manager, mode=1.5))
    @vedro.params('non-numeric', partial(created_line_manager, mode='invalid'))
    @vedro.params('unavailable settings api', created_manager_without_settings)
    def __init__(self, case, create_manager):
        self.case = case
        self.create_manager = create_manager

    def given_invalid_settings(self):
        self.manager = self.create_manager()

    def when_open_line_manager(self):
        self.manager.rows()

    def then_it_should_fall_back_to_vehicle_view(self):
        assert self.manager.ui.observed.mode == GroupingMode.VEHICLE
