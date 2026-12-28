# Cognitive complexity in the FDAU analysis command

- **Governance:** historical
- **Status:** completed
- **Disposition:** Design decision for T2.1 deeper analysis following C4.4. Continues the deferred cognitive task in the approved October 25 onboarding plan.

The reviewed GZ Lite 0.31.1 consumer contract calls for an installed,
qualified engine and a ceiling of 15. The local Python 3.12.16 trial wheel
matches the released gz-mindload 0.2.0 wheel on PyPI by SHA-256. Pin this
release in the hygiene group so locked analysis works from a fresh checkout.

Run the 42 independent controls on Python 3.12 before scoring. Record the
original fixture identity and FDAU's single local expectation for the 3.14
template string. Keep the pending GZ Lite review explicit. Retain engine
identity, source digest, interpreter, file hashes, qualified names, lines and
scores. Compare every result against an independent AST inventory, folding
nested functions into their enclosing units. Use the same four source scopes
and file selection as Lizard.

Report violations above 15 as failed. Incomplete measurements and engine
errors block success while independent checks continue. Keep STRICT review
separate from command results. This change serves the unpublished 0.1.0
acceptance review and keeps the standard-library runtime and package API intact.
