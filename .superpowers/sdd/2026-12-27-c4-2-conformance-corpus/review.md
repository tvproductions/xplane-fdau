# C4.2 independent corpus review and resolution

- **Child:** `C4.2`
- **Gate:** —
- **Kind:** review
- **Result:** accepted
- **Date:** 2026-12-27
- **Subject:** C4.2 independent corpus review and resolution

A fresh read-only reviewer examined the changes from `42d6e77f89bc4625eba9173cb44d925c6f4bd83c` through the C4.2 implementation at `41660deb8536d4a2ae2328887dc27ff5ba4872f7` against the [approved plan](../../../docs/superpowers/plans/2026-12-27-c4-2-conformance-corpus.md), design and four gates. The review ran as the implementation receipt advanced to `58e3ba0fdbaaa8125dc5c073ef382578919b20d7`. The intervening commit changed tracking documents only.

The independent review requested changes and found zero critical issues. The reviewer ran 14 focused tests, inspected the archive checks and confirmed all 15 family and disposition combinations, six error classes, numeric and sample digests, 16 contextual outcomes, timing precedence and 65 identical paths per tree.

| Finding | Resolution on `b066a1b91` |
| --- | --- |
| Important. A decomposed or surrogate key could erase the report. | Both duplicate-key probes raised CanonicalJSONError during report encoding. `test_unencodable_pointer_preserves_following_results` now requires all ordered results, exit 1, the containing object's valid pointer and escaped diagnostic. Matching still compares the original pointer exactly. |
| Important. A Windows junction could mask missing wheel data. | The inventory accepted a simulated junction. `test_rejects_corpus_junction_before_import` now checks the portable guard and an actual Windows junction. The resolved resource must match the installed package prefix and reside outside the checkout. |
| Result mutation checks were missing. | `test_result_document_mutations` tests missing, duplicate, reordered, extra, unknown and mixed cases and fields. The independent checks also exercise real process output. |

All eight focused runner and installed tests passed after the corrections, including both bad keys, a subsequent passing case, fresh processes and the Windows link control. The approved direct workflow assigns corrections to the implementer in one test-first pass. The implementing agent accepts the independent review record with all findings resolved. The full gate and isolated installed checks are required for acceptance.
