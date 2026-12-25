# -*- coding: utf-8 -*-

from rdf_store import RDFItemStore


class GildedRose(object):

    def __init__(self, items):
        self.items = items

    def update_quality(self):
        store = RDFItemStore()
        item_uris = [store.item_to_rdf(item, item_id) for item_id, item in enumerate(self.items)]
        store.update_quality()
        for item, item_uri in zip(self.items, item_uris, strict=True):
            store.rdf_to_item(item_uri, item)


class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)
