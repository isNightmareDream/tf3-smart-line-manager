import vedro
from d42 import schema

from contexts.preview import removed_station_after_locating_stops
from interfaces.network import NetworkApi
from schemas.network import GeographyReadsSchema


class Scenario(vedro.Scenario):
    """
    Two lines serve stops with identical names and no coordinates.
    The player previews the names again when coordinates become available and again after a station is removed.

    Expected result: The preview shows one label at first, then districts, then stop names after removal.
    """

    subject = 'refresh cached station geography'

    def given_removed_station_after_locating_stops(self):
        self.game, self.initial, self.reads, self.located = removed_station_after_locating_stops()

    def when_preview_name(self):
        self.removed = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_initial_name_should_use_the_stop_label(self):
        assert self.initial == schema.str('York · Bus 01: Square')

    def and_both_lines_should_share_station_data(self):
        assert self.reads == GeographyReadsSchema % {'positions': 2, 'centers': 2}

    def and_positions_should_determine_the_districts(self):
        assert self.located == schema.str('York · Bus 01: Center — North')

    def and_removing_the_station_should_restore_stop_names(self):
        assert self.removed == schema.str('York · Bus 01: Square — Garden')
