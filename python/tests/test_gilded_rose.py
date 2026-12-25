import pytest

from gilded_rose import GildedRose, Item


def update(item):
    GildedRose([item]).update_quality()
    return item


@pytest.mark.parametrize(
    ("name", "sell_in", "quality", "expected_sell_in", "expected_quality"),
    [
        ("Elixir of the Mongoose", 2, 5, 1, 4),
        ("Elixir of the Mongoose", 0, 6, -1, 4),
        ("Elixir of the Mongoose", 2, 0, 1, 0),
        ("Aged Brie", 2, 0, 1, 1),
        ("Aged Brie", 0, 48, -1, 50),
        ("Aged Brie", 2, 50, 1, 50),
        ("Sulfuras, Hand of Ragnaros", 0, 80, 0, 80),
        ("Backstage passes to a TAFKAL80ETC concert", 11, 20, 10, 21),
        ("Backstage passes to a TAFKAL80ETC concert", 10, 20, 9, 22),
        ("Backstage passes to a TAFKAL80ETC concert", 5, 20, 4, 23),
        ("Backstage passes to a TAFKAL80ETC concert", 0, 20, -1, 0),
        ("Backstage passes to a TAFKAL80ETC concert", 5, 49, 4, 50),
        ("Conjured Mana Cake", 3, 6, 2, 4),
        ("Conjured Mana Cake", 0, 6, -1, 2),
        ("Conjured Mana Cake", -1, 10, -2, 6),
        ("Conjured Mana Cake", 3, 1, 2, 0),
        ("Mana Cake Conjured", 3, 6, 2, 5),
    ],
)
def test_update_quality_rules(name, sell_in, quality, expected_sell_in, expected_quality):
    item = update(Item(name, sell_in, quality))

    assert (item.sell_in, item.quality) == (expected_sell_in, expected_quality)


def test_update_quality_preserves_item_and_collection_identity():
    item = Item("Elixir of the Mongoose", 2, 5)
    items = [item]
    gilded_rose = GildedRose(items)

    gilded_rose.update_quality()

    assert gilded_rose.items is items
    assert gilded_rose.items[0] is item
    assert item.name == "Elixir of the Mongoose"
