# C4.4 built and installed artifact verification

- **Child:** `C4.4`
- **Gate:** —
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-28
- **Subject:** C4.4 built and installed artifact verification

The [approved plan](../../../docs/superpowers/plans/2026-12-28-c4-4-artifact-matrix.md)
ran on `d23593e824057f0d1a25ed22f0f7746c6f8fe90c`. The reviewed pair came from the repository's
retained offline build. The direct checkout wheel and the wheel produced from
the retained sdist matched that wheel byte for byte. Three Windows and two
Linux installations passed outside the checkout.

| Gate | Evidence |
| --- | --- |
| 1 | [Source and repository checks](gate-1.md) |
| 2 | [Archive inventory and rebuild](gate-2.md) |
| 3 | [Five installed environments](gate-3.md) |
| 4 | [Independent review](review.md) |
| 5 | [Revision and SHA-256 values](gate-5.md) |

The [candidate record](verification.json) ties the five checks to the same
technical inputs. The version stays at 0.1.0. The separate release review
still owns policy acceptance, publication authority and any later release action.
