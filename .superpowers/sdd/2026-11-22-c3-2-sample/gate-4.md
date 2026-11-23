# Verify schema parity and canonical sample hashing

- **Child:** `C3.2`
- **Gate:** `4`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-11-22
- **Subject:** Verify schema parity and canonical sample hashing

Independent review examined `529a4e6177536c726f74220f6e1731a451a2024d` against `2078497ef3d95d718924b2e3d8a0d680bd1924ab`. The corrected technical candidate is `4b6c833653636d94129bd193f6ef12ae399f3c80` with tree `0bd3bbc52e2f078af728efe0253154fc0456cdd1`. The [verification manifest](verification.json) pins the reviewed and corrected trees, technical files, execution logs, and artifacts. The [approved implementation plan](../../../docs/superpowers/plans/2026-11-22-c3-2-measurement-sample.md) governs this evidence.

The normative resource and documentation mirror are byte-identical. Schema and loader tests cover shared definitions, exact embedded raw shape, independent canonical bytes and digest, and both sample and inline-observation hashes. The external install verifies the same schema bytes.
