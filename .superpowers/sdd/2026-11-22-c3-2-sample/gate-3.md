# Verify absent samples preserve absence

- **Child:** `C3.2`
- **Gate:** `3`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-11-22
- **Subject:** Verify absent samples preserve absence

Independent review examined `529a4e6177536c726f74220f6e1731a451a2024d` against `2078497ef3d95d718924b2e3d8a0d680bd1924ab`. The corrected technical candidate is `4b6c833653636d94129bd193f6ef12ae399f3c80` with tree `0bd3bbc52e2f078af728efe0253154fc0456cdd1`. The [verification manifest](verification.json) pins the reviewed and corrected trees, technical files, execution logs, and artifacts. The [approved implementation plan](../../../docs/superpowers/plans/2026-11-22-c3-2-measurement-sample.md) governs this evidence.

Schema and runtime tests reject values and payloads attached to an absent or failed normalization. The installed smoke rejects a forbidden value even with a freshly computed sample digest. Null reason regressions preserve the known shape constraints.
