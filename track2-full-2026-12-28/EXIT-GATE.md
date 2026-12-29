# EXIT-GATE — E12 軌二 v2

- overall: `TRACK2_V2_SCOPE_DELIVERED_WITH_DECLARED_RESIDUALS`
- final_status: `TRACK2_V2_DELIVERED_DOWNGRADED_EFFECTIVE_N_UNKNOWN`
- claim_ceiling: `TEST_ENV_ONLY`; declared promotion ceiling: `DESIGN_ONLY`; owner: `PENDING_OWNER`
- independent review: `ACCEPT` (blocking 0)

| MP | Status | Detail |
|---|---|---|
| MP-01 | PASS | preflight 15/15 immutable, 441/441 active, 11/11 handoff hashes; source 66 pinned |
| MP-02 | PASS | mutation 846/846; v2 shuffle pass 0.0; v1 old-gate pass 74, v2-gate rejected 74 |
| MP-03 | PASS_WITH_TYPED_DEFERRAL | continuation batches 2; items 47; deferrals 4; unprocessed cells 0 |
| MP-04 | PASS | CLI E2E item_identical=True gate_output_identical=True |
| MP-05 | DOWNGRADED_UNKNOWN_EFFECTIVE_N | 47 effective raw FINAL_PASS items; 74 intake threshold not reached; effective_n 42 |
| MP-06 | PASS_WITH_RESIDUAL | mutation kill 1.0; diversity raw 47, effective_n 42, max share 0.0851 |
| MP-07 | PASS_DISPOSITION_PENDING_SECOND_SEAT | 4 G4 dispositions; candidate anchors 5; all DESIGN_ONLY, no dual promotion |
| MP-08 | PASS | applicable 35; pass 35; fail 0; not_run 0 |
| MP-09 | PASS_SAME_SESSION_FRESH_CONTEXT_LIMITED | fresh-context review verdict=ACCEPT, blocking=0, provenance=SAME_SESSION_FRESH_CONTEXT_SUBAGENT, external_independent=False; external-independent limitation recorded as R-T2V2-12 |
| MP-10 | PASS_BY_SEAL_MANIFEST_AND_RECEIPT | seal/SEAL-MANIFEST.json + seal/SEAL-RECEIPT.json (outside manifest); restore rerun seal/RESTORE-RERUN.json; shared receipt append seal/SHARED-RECEIPT-ACCOUNT-APPEND.json |
