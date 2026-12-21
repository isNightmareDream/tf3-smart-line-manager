import vedro
from d42 import schema

from contexts.naming import failed_station_map_again_after_recovery
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    The station mapping is temporarily unavailable.
    The player repeats the preview during the outage, after recovery and during a second outage.

    Expected result: The current name stays in place during each outage. The game logs one warning per outage.
    """

    subject = 'preview without a station map'

    def given_failed_station_map_again_after_recovery(self):
        self.game, self.log, self.previews, self.warning_count = failed_station_map_again_after_recovery()

    def when_preview_name(self):
        self.last = NetworkApi(self.game).preview_name(line_id=1)

    def then_only_failed_previews_should_keep_the_current_name(self):
        assert [*self.previews, self.last] == schema.list(schema.str) % [
            'Manual 1',
            'Manual 1',
            'York · Bus 01: Center — North',
            'York · Bus 01: Center — North',
            'Manual 1',
        ]

    def and_repeated_failures_should_warn_once(self):
        assert self.warning_count == schema.int(1)

    def and_the_warning_should_identify_the_operation(self):
        assert list(self.log.values()) == schema.list(
            [schema.str.contains('warning: [SLM] Name preview failed:'), ...]
        )

    def and_the_warning_should_explain_the_failure(self):
        assert list(self.log.values()) == schema.list([schema.str.contains('station map unavailable'), ...])

    def and_recovery_should_allow_a_new_warning(self):
        assert list(self.log.values()) == schema.list(schema.str) % [
            self.log[1],
            'message: [SLM] Name preview recovered',
            self.log[1],
        ]
