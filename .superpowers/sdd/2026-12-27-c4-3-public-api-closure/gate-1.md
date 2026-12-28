# Root package remains version-only; semantic packages expose exact owned names

- **Child:** `C4.3`
- **Gate:** `1`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-27
- **Subject:** Root package remains version-only; semantic packages expose exact owned names

The package root exports the version alone. The executable inventory checks each owner and package re-export. The four package totals are 36, 19, 18 and 27. The outer module exports `definition_ref`, `record_ref`, `compute_content_hash`, `canonical_bytes`. Tests compare resolved annotations, reference fields, seven stored hashes and the bytes of all 46 models.

Outside the checkout a clean Python environment installed only the retained validated wheel. Standalone smoke and five isolated first imports passed. Each run checked module origins, inventory, two encoder paths, five full documents, both definition entries and three record references. All seven digests matched the source processes. See [verification](verification.json).

The [verification record](verification.json) covers `4994287bc2698bb0cd7ba2e867b604b549933d0a`.

The wheel also passed all eight operations and model tests. The test modules, goldens and schema test dependencies were supplied as external inputs. The interpreter resolved every loaded xplane_fdau module under the environment prefix.
