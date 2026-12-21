import vedro
from d42 import schema

from contexts.freight import changed_second_product_to_grain
from interfaces.network import NetworkApi


class Scenario(vedro.Scenario):
    """
    Two producers at the same site supply coal.
    One switches to grain and the player previews the line name again.

    Expected result: The name mentions coal again.
    """

    subject = 'refresh products of a shared construction'

    def given_changed_second_product_to_grain(self):
        self.game, self.initial = changed_second_product_to_grain()

    def when_preview_name(self):
        self.updated = NetworkApi(self.game).preview_name(line_id=1)

    def then_the_initial_name_should_omit_the_cargo(self):
        assert self.initial == schema.str('Intercity · Truck 01: Coal Mine → York')

    def and_the_new_product_should_restore_the_coal_label(self):
        assert self.updated == schema.str('Intercity · Truck 01: Coal Mine → York (Coal)')
