import vedro
from d42 import schema

from contexts.freight import switched_loading_station_after_preview
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    Two freight lines use different stations in the same station group.
    The player switches the second line from the mine to the terminal and previews its name again.

    Expected result: The name mentions coal at the terminal, omits it at the mine and shows it again after the
    switch.
    """

    subject = 'share a station group between freight lines'

    def given_switched_loading_station_after_preview(self):
        self.game, self.terminal, self.mine = switched_loading_station_after_preview()

    def when_preview_name(self):
        self.switched = NetworkApi(self.game).preview_name(line_id=2)

    def then_the_terminal_should_show_the_cargo(self):
        assert self.terminal == schema.str.regex(r'(?s)\A.* \(Coal\)\Z')

    def and_the_mine_should_omit_the_cargo(self):
        assert self.mine == schema.str.regex(r'(?s)\A.*(?<! \(Coal\))\Z')

    def and_switching_stations_should_restore_the_cargo(self):
        assert self.switched == schema.str.regex(r'(?s)\A.* \(Coal\)\Z')
