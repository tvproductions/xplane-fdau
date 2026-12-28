# Conformance input paths in installed wheels

- **Governance:** historical
- **Status:** completed
- **Disposition:** The maintainer approved this correction to the existing C4.2 path rule on 2026-12-28. C4.3 stays selected pending CI clearance.

Approved 2026-12-28. This correction applies the [v1 corpus contract](2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md)
to the unpublished 0.1.0 kernel. It supersedes the hard-link rejection in the
[C4.2 plan](../plans/2026-12-27-c4-2-conformance-corpus.md).

Each case needs its own validated relative input path. Installers can store
distinct paths as hard links when their bytes match. The timing and frame
answers already share bytes in commit `e7cb0e7`. Linux CI run 52304223938
failed during manifest validation because the reader compared device and inode.

Track the validated POSIX input names. Keep the existing segment, containment,
symlink, junction and regular-file checks. Verify both cases run when distinct
names share storage, and reject an input name used twice. Keep all fixture
bytes, hashes and the default installation command.
