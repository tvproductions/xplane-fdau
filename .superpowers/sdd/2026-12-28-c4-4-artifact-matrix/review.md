# C4.4 independent source and installed artifact review

- **Child:** `C4.4`
- **Gate:** —
- **Kind:** review
- **Result:** accepted
- **Date:** 2026-12-28
- **Subject:** C4.4 independent source and installed artifact review

The independent artifact reviewer accepted `d23593e824057f0d1a25ed22f0f7746c6f8fe90c` at
tree `112f9e227f7b5b7947221b54e8f80a660fae69d9`. The comparison base was `dbf1385f4c81c37976628c48628ff69ef78b3820`.
The reviewer examined the underlying version-one contract kernel, the packaging
tools and the evidence for the first release. The branch changed two planning
files relative to the base. See the [verification record](verification.json).

## Source review

The reviewer read the C1.1–C4.3 verification history, resource validators,
smoke checks and Linux install workflow. The source probe checked module
boundaries, corpus mirrors, manifest inputs and runtime metadata. It exercised
each ordered case and checked that a mixed-case runtime dependency failed both
metadata validators. The hard-link regression protects distinct POSIX names,
and the existing negative control rejects repeated inputs.

The reviewer recommended checking actual environment origins as well as checkout
exclusion. Each isolated interpreter compared its installed inventory and bytes
to its own wheel. It also checked the command and manifest origins and validated
the rewritten native fixture through the installed console command.

## Artifact review

The reviewer independently hashed all three wheels, the retained sdist, its
validation copies and the pinned backend wheel. The reviewer checked archive
inventories, matched the Git inputs and used each retained interpreter with
`-I -B` to verify origins, installed bytes and all 64 ordered results. The
five smoke results and CLI receipts were reviewed. The complete source suite
and offline hygiene counts came from the executor's transcript.

The rebuilt wheel used the verified local backend wheelhouse command in
[verification.json](verification.json) after the offline resolver could not
locate the pinned backend in its cache. The reviewer reconciled this difference
and accepted the final results. No unresolved issue blocks C4.4.
