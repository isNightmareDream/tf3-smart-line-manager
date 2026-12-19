import vedro

from contexts.network import created_network_with_lines


class Scenario(vedro.Scenario):
    subject = 'ignore a stale suggestion after another line releases a numeric suffix'

    def given_a_preview_and_an_initial_color_scan(self):
        self.game = created_network_with_lines(count=3)
        self.calls = self.game.trackNaming()
        self.game.tick()
        self.game.names[1] = self.game.rename(1)
        self.old = self.game.rename(2)
        self.game.tick()
        assert len(self.game.commands) == 1
        self.before = self.calls.total

    def when_applying_an_outdated_name(self):
        self.game.routes[3].stops[2] = self.game.stop(10003)
        self.game.names[2] = self.old
        self.game.tick()

    def then_only_the_modified_route_should_be_recomputed(self):
        assert self.calls.total == self.before + 1
        assert len(self.game.commands) == 1

    def and_applying_the_current_name_should_color_only_the_renamed_line(self):
        self.game.names[2] = self.game.fullNames()[2].generatedName
        before = self.calls.total
        self.game.tick()
        assert self.calls.total == before
        assert len(self.game.commands) == 2
        assert self.game.commands[2].lineId == 2
