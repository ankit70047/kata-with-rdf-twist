import pytest
from rdflib import Literal
from rdflib.namespace import RDF, XSD

from gilded_rose import Item
from rdf_store import GR, RDFItemStore


@pytest.mark.parametrize(
    ("name", "expected_type"),
    [
        ("Aged Brie", GR.AgedBrie),
        ("Sulfuras, Hand of Ragnaros", GR.Sulfuras),
        ("Backstage passes to a TAFKAL80ETC concert", GR.BackstagePass),
        ("Conjured Mana Cake", GR.ConjuredItem),
        ("Unusual Conjured item", GR.NormalItem),
    ],
)
def test_item_to_rdf_maps_item_fields_and_category(name, expected_type):
    store = RDFItemStore()
    item = Item(name, 4, 17)

    item_uri = store.item_to_rdf(item, 0)

    assert (item_uri, RDF.type, GR.Item) in store.graph
    assert store.graph.value(item_uri, GR.name) == Literal(name, datatype=XSD.string)
    assert store.graph.value(item_uri, GR.sellIn) == Literal(4, datatype=XSD.integer)
    assert store.graph.value(item_uri, GR.quality) == Literal(17, datatype=XSD.integer)
    assert store.graph.value(item_uri, GR.itemType) == expected_type


def test_same_named_items_get_distinct_rdf_resources():
    store = RDFItemStore()
    first = store.item_to_rdf(Item("Elixir of the Mongoose", 5, 7), 0)
    second = store.item_to_rdf(Item("Elixir of the Mongoose", 5, 7), 1)

    assert first != second
    assert len(list(store.graph.subjects(RDF.type, GR.Item))) == 2


def test_rdf_to_item_synchronizes_values_without_changing_name():
    store = RDFItemStore()
    item = Item("Original name", 5, 8)
    item_uri = store.item_to_rdf(item, 0)
    store.graph.set((item_uri, GR.sellIn, Literal(3, datatype=XSD.integer)))
    store.graph.set((item_uri, GR.quality, Literal(6, datatype=XSD.integer)))

    store.rdf_to_item(item_uri, item)

    assert (item.name, item.sell_in, item.quality) == ("Original name", 3, 6)


def test_update_quality_changes_rdf_values():
    store = RDFItemStore()
    item_uri = store.item_to_rdf(Item("Elixir of the Mongoose", 2, 5), 0)

    store.update_quality()

    assert store.graph.value(item_uri, GR.sellIn) == Literal(1, datatype=XSD.integer)
    assert store.graph.value(item_uri, GR.quality) == Literal(4, datatype=XSD.integer)


def test_missing_rdf_values_raise_instead_of_silently_defaulting():
    store = RDFItemStore()
    item = Item("Elixir of the Mongoose", 2, 5)
    item_uri = store.item_to_rdf(item, 0)
    store.graph.remove((item_uri, GR.quality, None))

    with pytest.raises(ValueError, match="missing RDF value"):
        store.rdf_to_item(item_uri, item)


def test_unsupported_rdf_item_type_raises_instead_of_using_normal_rules():
    store = RDFItemStore()
    item_uri = store.item_to_rdf(Item("Elixir of the Mongoose", 2, 5), 0)
    store.graph.set((item_uri, GR.itemType, GR.UnknownItemType))

    with pytest.raises(ValueError, match="unsupported RDF item type"):
        store.update_quality()
