# Agent Instructions

## Guiding principles

- Keep code as simple as possible. Make the smallest change that fully solves the problem.
- Prefer clear, direct code over cleverness, unnecessary abstractions, speculative generalization, or premature optimization.
- Follow existing project structure, naming, formatting, and patterns. Avoid unrelated refactors.
- Preserve existing behavior and public interfaces unless the requested change requires otherwise.
- Validate assumptions against the code and tests; do not silently ignore errors or invent successful fallbacks.

## Python standards

- Follow PEP 8 and the formatting and lint settings in `pyproject.toml` (120-character configured line length).
- Use descriptive names, focused functions, and appropriate type hints for public interfaces and non-obvious data structures.
- Add concise docstrings to public modules, classes, and functions when they clarify purpose, inputs, outputs, or important behavior. Avoid redundant comments.
- Keep dependencies minimal. Declare dependencies in `pyproject.toml` and use the project's `uv` environment rather than ad hoc package installation.
- Keep modules cohesive: separate domain behavior from file, network, and other external I/O when that separation makes the code clearer.
- Handle invalid input and operational failures explicitly. Do not swallow exceptions or log secrets and sensitive data.

## Project-specific constraints

- Python source and tests live under `python/`; follow the existing layout unless the task calls for a deliberate structural change.
- Use `pytest python/tests/` to run the Python test suite.
- This is a Gilded Rose kata: do not modify the `Item` class or the `Items` property unless explicitly authorized by the task.
- The README requires inventory processing and storage to use RDF. Preserve that constraint when changing inventory behavior or storage; do not introduce a parallel non-RDF data path.
- Prefer tests that protect observable behavior and edge cases over tests coupled to implementation details. Keep tests deterministic and independent of external services.
- Read the [design documentation](docs/design/design.md) before changing inventory architecture or RDF processing. It links to the high-level and low-level designs and distinguishes target behavior from current implementation gaps.

## Data engineering practices

Apply these practices when a task involves data pipelines, ingestion, transformation, or storage:

- Define and validate schemas at system boundaries; handle missing, malformed, and unexpected data explicitly.
- Make retries and reruns safe where possible through idempotent writes, stable keys, and clear checkpoint or transaction boundaries.
- Preserve data lineage and make pipeline inputs, outputs, and assumptions discoverable.
- Include actionable logging and metrics for pipeline progress and failures without exposing sensitive data.
- Make data quality expectations testable, including relevant null, range, uniqueness, and referential-integrity rules.
- Use configuration for environment-specific settings; keep credentials and sensitive values in approved secret stores, never in source control.
- Consider privacy, access control, retention, and the cost of processing and storing data.

## Verification

- Add or update focused tests for behavior introduced or fixed, including meaningful boundary cases.
- Run the narrowest relevant tests first, then the broader applicable suite when practical.
- Report the exact checks run and any that could not be run; do not claim unverified results.
- Update directly related documentation when behavior, setup, or supported workflows change.
