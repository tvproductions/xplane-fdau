# C3.3 completed raw and sample lineage validation

- **Child:** `C3.3`
- **Gate:** —
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-13
- **Subject:** C3.3 completed raw and sample lineage validation

Technical candidate `7392923469eb63c0af841a18b5449471bc9a5697`. Its [verification manifest](verification.json)
records the exact tree, technical inputs, and artifact hashes. The
[approved plan](../../../docs/superpowers/plans/2026-12-13-c3-3-sample-lineage-validation.md)
governs this receipt.

The public `validate_sample` and `validate_sample_closure` operations validate
exact catalogs, ordered raw lineage, and parent graphs. The four gates cover
these operations in the source tree and the installed distribution. The
version-1 wire formats retain their existing behavior.

The Windows Python 3.12.16 gate completed in 605.753 seconds and passed strict backlog audit and MkDocs, Ruff
check and format, ty, and the 985-case unittest suite. Documentation coverage
was 40.7%. Both archives passed strict metadata and exact inventory checks.
The wheel was built from the sdist and verified outside the checkout with
empty runtime requirements, the lineage and reference checks, and native
FDR smoke. The [review disposition](review.md) records the test-first fixes.

Tasks 1–3 share the `42a2075` checkpoint because mandatory tests require the
runtime module inventory to match the installed import list. Task 4
completed in `8d4d7df` after the checkpoint supplied that inventory. The first
checkpoint hook recorded an inventory failure after 409.821 seconds. Focused
Task 4 and review-fix suites passed 77 and 125 tests respectively. Hook and
hygiene evidence are retained for the work-unit sizing review.

The governing canonical contract and ROADMAP select the initial unpublished
`0.1.0`. A December 13 check found no remote Git tags, GitHub releases, or PyPI
publication. Metadata, runtime, lock metadata, and CHANGELOG agree on the
target. M0, B1.1, and C1.1–C3.3 are complete. Six children remain from C3.4
through C4.4. Acquisition, recording and replay, and native projection with
G1 belong to later bundles. There is no published contract migration. C4.4,
applicable STRICT evidence, and separate release approval govern publication.
