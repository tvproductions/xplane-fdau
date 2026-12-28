---
id: ADR-0001
title: Keep canonical operations above the model packages
revision: 2
state: Current
decision_date: 2026-12-27
revision_date: 2026-12-27
approved_by: Jeff / tvproductions
approved_revision: 1
approval_ref: docs/reviews/2026-12-27-c4-3-api-approval.md
---

# Keep canonical operations above the model packages

## Decision

**The module that needs to recognize models from several packages depends
on those packages.** Put that responsibility in `xplane_fdau.canonical`.
Keep each concrete type and its wire projection with the family that owns it.
Keep primitive encoding, identity and reference types in `contracts`.

```text
canonical   -> contracts, measurements, bindings, acquisition
acquisition -> contracts, measurements, bindings
bindings    -> contracts, measurement reference types
measurements -> contracts
```

The arrows show permitted imports. The package root and all four lower
packages stay independent of `canonical`, including through re-exports.
Construction, validation and hashing can therefore run without loading
the module that coordinates operations across families.

## Why the boundary matters

The [contract design](../superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#package-and-dependency-boundaries)
assigns primitives to the innermost package. Its original export table also
puts cross-family helpers there. A helper that must recognize a concrete
measurement definition before accessing a field needs that class object.
Importing it from `contracts` would reverse the dependency on the primitives
the measurement itself uses. Moving the import inside a function delays the
same dependency.

This constraint applies to any operation that needs types owned by several
families. Putting that knowledge in the outer module gives each model one
owner and lets the primitive encoder stay independent of its consumers.
Explicit exact-type dispatch reuses the existing projections without a
registration step or a caller-selected serializer.

## Alternatives considered

- **Keep dispatch in contracts and import the models there.** This preserves
  the original import paths. A function-local import in the measurement
  experiment failed the repository's inward dependency check.
- **Move model definitions into contracts and re-export them.** That keeps
  imports inward but transfers family-specific construction and projection
  logic into the common package. In the experiment, rewriting `__module__`
  satisfied the ownership assertion while source inspection failed and a
  hash mock stopped observing construction. The focused tests still passed.
- **Let families register their serializers.** Registration would let the
  inner package dispatch without importing the families. Import order would
  determine which models work, and mutable selection would undermine the
  requirement to reject foreign objects before invoking their code.

The experiment recorded in [edition 1](./ADR-0001-001-canonical-operations.md#alternatives-and-evidence)
covered a single measurement definition. Its separate module reused the
original model and projection and preserved source lookup and the hash check.
Startup cost across all families remains unmeasured.

## Consequences

A new model stays with its family. Supporting it across families also
requires an explicit dispatch change. The outer module can load all four
packages at import time. Primitive-only callers retain their existing import
cost and encoding behavior. Callers have two byte encoders with different
input ranges, so examples using both need qualified names.

Reconsider the boundary if a family needs the outer module to construct its
own values, or if two modules start maintaining competing projections for
the same model. The [C4.3 specification](../superpowers/specs/2026-12-27-c4-3-public-api-closure-design.md)
owns the import inventory, accepted inputs, compatibility rules and evidence
for the [C4.3 gates](../superpowers/specs/2026-12-27-c4-3-public-api-closure-design.md#acceptance-evidence-for-the-four-backlog-gates).

## Amendment history

- 2026-12-27 · [Edition 1](./ADR-0001-001-canonical-operations.md) established this decision.
  The [approval record](../reviews/2026-12-27-c4-3-api-approval.md) identifies the
  reviewed content and the owner's reply.
- 2026-12-27 · Edition 2 is an editorial clarification. It makes the dependency
  direction and the cost of the alternatives explicit and refers verification
  to the design. Edition 1 remains the approved text.
