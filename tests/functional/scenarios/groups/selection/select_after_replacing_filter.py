import vedro

from contexts.groups import created_line_manager, fetched_selection


class Scenario(vedro.Scenario):
    subject = 'select York after the filter changes lines but preserves the header'

    def given_retained_header(self):
        self.manager = created_line_manager()
        self.manager.rows(hidden=1)

    def when_selecting_the_other_line(self):
        self.manager.rows(hidden=2)
        self.manager.select_group('      −  York  (1)', parent='−  Buses  (2)')

    def then_only_the_visible_line_is_selected(self):
        assert fetched_selection(self.manager) == [1]
