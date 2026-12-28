# C4.3 independent review and corrections

- **Child:** `C4.3`
- **Gate:** —
- **Kind:** review
- **Result:** accepted
- **Date:** 2026-12-27
- **Subject:** C4.3 independent review and corrections

The independent reviewer examined `537723098504c583eca911fd71cb65d0ae45f6f9..8662af70407ab8eae1ef685d2b6b18aaac35d6dd` against the [approved plan](../../../docs/superpowers/plans/2026-12-27-c4-3-public-api-closure.md), amendment and gates. The reviewer ran 29 focused tests and recommended corrections. The implementing agent committed the regression controls at `c9f556bc5034e061b75ab6b57e8807f5eaa3b952` and verified the resolutions on `4994287bc2698bb0cd7ba2e867b604b549933d0a`.

| Finding | Resolution |
| --- | --- |
| A substring comparison accepted empty definition bytes. | Compared the first entry of each pinned catalog in full, including the LF, against independently serialized fixture fields. The definition-only missing-LF control reproduced the defect and passed after correction. |
| Installed smoke preloads contracts before the outer API. | Launched five isolated processes against the validated wheel. Each starts with a different public module and then exercises every helper with package origin checks. |
| Signature checks compared annotation names only. | Compared the resolved input and return types, including the three model unions. |
| The package graph permits wider binding imports than the ADR describes. | Checked the existing measurement model imports and enumerated the private validation and wire helpers shared before C4.3. Three negative controls now reject additional helper, package and module imports. See [gate 4](gate-4.md). |

The executor accepts the review after regression checks and installed verification. C4.4 owns the separate release artifact matrix and independent release review.

The first full run stopped before building artifacts. The active amendment lacked the precise acceptance heading required by the governance check. The import fixture omitted new modules, so twelve controls exited before the analyzer could report a broken contract. The correction at `4994287bc2698bb0cd7ba2e867b604b549933d0a` aligns the heading and ADR link, creates every named module and tests the 22 explicitly forbidden pairs both directly and through a bridge. Both previously failing tests passed in isolation. The complete offline run then passed.
