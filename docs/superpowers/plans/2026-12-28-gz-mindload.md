# gz-mindload analysis implementation plan

- **Governance:** historical
- **Status:** completed
- **Disposition:** T2.1 release analysis follow-up under the approved starter onboarding plan. C4.4 stays selected for the separate review.

**Goal.** Replace the constant cognitive result with qualified local measurements.
Use the [design](../specs/2026-12-28-gz-mindload-design.md) for the pending
0.1.0 candidate. Use Python 3.12.16, uv 0.14.0 and unittest.

1. Test independent controls and the grammar adjustment in
   `tests/test_cognitive_qualification.py`. Pin the published engine only in
   `pyproject.toml` hygiene and reconcile `uv.lock`. Implement fixture checks
   in `tools/cognitive_qualification.py` with attributed GZ Lite fixtures.
   Check all 42 including malformed syntax, boundaries and discovery.
2. Replace the placeholder tests in `tests/test_quality_analysis.py`. Exercise
   the real engine, missing evidence, nested functions, discovery mismatches,
   source hashes, exit codes and independent checks. Run focused unittest
   before implementing the measurement in `tools/quality_analysis.py` and
   its caller in `tools/quality.py`. Cover the routine command boundary in
   `tests/test_quality_tool.py`. Retain the ceiling and failure evidence.
3. Update the Python policy and code-quality adapter. Review the lock diff
   and implementation independently. Run focused unittest, Ruff, ty and
   `uv run --locked --all-groups python tools/quality.py analysis --output <fresh-path>`.
   Verify the measured violations and outstanding qualification review.
   Commit the reviewed tooling with hooks enabled. Run
   `uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py`
   on the clean branch. Preserve the separate release decision.
