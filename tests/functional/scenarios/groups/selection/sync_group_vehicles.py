import vedro

from contexts.groups import expanded_bus_group, fetched_selection


class Scenario(vedro.Scenario):
    subject = 'synchronize vehicles for a group ({case})'

    @vedro.params('new selection', False, False)
    @vedro.params('partial selection', True, False)
    @vedro.params('failed vehicle lookup', False, True)
    def __init__(self, case, partial, failed):
        self.case, self.partial, self.failed = case, partial, failed

    def given_expanded_buses(self):
        self.manager = expanded_bus_group()
        if self.partial:
            self.manager.ui.selectLine(1)
        if self.failed:
            self.manager.ui.failVehicleRead(2)

    def when_selecting_york(self):
        self.manager.select_group('      +  York  (2)')

    def then_lines_and_vehicles_should_agree(self):
        observed = self.manager.ui.observed
        if self.failed:
            assert fetched_selection(self.manager) == []
            assert observed.fleetUpdates == 0
            assert 'vehicle read failed' in observed.warning
            return
        assert fetched_selection(self.manager) == [1, 2]
        assert observed.fleetUpdates == 1
        assert sorted(observed.fleet.values()) == ([201] if self.partial else [101, 201])
        assert not observed.removed
