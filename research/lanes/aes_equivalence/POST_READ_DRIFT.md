# POST-READ DRIFT NOTICE — `aes_equivalence`

This lane's `REPORT.md` and `result.json` are read-time snapshots. During parallel work the separate AES workspace process updated `AES/src/aes/v1_audit.py` from 44,180 bytes / 967 lines to 48,913 bytes / 1,083 lines (SHA-256 `690610bf58de87f499108e98109b1c63b713f7735ffe11bff8c371125326d5cf`). Earlier `v1_audit.py:828-924` / `:895-924` / `:929-967` locators in this lane therefore describe the prior read snapshot.

Current canonical references in the v3 blueprint, `research/research-report.md`, `research/evidence-ledger.json` and `research/source-manifest.json` use `v1_audit.py:988-1083` and the current SHA. Functional findings and claim ceiling are unchanged. See also `research/gap-closure-note-v3.md`.
