# From a source reading to a frame

Suppose two aircraft expose gear position through different DataRefs.
A consumer needs to know whether a value describes a switch, a command
or a physical position. Preserve that meaning and the original evidence
through each processing step.

## Define the quantity and identify its source

A **measurement** defines a quantity, representation, unit, applicability
and quality vocabulary. A **binding** names the source, such as an X-Plane
DataRef, and specifies how to interpret its values. An aircraft can
replace its source while retaining the same meaning. Pin both definitions
so a later reader can identify exactly which conversion was declared.
Use the [measurement catalog](measurement-catalogs.md) and the
[binding catalog](source-binding-catalogs.md) together to check compatibility.

## Keep the evidence behind a result

An **observation** preserves the provider's evidence, timing and status.
A **sample** records the normalized or derived result and its lineage.
For example, a source might report a fractional extension while the consumer
uses a percentage. Retaining the observation makes it possible to trace a
value of 50 percent back to a reading of 0.5. The adapter owns simulator I/O.
The model records the transformation and its inputs. A binding alone cannot
execute an algorithm. See [observations](raw-observations.md),
[samples](measurement-samples.md) and [clock domains](contracts-timing.md).

An FDAU **frame** groups observations and samples for one acquisition
instant. ARINC framing depends on a selected edition and recording format.
A frame's sequence describes the acquisition stream. It cannot determine
which recording word, bit or subframe will carry a value.

## Interpret quality before using a value

Acquisition validity and quality describe the evidence. A correctly
converted value can still be stale. The analyst must decide whether the
age and timing support the intended use. An operational finding also needs
an analysis policy, context and review. See [measurement quality](measurement-quality.md).

Canonical records provide evidence for that decision. An archive adds
recording, recovery and replay. Having a complete frame lets a reader check
its contents. Recovering a recording after interrupted storage needs a
separate archive contract. The [native recorder guide](../usage/native-fdr.md)
describes the simulator's projection and its losses.

A generic unit, clock or quality flag can support multiple future profiles.
ARINC conformance requires an edition-specific implementation and proof for
that edition. A model's successful round trip alone establishes its v1
contract behavior.

Continue to the [Python API and example](canonical-api.md) to create and
check references using the packaged corpus.
