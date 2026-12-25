"""RDF-backed inventory storage and update rules for Gilded Rose."""

from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

GR = Namespace("http://example.org/gilded-rose#")


class RDFItemStore:
    """Represent inventory as RDF and apply the Gilded Rose update rules."""

    def __init__(self):
        """Create an in-memory graph and load the inventory schema."""
        self.graph = Graph()
        self.graph.bind("gr", GR)
        self._load_schema()

    def _load_schema(self):
        """Load the Turtle schema located beside this module."""
        schema_path = Path(__file__).with_name("schema.ttl")
        self.graph.parse(schema_path, format="turtle")

    def item_to_rdf(self, item, item_id: int) -> URIRef:
        """Add one inventory entry to the graph using its collection position as identity."""
        item_uri = URIRef(f"{GR}item/{item_id}")
        self.graph.remove((item_uri, None, None))
        self.graph.add((item_uri, RDF.type, GR.Item))
        self.graph.add((item_uri, GR.name, Literal(item.name, datatype=XSD.string)))
        self.graph.add((item_uri, GR.sellIn, Literal(item.sell_in, datatype=XSD.integer)))
        self.graph.add((item_uri, GR.quality, Literal(item.quality, datatype=XSD.integer)))
        self.graph.add((item_uri, GR.itemType, self._determine_item_type(item.name)))
        return item_uri

    def rdf_to_item(self, item_uri: URIRef, item):
        """Synchronize sell-in and quality from RDF without replacing the item."""
        item.sell_in = self._integer_value(item_uri, GR.sellIn)
        item.quality = self._integer_value(item_uri, GR.quality)

    def update_quality(self):
        """Apply one daily update to every item represented in the graph."""
        item_uris = list(self.graph.subjects(RDF.type, GR.Item))
        for item_uri in item_uris:
            item_type = self.graph.value(item_uri, GR.itemType)
            if item_type is None:
                raise ValueError(f"Item {item_uri} is missing its RDF item type")

            sell_in = self._integer_value(item_uri, GR.sellIn)
            quality = self._integer_value(item_uri, GR.quality)

            if item_type == GR.Sulfuras:
                continue

            next_sell_in = sell_in - 1
            if item_type == GR.AgedBrie:
                quality = min(50, quality + 1)
                if next_sell_in < 0:
                    quality = min(50, quality + 1)
            elif item_type == GR.BackstagePass:
                if next_sell_in < 0:
                    quality = 0
                else:
                    quality = min(50, quality + 1)
                    if sell_in <= 10:
                        quality = min(50, quality + 1)
                    if sell_in <= 5:
                        quality = min(50, quality + 1)
            elif item_type in (GR.NormalItem, GR.ConjuredItem):
                degradation = 2 if item_type == GR.ConjuredItem else 1
                quality = max(0, quality - degradation)
                if next_sell_in < 0:
                    quality = max(0, quality - degradation)
            else:
                raise ValueError(f"Item {item_uri} has unsupported RDF item type {item_type}")

            self.graph.set((item_uri, GR.sellIn, Literal(next_sell_in, datatype=XSD.integer)))
            self.graph.set((item_uri, GR.quality, Literal(quality, datatype=XSD.integer)))

    def _integer_value(self, item_uri: URIRef, predicate: URIRef) -> int:
        value = self.graph.value(item_uri, predicate)
        if value is None:
            raise ValueError(f"Item {item_uri} is missing RDF value for {predicate}")
        return int(value)

    def _determine_item_type(self, name: str) -> URIRef:
        """Map an item name to its Gilded Rose category."""
        if name == "Aged Brie":
            return GR.AgedBrie
        if name == "Sulfuras, Hand of Ragnaros":
            return GR.Sulfuras
        if name == "Backstage passes to a TAFKAL80ETC concert":
            return GR.BackstagePass
        if name.startswith("Conjured "):
            return GR.ConjuredItem
        return GR.NormalItem
