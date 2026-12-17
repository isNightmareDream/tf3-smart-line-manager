import vedro

from contexts.network import discarded_preview_with_damaged_name, fetched_name_repairs
from interfaces.network import NetworkApi
from schemas.network import RepairsSchema


class Scenario(vedro.Scenario):
    """
        An unselected line had a damaged Cyrillic name during the first preview.
        The player reopens the preview without applying the previous changes.

        Expected result: only the damaged name is repaired, exactly once.
    """
    subject = "preview line name after discarding a previous preview"

    def given_discarded_preview(self):
        self.game = discarded_preview_with_damaged_name()

    def when_preview_line_name(self):
        self.response = NetworkApi(self.game).preview_name(line_id=1)

    def then_it_should_repair_only_the_damaged_name_once(self):
        assert fetched_name_repairs(self.game) == RepairsSchema % [
            {
                'id': 2,
                'name': 'лес',
            },
        ]
