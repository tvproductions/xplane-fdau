---
id: ADR-0001
title: Keep canonical operations above the model packages
revision: 1
state:
decision_date:
revision_date: 2026-12-27
approved_by:
approved_revision:
approval_ref:
---

# Keep canonical operations above the model packages

Proposal for review, edition 1.

## Context

The [approved contract design](../superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#package-and-dependency-boundaries)
puts shared primitives in `contracts`. Measurements, bindings and acquisition
depend inward on those primitives. Its [export table](../superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#public-api-and-errors)
also assigns operations on concrete models from those packages to the inner
layer. Those operations need exact type checks before reading a field.
The design excludes dynamic registration and serializers supplied by callers.

## Alternatives and evidence

A disposable Python 3.12 experiment used the first definition in the C4.2
`measurement_catalog.json` fixture. It exercised serialization, hash access and
reference creation with both contracts-first and measurements-first imports.

- Direct imports inside the helper functions produced the expected data.
  They failed the existing rule against imports from contracts to measurements.
- Moving the classes inward and re-exporting them broke module ownership.
  Setting `__module__` restored the ownership assertion. Python then failed
  to locate the class source and the existing hash mock missed construction.
  All 56 focused tests still passed after the experimental imports were fixed.
- A separate module used the existing class and projection. Both boundary
  assertions and 56 focused tests passed. Source lookup and the hash mock
  worked. This experiment covered one model and three operations.

## Proposed decision

Place the public operations that span families in `xplane_fdau.canonical`.
This module depends on the four semantic packages. Each family owns its
models, validation and wire projections. The contracts package owns the
primitive encoders and reference types. Internal model construction, hashing
and parameter validation continue to use those primitives. Neither the root
initializer nor the four packages import the new module, directly or indirectly.

Use explicit exact-type dispatch and one existing projection per type.
The [C4.3 amendment](../superpowers/specs/2026-12-27-c4-3-public-api-closure-design.md)
defines the import paths, input domains and compatibility checks.

## Consequences and confirmation

Adding support for a model requires a deliberate edit to the shared module.
Importing it can load all four packages, which adds startup work for callers
who choose it. Existing primitive-only callers retain the smaller import and
their existing encoding rules. Two byte functions share a name. Examples
must qualify them when both are in scope.

Verify cold imports, direct and transitive dependencies, source ownership
and installed-wheel behavior. Exercise the full public inventory and all
five families against the existing bytes before accepting the implementation.
Revisit this choice if a new family needs to import the shared module during
construction or if two owners start maintaining different wire projections.

## Amendment history

Edition 1 proposes the dependency boundary for C4.3. The approved parent
continues to govern until the owner approves the decision and API amendment.
