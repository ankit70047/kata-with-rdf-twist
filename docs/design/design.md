# Gilded Rose Design

This folder documents the target design for the Gilded Rose inventory exercise. The documentation is written before implementation so the RDF processing path and compatibility boundaries are clear before code changes begin.

## Documents

- [High-Level Design](high-level-design.md): system boundaries, responsibilities, and data flow.
- [Low-Level Design](low-level-design.md): RDF vocabulary mapping, item identity, update rules, and verification.
- [Interactive Runbook](../../gilded-rose-runbook.ipynb): manually run the updater and inspect sample RDF triples.

## Source of truth

- [Gilded Rose Requirements](../../GildedRoseRequirements.md) defines item behavior and kata constraints.
- [Project README](../../README.md) defines the RDF processing requirement and lists implementation approaches.
- `python/schema.ttl` and `python/rdf_store.py` are the provided RDF scaffolding. Their TODOs describe intended integration points, not completed behavior.

## Current state versus target

The current `GildedRose.update_quality` mutates item objects directly. `RDFItemStore` has unimplemented conversion and update methods, and the schema does not yet include Conjured items. These are current gaps.

The target design performs item representation and business-rule processing in an in-memory RDF graph, then synchronizes the updated sell-in and quality values back to the original item instances. It does not add durable inventory persistence or a root `data/` folder.

Implementation must preserve the existing `Item` class, the item collection, and in-place mutation. The documents describe the intended target; they do not claim that target is already implemented.
