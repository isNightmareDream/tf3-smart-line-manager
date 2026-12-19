import vedro

from contexts.groups import expanded_all_groups


class Scenario(vedro.Scenario):
    subject = 'update expanded groups before the timer fires ({change})'

    @vedro.params('rename', [2, 1, 5, 4, 3, 99])
    @vedro.params('add depot', [1, 2, 5, 4, 3, 98, 99])
    @vedro.params('replace depot', [1, 2, 5, 4, 3, 98])
    @vedro.params('deleted line still in native list', [2, 5, 4, 3, 99])
    def __init__(self, change, expected):
        self.change = change
        self.expected = expected

    def given_expanded_groups(self):
        self.manager = expanded_all_groups()

    def when_the_network_changes(self):
        ui = self.manager.ui
        if self.change == 'rename':
            ui.names[1], ui.names[2] = 'Bus 10', 'Bus 2'
        elif self.change == 'add depot':
            ui.addDepot(98)
        elif self.change == 'replace depot':
            ui.replaceRow(6, 98)
        else:
            ui.observed.deleted = 1
        self.rows = self.manager.rows()

    def then_the_visible_entities_should_be_current(self):
        assert [row for row in self.rows if isinstance(row, int)] == self.expected
