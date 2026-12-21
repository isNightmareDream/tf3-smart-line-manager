import vedro
from d42 import schema

from contexts.naming import created_numbered_stop_east_of_center
from contexts.network import fetched_stop_name
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    A stop east of the town center has either a default name or a custom one.
    The player previews the line name.

    Expected result: The direction replaces only a default name in the preview. The stop itself keeps its name.
    """

    subject = 'recognize numbered stop names ({name})'

    @vedro.params('Остановка 12', 'East')
    @vedro.params('Дорожная остановка №12', 'East')
    @vedro.params('Road Stop #12', 'East')
    @vedro.params('York Station #12', 'East')
    @vedro.params('Станция «York» №12', 'East')
    @vedro.params('York Station', 'East')
    @vedro.params('Станция «York»', 'East')
    @vedro.params('Парк №12', 'Парк №12')
    @vedro.params('Market #12', 'Market #12')
    @vedro.params('Автобусная остановка 12', 'East')
    @vedro.params('York — Станция 12', 'East')
    @vedro.params('York — Station 12', 'East')
    @vedro.params('Stop 12', 'East')
    @vedro.params('Bus Stop 12', 'East')
    @vedro.params('12', 'East')
    @vedro.params('Остановка 12 км', 'Остановка 12 км')
    @vedro.params('Bus Stop 12 West', 'Bus Stop 12 West')
    @vedro.params('Площадь 1905 года', 'Площадь 1905 года')
    def __init__(self, name, endpoint):
        self.name = name
        self.endpoint = endpoint

    def given_created_numbered_stop_east_of_center(self):
        self.game = created_numbered_stop_east_of_center(self.name)

    def when_preview_name(self):
        self.preview = NetworkApi(self.game).preview_name(line_id=1)

    def then_only_generic_names_should_be_replaced(self):
        assert self.preview == schema.str(f'York · Bus 01: Center — {self.endpoint}')

    def and_the_original_stop_name_should_be_preserved(self):
        assert fetched_stop_name(self.game, stop_id=10003) == schema.str(self.name)
