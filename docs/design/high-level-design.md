# High-Level Design

## Purpose and scope

The system updates a small inventory according to [Gilded Rose Requirements](../../GildedRoseRequirements.md). The project README adds the constraint that item representation and update processing use RDF. This design retains the existing Python-facing API while routing inventory updates through the provided RDF store.

## Architecture

```text
Caller
  |
  v
GildedRose(items)
  |
  | map existing item entries to distinct RDF resources
  v
RDFItemStore + in-memory RDF graph
  |
  | apply item-category rules to RDF values
  v
Updated RDF graph
  |
  | synchronize sell-in and quality in place
  v
Original item instances and collection
```

### Responsibilities

- **`GildedRose`** remains the entry point and preserves the existing item collection and object identities.
- **`RDFItemStore`** loads the ontology, maps inventory entries to RDF resources, applies the update rules using graph-backed values, and synchronizes results to the original objects.
- **`schema.ttl`** describes the shared item vocabulary and supported item categories, including Conjured items.
- **Tests** verify each business rule, RDF mapping and identity, synchronization behavior, and the approval fixture.

## Processing flow

1. Receive the existing inventory collection without replacing it.
2. Represent each item as a distinct RDF resource with name, sell-in, quality, and category.
3. Apply the rule for each category using RDF-backed values.
4. Synchronize sell-in and quality back to each corresponding original item instance.
5. Return through the existing API with the same collection and object instances.

The graph is in memory; no inventory file or external database is introduced. Python item objects remain the compatibility boundary required by the kata, while the graph is the representation used for update processing.

## Item categories and behavior

- **Normal items:** lose one quality point per update, and degrade twice as fast after sell-by.
- **Aged Brie:** gains quality over time, including the post-sell-by increase, up to 50.
- **Sulfuras:** remains at quality 80; neither quality nor sell-in changes.
- **Backstage passes:** gain quality as the event approaches, with the specified 10-day and 5-day thresholds; quality becomes zero after the event.
- **Conjured items:** names beginning with the exact `Conjured ` prefix lose quality twice as fast as normal items, including after sell-by, and never fall below zero.

All existing item behavior and sell-in boundary semantics must be covered by focused tests. The low-level design describes the update order used to preserve those boundaries.

## Current implementation gaps

The current updater applies rules directly to Python item fields. The RDF store's schema loading, conversion, category detection, graph updates, and synchronization are TODOs. The current schema also lacks the Conjured category. These gaps must be closed before this target architecture is complete.

## Explicitly out of scope

- Durable inventory persistence, a root `data/` directory, and external storage services.
- Changes to the `Item` class or replacement of the existing item collection.
- Replacing this kata with a general-purpose data pipeline.
