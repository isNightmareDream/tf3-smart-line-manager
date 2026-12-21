import vedro
from d42 import schema

from contexts.preview import replaced_stop_after_moving_it
from interfaces.network import NetworkApi
from schemas.network import GeographyReadsSchema


class Scenario(vedro.Scenario):
    """
    Two lines share stops.
    The player previews the names again after moving a stop and after replacing it.

    Expected result: The game reads shared stop data once per recalculation. The names reflect the new location.
    """

    subject = 'reuse shared stop geography'

    def given_replaced_stop_after_moving_it(self):
        self.game, self.initial, self.reads, self.moved = replaced_stop_after_moving_it()

    def when_preview_name(self):
        self.replaced = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_initial_name_should_show_the_northern_stop(self):
        assert self.initial == schema.str('York · Bus 01: Center — North')

    def and_both_lines_should_share_geography(self):
        assert self.reads == GeographyReadsSchema % {'names': 5, 'positions': 2, 'centers': 1}

    def and_moving_the_stop_should_update_the_direction(self):
        assert self.moved == schema.str('Leeds · Bus 01: Center — East')

    def and_replacing_the_stop_should_update_the_direction(self):
        assert self.replaced == schema.str('Leeds · Bus 01: Center — West')
