# Conformance input path correction

- **Governance:** historical
- **Status:** completed
- **Disposition:** The C4.2 reader correction passed 27 focused tests and the Linux installed-wheel smoke check on 2026-12-28. Both canonical inputs shared one inode and all 64 cases passed. C4.4 requires separate selection.

Apply the [approved rule](../specs/2026-12-28-conformance-input-paths-design.md)
in one local commit, `fix: validate conformance inputs by manifest path`.

1. In `tests/test_conformance_manifest.py`, replace the hard-link rejection
   with two distinct canonical inputs sharing a file. Check both case IDs.
   Retain repeated-path rejection. Reproduce the duplicate-input error with
   `uv run --locked python -m unittest tests.test_conformance_manifest`.
2. In `src/xplane_fdau/conformance/_manifest.py`, track validated input names
   in a string set. Run `uv run --locked python -m unittest discover -s tests -t . -p "test_conformance*.py"`.
3. Review the diff. Run `uv run --locked --all-groups python tools/quality.py check`
   and `uv build --offline --no-sources --wheel`. On Linux, use uv 0.14.0,
   Python 3.12.16 and the default install mode. From outside the checkout run
   `python tools/installed_smoke.py 0.1.0` with absolute interpreter and
   script paths. Confirm the two hard-linked inputs and all 64 results.
