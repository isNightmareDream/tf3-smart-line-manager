import vedro
from d42 import schema

from contexts.coloring import added_town_after_reordering_and_replacing
from interfaces.network import NetworkApi
from schemas.network import ExpandedPaletteSchema, InitialPaletteSchema, ReplacedPaletteSchema


class Scenario(vedro.Scenario):
    """
    Each town already has a hue.
    The game reorders the towns, replaces one and adds another.

    Expected result: Reordering preserves the palette. New towns get hues without changing the others.
    """

    subject = 'reuse the town palette'

    def given_added_town_after_reordering_and_replacing(self):
        self.hues = [0, 6, 3, 9, 1, 2, 11, 4, 7, 1, 9, 10, 5, 8]
        self.game, self.initial, self.repeated, self.center_reads, self.replaced = (
            added_town_after_reordering_and_replacing()
        )

    def when_town_palette(self):
        self.expanded = NetworkApi(self.game).town_palette()

    def then_each_town_should_receive_its_expected_hue(self):
        assert self.initial == InitialPaletteSchema % dict(enumerate(self.hues, start=10001))

    def and_reordering_should_preserve_the_palette(self):
        assert self.repeated == InitialPaletteSchema % self.initial

    def and_centers_should_be_read_only_once(self):
        assert self.center_reads == schema.int(14)

    def and_replacing_a_town_should_refresh_the_palette(self):
        assert self.replaced == ReplacedPaletteSchema % {
            **{i: self.initial[i] for i in range(10001, 10014)},
            10015: 4,
        }

    def and_adding_a_town_should_preserve_existing_hues(self):
        assert self.expanded == ExpandedPaletteSchema % {**self.replaced, 10016: 8}
