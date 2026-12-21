import vedro
from d42 import schema

from contexts.preview import rescanned_network_after_api_recovery
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    Some data used to generate names is temporarily unavailable.
    The game recalculates names repeatedly during the outage and after the data returns.

    Expected result: The names stay the same. The log records the failure and recovery once each.
    """

    subject = 'report optional api failures ({operation})'

    @vedro.params('component', 'Line naming / Station component', 20002)
    @vedro.params('position', 'Line naming / Station position', 10002)
    @vedro.params('center', 'Line naming / District center', 10001)
    @vedro.params('settings', 'Mod settings', True)
    def __init__(self, field, operation, value):
        self.field, self.operation, self.value = field, operation, value

    def given_rescanned_network_after_api_recovery(self):
        self.game, self.log, self.names, self.warnings, self.palette_count = (
            rescanned_network_after_api_recovery(self.field, self.value)
        )

    def when_rebuild_names(self):
        NetworkApi(self.game).rebuild_names()

    def then_the_fallback_should_preserve_both_names(self):
        assert self.names == schema.list(schema.str('York · Bus 01: Center — North')).len(2)

    def and_the_operation_should_warn_once(self):
        assert self.warnings == schema.list([schema.str.contains(f'warning: [SLM] {self.operation} failed:')])

    def and_the_warning_should_explain_the_failure(self):
        assert self.warnings == schema.list([schema.str.contains('unavailable')])

    def and_the_palette_should_not_signal_recovery(self):
        assert self.palette_count == schema.int(1)

    def and_only_the_first_clean_scan_should_report_recovery(self):
        assert list(self.log.values()) == schema.list(schema.str) % [
            *self.warnings,
            f'message: [SLM] {self.operation} recovered',
        ]
