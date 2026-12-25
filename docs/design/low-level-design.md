# Low-Level Design

## RDF representation

Use the vocabulary in `python/schema.ttl` and the `GR` namespace already defined in `python/rdf_store.py`.

Each inventory position maps to a distinct resource, even when two entries have identical names and values. The resource carries:

- `gr:name` as an `xsd:string`
- `gr:sellIn` as an `xsd:integer`
- `gr:quality` as an `xsd:integer`
- `gr:itemType` as the corresponding item-category resource

Extend the schema with a Conjured item type. Keep category detection deterministic: exact names for Aged Brie, Sulfuras, and Backstage Passes; an exact `Conjured ` prefix for Conjured items; otherwise classify as normal.

## Component responsibilities

- **Schema loading:** parse the Turtle schema into the in-memory graph using a path anchored to the Python module, not the process working directory.
- **`item_to_rdf`:** create one item resource and its name, sell-in, quality, and category triples.
- **`rdf_to_item`:** copy only sell-in and quality from the graph to the corresponding existing object; never change its name.
- **`update_quality`:** iterate over the graph's item resources, read typed values, apply the category rule, and replace updated sell-in and quality values in RDF.
- **`GildedRose.update_quality`:** coordinate mapping, graph update, and synchronization while preserving the original collection and its item instances.

Use simple Python iteration over RDF graph values. The README permits a hybrid approach; SPARQL-only updates are unnecessary for this small rule set.

## Update order and boundaries

Preserve the current updater's boundary sequence:

1. Apply the category's regular daily quality change, using the item's sell-in at the start of the update for Backstage Pass thresholds.
2. Decrement sell-in unless the item is Sulfuras.
3. If the resulting sell-in is below zero, apply the after-sell-by adjustment: one additional loss for normal items, two additional losses for Conjured items, one additional gain for Aged Brie, or set Backstage Pass quality to zero.
4. Enforce the quality bounds for the item category.

This means an item starting at sell-in zero receives the after-sell-by adjustment during that update. Sulfuras remains at quality 80 and its sell-in does not change. Focused tests must explicitly cover sell-in values around zero, 10, and 5, plus quality values at zero and 50.

## Test design

1. **RDF store tests:** verify schema loading, typed triples, item-category detection, distinct resources for duplicate entries, graph updates, and synchronization to original objects.
2. **Business-rule tests:** cover ordinary and post-sell-by degradation, lower and upper quality limits, Aged Brie, Sulfuras, Backstage Pass thresholds and expiration, and Conjured prefix and degradation boundaries.
3. **Compatibility tests:** assert the collection and item identities remain unchanged and names are not modified.
4. **Approval test:** run the 30-day fixture and review any output change against the requirements.

## Failure handling

Do not silently substitute values when required RDF values are missing or malformed. Surface conversion or schema-loading failures rather than returning success-shaped results. Keep graph and item identity mapping local to the inventory update; do not identify items by name because names may repeat.

## Persistence

The graph is process-local and in memory. Do not serialize inventory to disk or create a root `data/` folder; durable storage is not specified by the requirements.
