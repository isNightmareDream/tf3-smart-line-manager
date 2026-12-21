import vedro
from d42 import schema

from contexts.groups import opened_line_manager
from interfaces.line_manager import LineManagerApi


class Scenario(vedro.Scenario):
    """
    The Line Manager is open.
    The player opens another table.

    Expected result: The rows in the other table stay unchanged.
    """

    subject = 'render other tables when line manager is open ({case})'

    @vedro.params('with ref', True)
    @vedro.params('without ref', False)
    def __init__(self, case, with_ref):
        self.case = case
        self.with_ref = with_ref

    def given_opened_line_manager(self):
        self.game = opened_line_manager()

    def when_render_other_tables(self):
        self.response = LineManagerApi(self.game).render_other_tables(self.with_ref)

    def then_it_should_leave_unrelated_tables_unchanged(self):
        assert self.response == schema.bool(True)
