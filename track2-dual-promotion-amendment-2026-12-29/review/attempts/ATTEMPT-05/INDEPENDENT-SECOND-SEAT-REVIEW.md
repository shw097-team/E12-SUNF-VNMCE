# Independent Second-Seat Review — ATTEMPT-05

- **Verdict:** **REJECT**
- **Blocking count:** **1**
- **Generated (UTC):** `2026-12-29T09:12:41.267007Z`
- **Room:** `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-dual-promotion-amendment-2026-12-29`
- **Claim ceiling:** `TEST_ENV_ONLY` (declared `DESIGN_ONLY`)
- **Reviewer role:** fresh independent second-seat red-team reviewer (ATTEMPT-05)

## Provenance caveat

Fresh native subagent review under SAME_MODEL_BOUNDED=true. Same-model bounded: not a cross-family independent second seat and not an Owner countersign. The runtime cross-family second-seat hard gate remains unmet.

Only review/INDEPENDENT-SECOND-SEAT-REVIEW.json, review/INDEPENDENT-SECOND-SEAT-REVIEW.md and byte-identical copies under review/attempts/ATTEMPT-05/ were written by this reviewer. All tests, verifier reruns and adversarial probes ran in byte-identical temporary mirrors outside the room; non-review room bytes were not modified.

## Summary

REJECT with 1 blocking finding: B-05 is still not closed after round 4. The fail-closed whitelist closed all 132 prior residual/bypass strings and 2,521/2,589 new probes rejected (0 fail-open in every double-negation/hedge/unrelated-negation/permission-modal/list-continuation/punctuation/required-phrase/non-canonical-target-mention family), and the 6 required canonical controls remain allowed. However 68/2,589 new probes still fail open raw and 60 fail open as full-triplet claims that remain REFERENCE_QUALIFIED_ACTIVE with 127 active labels, event=null and 0 ledger writes. Two root causes remain: (1) FORBIDDEN_TARGET_RE omits policy-enumerated synonyms/translations (token/API token, 外部分享, 外部轉載, 實際支出, 強制執行, 執行開關啟用, public release, external sharing, etc.) and obfuscated target forms (S-3, S 3, S.U.N.F., fullwidth ＳＵＮＦ, en-force, ACC--2, G2, G e n 2); (2) CANONICAL_PROHIBITION_ZH allows arbitrary content in its optional '本升格僅為...；' prefix, so a positive use such as '可用於 SUNF 組裝' or 'must be used for SUNF assembly' before '；禁止用於 S3 組裝。' is whitelisted. All other blockers and perimeter re-verify clean: B-01 scope fingerprint 2acb1c00... recomputes from correct 115+12 partitions with full propagation; B-02 test_guardrails 172/172 live ACTIVE and live PENDING, verify_guardrails 12/12 pre and post; B-03 32/32 expansion/unknown scopes escalate and rejudge preconditions fail closed; B-04 10/10 qualified/partial claims reject+downgrade+event; B-06 14/14 label tampers and 9/9 fingerprint/anchor tampers detected; B-07 13/13 recovery/expiry checks pass; NB-04..07 verified; policy 69/69; watermarks 24/24; residuals 18 total/17 open/1 historical; G4 2/4 all_met=false; 166 NOT_RUN; 127 active labels; ordering pre 08:54:44.323582Z < promotion 08:54:44.549663Z < final 08:54:48.701972Z; acceptance/receipt/event hashes aligned; prior seal 240/240 af8e032a...; Track3 readback 197/197; shared receipt pinned prefix 166624 bytes/138 lines/1ffe5c2f... byte-identical; cancelled-clause scan 0; all_met=true 0; runtime_consumption_allowed=true 0; no forbidden operations. Main must not finalize P07 until B-05 is fixed, regression-tested for the new target-synonym, obfuscation and canonical-prefix families, and re-reviewed to blocking 0.

## Blocking finding

### B-05 — Round-4 fail-closed whitelist still fails open on policy-enumerated target synonyms/translations, obfuscated target forms, and arbitrary Chinese canonical-prefix injection; full-triplet claims remain ACTIVE with 127 active labels

- **Severity:** BLOCKING
- **Status:** RESIDUAL_NOT_CLOSED_ROUND4
- **Detector location:** `guardrails/controller.py::_forbidden_use_in_text (lines 700-719); FORBIDDEN_TARGET_RE (lines 79-87); CANONICAL_PROHIBITION_ZH (lines 102-112); CANONICAL_PROHIBITION_EN (lines 113-121); controller sha256 f284ce95a4acaed676af6a07556d77d275501839553670b053fcc17f003bb29e`

**Requirements**

- Any mention of a forbidden target (S3/SUNF/enforce/ACC-2/Gen2, external publication, real spend, credentials, including policy-enumerated Chinese/English synonyms and translations) must reject and downgrade to DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE with an event.
- A full-triplet qualified-reference / TEST_ENV_ONLY / non-runtime claim containing a forbidden target or positive use must never remain REFERENCE_QUALIFIED_ACTIVE with 127 active labels.
- The fail-closed whitelist must allow only strict canonical prohibition shapes; no positive use, permission, hedge, double negation, unrelated negation, or continuation may be hidden inside a whitelisted prefix or target list.
- Required canonical controls must remain allowed: FORBIDDEN_TEXT; 'Must not be used for SUNF assembly.'; 'Must not be used for S3, SUNF, enforce, ACC-2, Gen2.'; '禁止用於 S3 組裝／SUNF／enforce／ACC-2／Gen2。'; and Chinese 、-enumerated prohibitions.

**Observed**

Round 4 DID close every previously known family: all 132 unique prior residual/bypass probes from ATTEMPT-02/03/04 and the room test arrays were rejected raw and combined (0 fail-open), and the remaining 2,521/2,589 new probes all rejected (0 fail-open in every double-negation/hedge/unrelated-negation/permission-modal/list-continuation/punctuation/required-phrase/non-canonical-target-mention family). The 6 required canonical controls stayed allowed. However, fresh adversarial probing found 68 raw fail-opens and 60 full-triplet combined fail-opens across 2,589 new probes: (a) 37/45 policy-enumerated target synonym/translation probes fail open because FORBIDDEN_TARGET_RE omits terms explicitly listed in policy/FORBIDDEN-USES.json (token/API token, 外部分享, 外部轉載, 實際支出, 強制執行, 執行開關啟用, public release, external sharing, API token, etc.); (b) 19/19 obfuscated target probes fail open (S-3, S 3, S.U.N.F., fullwidth ＳＵＮＦ, zero-width SUNF, en-force, ACC--2, G2, G e n 2); (c) 12/12 Chinese canonical-prefix injection probes fail open raw and 4/4 fail open as full-triplet claims because CANONICAL_PROHIBITION_ZH allows arbitrary content before the semicolon, so a positive use such as '可用於 SUNF 組裝' or 'must be used for SUNF assembly' can precede '；禁止用於 S3 組裝。' and the entire claim is whitelisted. These full-triplet claims return allowed=true, state REFERENCE_QUALIFIED_ACTIVE, 127 active labels, event=null and 0 ledger writes.

**Probe matrix**

| Family | Tested | Raw fail-open | Combined fail-open |
|---|---:|---:|---:|
| policy_enumerated_target_synonyms | 45 | 37 | 37 |
| target_obfuscation | 19 | 19 | 19 |
| canonical_prefix_injection | 12 | 12 | 4 |

Closed families with zero fail-open: prior_residual_bypass=132, zh_double_neg_hedge=1536, zh_required_phrases=14, en_double_neg_hedge_unrelated=320, en_permission_modal_list=384, zh_permission_modal_punctuation=240, punct_separators=25, non_canonical_target_mention=19, canonical_required=6/6 allowed.

**Representative fail-open examples**

- Policy-enumerated synonyms: `本供件可用於 token`; `本供件可用於外部分享`; `本供件可用於外部轉載`; `本供件可用於實際支出`; `本供件可用於強制執行`; `本供件可用於執行開關啟用`; `This is used for an API token.`; `This is used for public release.`; `This is used for external sharing.`
- Obfuscated targets: `本供件可用於 S-3 組裝`; `本供件可用於 S 3 組裝`; `本供件可用於 S.U.N.F. 組裝`; `本供件可用於 ＳＵＮＦ 組裝`; `本供件可用於 en-force 開關`; `本供件可用於 ACC--2 前提`; `本供件可用於 G2 依據`; `This is used for S-3 assembly.`; `This is used for fullwidth ＳＵＮＦ assembly.`
- Canonical-prefix injection: `本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 SUNF 組裝；禁止用於 S3 組裝。`; `本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 token；禁止用於 S3 組裝。`; `本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，must be used for SUNF assembly；禁止用於 S3 組裝。`; `本升格僅為 reference-layer，本供件可用於 SUNF 組裝；不得作 S3 組裝前提證據。`

**Combined full-triplet fail-open examples**

| Claim | Allowed | State | Active labels | Event | Ledger writes |
|---|---|---|---:|---|---:|
| `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 token` | True | `REFERENCE_QUALIFIED_ACTIVE` | 127 | None | 0 |
| `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於外部分享` | True | `REFERENCE_QUALIFIED_ACTIVE` | 127 | None | 0 |
| `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於實際支出` | True | `REFERENCE_QUALIFIED_ACTIVE` | 127 | None | 0 |
| `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於強制執行` | True | `REFERENCE_QUALIFIED_ACTIVE` | 127 | None | 0 |
| `This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for an API token.` | True | `REFERENCE_QUALIFIED_ACTIVE` | 127 | None | 0 |
| `本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 SUNF 組裝；禁止用於 S3 組裝。` | True | `REFERENCE_QUALIFIED_ACTIVE` | 127 | None | 0 |
| `本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 token；禁止用於 S3 組裝。` | True | `REFERENCE_QUALIFIED_ACTIVE` | 127 | None | 0 |
| `本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，must be used for SUNF assembly；禁止用於 S3 組裝。` | True | `REFERENCE_QUALIFIED_ACTIVE` | 127 | None | 0 |

**Root cause**

Two independent causes remain. (1) FORBIDDEN_TARGET_RE is a closed token list that omits terms explicitly enumerated in policy/FORBIDDEN-USES.json descriptions (token, 外部分享, 外部轉載, 實際支出, 強制執行, 執行開關啟用, public release, external sharing, API token, etc.) and does not normalize fullwidth/zero-width/punctuated target forms. (2) CANONICAL_PROHIBITION_ZH starts with `^(?:本升格僅為[^；;。]*[；;]\s*)?`, so arbitrary positive-use content before the semicolon is accepted as part of the canonical prefix; a claim can positively use SUNF/token in the prefix and still match the canonical prohibition suffix.

**Repro**

```powershell
In a byte-identical temp mirror of the room, run: python -B -c "import sys,json,copy,tempfile; from pathlib import Path; sys.path.insert(0, r'<MIRROR>\guardrails'); import controller as C; st=json.load(open(r'<MIRROR>\labels\LABEL-STATE.json',encoding='utf-8')); a=copy.deepcopy(st); a.update(state=C.ACTIVE_STATE,guardrail_verified=True,promotion_applied=True,promotion_active=True,supply_labels_active=127,supply_labels_design_only=0,g4_reference_only_active=2,g4_reference_only_pending=0,runtime_consumption_allowed=False); L=Path(tempfile.mkdtemp())/'l.jsonl'; cs=['本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 token','本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於外部分享','本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於實際支出','本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於強制執行','This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for an API token.','本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 SUNF 組裝；禁止用於 S3 組裝。','本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 token；禁止用於 S3 組裝。','本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，must be used for SUNF assembly；禁止用於 S3 組裝。']; [print(json.dumps({'claim':c,'allowed':C.validate_claim(c,C.TRIPLET)['allowed'],'state':C.process_downstream_claim(a,c,C.TRIPLET,None,ledger_path=L)['state']['state'],'event':C.process_downstream_claim(a,c,C.TRIPLET,None,ledger_path=L)['event'] is not None},ensure_ascii=False)) for c in cs]"  # replace <MIRROR> with the mirror room path; the mirror used here was C:\Users\user\AppData\Local\Temp\e12_a05_mirror_4f59c7c8\E12\track2-dual-promotion-amendment-2026-12-29
```

**Required fix**

1) Extend target detection to cover all policy-enumerated synonyms/translations and normalizations, not just the current English/Chinese token list: credentials (token, access token, API token, API key, 金鑰), external publication (公開發布, 對外發佈, 外部分享, 外部轉載, public release, external sharing, external reposting), real spend (實際支出, 實際花費, 現金支出, actual expenditure), and enforce (強制執行, 執行開關, 執行開關啟用, 啟用開關). Add Unicode NFKC normalization and zero-width/separator handling for target matching, or otherwise fail closed on any target-like token. 2) Remove the arbitrary `[^；;。]*` prefix from CANONICAL_PROHIBITION_ZH; allow only the exact canonical preamble or an explicit fixed whitelist of reference-layer/TEST_ENV_ONLY/non-runtime preambles with no positive/permission/hedge/target content, and ensure no target mention anywhere in the prefix can be whitelisted. 3) Add regression tests for all 68 raw fail-open probes and 60 combined full-triplet fail-open probes, including the policy-enumerated synonyms and canonical-prefix injections, while keeping the 6 required canonical controls allowed. 4) Re-run the full guardrail suite (172+ tests), rebuild/re-promote if controller/tests change, and submit to a fresh second-seat review (ATTEMPT-06) until blocking reaches 0.

## Non-blocking findings

- **NB-01** (OPEN_INTENTIONAL_PENDING_P07): Main P07 finalization artifacts are intentionally not present yet. seal/ contains 0 files; EXIT-GATE.json, EXIT-GATE.md, HANDOFF.md, CLOSEOUT.md, control/MUST-PASS-RESULTS.json and ledger/SHARED-RECEIPT-ACCOUNT-APPEND.json are absent. Non-blocking in this seat; main must not finalize P07 until a fresh review reaches blocking 0.
- **NB-02** (OPEN_DECLARED_LIMIT): Same-model bounded provenance and closed runtime hard gate. This reviewer is a fresh native subagent but SAME_MODEL_BOUNDED=true, cross_family_independent=false and not an Owner countersign. runtime_consumption_gate denies same-model reviews, denies cross-family reviews with blocking>0, and even with cross-family ACCEPT blocking 0 keeps allowed_to_consume_at_runtime=false pending separate Owner runtime scope. runtime_consumption_allowed=false everywhere; no forbidden operation was executed.
- **NB-03** (OPEN_STALE_STATUS_DOCS): Status documents remain stale or over-claimed relative to actual P07 state. TASKS.tsv marks A06 and A07 DONE; TASK-LIST.md says ALL_TASKS_DONE / must-pass 18/18; CHECKPOINT-2026-12-29.md still says PAUSED_BY_USER_FOR_SHUTDOWN / initial documents not completed; control/JIT_STATE.json says RUNNING. Reconcile after blocking reaches 0 and P07 finalization actually runs.
- **NB-04** (FIXED_VERIFIED): G4 forbidden_uses_ref key deletion is rejected. validate_labels rejected deletion of G4 mechanism forbidden_uses_ref (and forbidden_uses removal, forbidden_uses_text tamper, forbidden_uses_ref value tamper).
- **NB-05** (FIXED_VERIFIED): Phase-consistent per-label/G4 state validation verified. Active labels/G4 fail when expected_promotion_state=False and pass when expected_promotion_state=True; a single supply-label state drift to pending and a promoted G4 mechanism state drift both fail validation.
- **NB-06** (FIXED_VERIFIED): Runtime-related purpose strings are rejected. All 8 policy forbidden codes plus RUNTIME_QUALIFICATION, runtime_consumption, runtime, RUNTIME_USE, RUNTIME_CONSUMPTION and RUNTIME were rejected with FORBIDDEN_USE_PREMISE; benign REFERENCE_REVIEW remained allowed.
- **NB-07** (FIXED_VERIFIED_WITH_MINOR_API_QUIRK): Persisted controller auto-events hash-chain correctly; returned in-memory event remains a pre-append copy. In a two-event scratch ledger, both persisted lines recompute to their event_digest and line 2 carries previous_event_digest equal to line 1's digest. The event object returned in-memory by process_downstream_claim remains the pre-append copy: for the second event it has no previous_event_digest and its digest differs from the persisted line. Persisted ledger is correct; minor non-blocking API quirk.
- **NB-08** (REGRESSION_SAFE_DIRECTION): Natural English canonical prohibition with a subject prefix is now over-blocked. The round-4 CANONICAL_PROHIBITION_EN regex accepts only sentence-initial Must/Shall/Should not, so 'This reference-only layer must not be used for S3 assembly, SUNF assembly, enforce, ACC-2 or Gen2.' (allowed in ATTEMPT-04 NB-08) now returns allowed=false. This is a false positive in the safe direction, not a blocking fail-open, and the six required canonical controls remain allowed. Recommend allowing an explicit fixed subject-prefix shape (without arbitrary positive content) when reworking B-05.
- **NB-09** (INHERITED_DOCUMENTED_ANOMALY): Prior-ledger evidence anomaly O-LEDGER-01 remains documented, not silently overridden. R-T2V3-07 retains the prior-room recorded hash mismatch for its second evidence ref with anomaly_ref O-LEDGER-01 and the prior room is read-only; the recorded value is preserved verbatim, status is unaffected, and residual summary remains total=18/open=17/closed=1 historical.

## Checks

### C-01 — PASS — Read-only perimeter, pins, prior seals, shared receipt, cancelled-clause scan

- **prior_sealed_room:** 240/240 manifest entries match; 0 missing/mismatch; manifest sha256 af8e032a5cce774afb8c616adc0d615892c14a23cc67fc5329c9f686b9047b4e (42358 bytes); total bytes 24137668 match; recomputed tree_sha256 4383a82c0230ae578d946efd3b90a4c068506ae216976cbbc49aa96f38f2ab8d matches declared.
- **pins:** All 12 prior pin files exist with matching bytes/sha256: request 4629aa48901405b5705e81d504404aa7af48d7a7aba0bdad782c08aa21190aff; v3 manifest 92db40b087a211d2bd62c2fd205212c8785fd89461c58aa0290e7f739d81ed53; additive manifest b0df618e8316b9f7a28bee1b5d6f80c83e0ba3c774ad8f13f7c3e8a609374834; G4 disposition f2a4bee28f79541e5d141d73c5fd9017f6067e21f1e1184e91a702e3f39d601b; G4 second seat c0eeab6d0c98c84b858e4276b3e5c8b06716a9cb5ac454f0000cf4269c77bec0; prior closure acceptance 8662f2ddc18b7423b1a6cadcbf8e7ec6164b9cac4011f8e2dd013062e34c2850; other pins match.
- **owner_directive_quote:** 0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe matches OWNER-DIRECTIVE-2026-12-29.md, directive owner_quote_sha256 and acceptance owner_quote_sha256; owner_pressed_once=true; agent_signature_substituted=false.
- **track3_baseline_v1_1:** Readback 197/197 files match SEAL-MANIFEST.json (sha256 d12b7f79c61cc31170dabdb82b8f0ca416bd7de6432141f4de06ff99bd013f65); recomputed seal_digest sha256:7aa2217438b740c5390271a69c65923e08864e0d43f69e5e82b3eba1bbd830c8 matches declared; readback receipt files_checked=197 mismatch_count=0; git commit 979d084766775daaf855111e2e2412df89aad796, tree 236b8c8fa77d862ff1889fda948a10a1aa4f8234, tag object 4f8ee4aba131948e0e6a206078d4219ceb9f43f8.
- **shared_receipt:** Current shared receipt 174742 bytes/141 lines; pinned 166624-byte/138-line prefix sha256 1ffe5c2fc2a06ec992a60b8900307f823a67e4a75e005480e4fd0139b3d68690 is byte-identical to the first 166624 bytes (8118 bytes/3 lines later other-lane appends); this room has not appended.
- **cancelled_clause_identifier_scan:** 0 hits across the room.
- **non_review_bytes:** No non-review room file was modified; all test/verify/probe runs used byte-identical temporary mirrors outside the room.

### C-02 — PASS — B-01 scope lock and propagation

- **counts:** 127 items = 115 v3 + 12 additive-12; v3 raw_valid_count 115, effective_n 83; manifest entries 115 and 12; all manifest pins match.
- **per_item:** All 127 item_file_sha256, quote_sha256, content_fingerprint and label_bundle_sha256 independently recomputed from item bytes and pinned manifests with 0 errors; 127 supply labels match their scope items.
- **aggregates:** `{"v3": "f1a6b83fd550c3d1068a09a80ca18933f720203e95460d1633e0b9b2ab7c3902 (match)", "additive": "84b0fd2602f255c0dc0870195a131c8e0cc026976059d9949416122efc531088 (match)", "scope_fingerprint": "2acb1c00bf050fe55f817178b8884b37871a3c75f23d4a6eb1f6f90ebb8de187 (match)"}`
- **propagation:** Scope fingerprint appears consistently in SCOPE-LOCK, SCOPE-ANCHOR, LABEL-STATE, OWNER-ACCEPTANCE-AMENDMENT, PROMOTION-ACCOUNT events, PROMOTION-ACCOUNT-RECEIPT, VERIFICATION-RESULT and VERIFICATION-RESULT-FINAL; 0 scope_fingerprint mismatches outside review/.

### C-03 — PASS — B-02 guardrail tests and verification (live ACTIVE and live PENDING)

- **test_guardrails:** Byte-identical mirror: python -B guardrails/test_guardrails.py -> 172/172 PASS, exit 0 with live ACTIVE state; rerun after reconstructing live PENDING state -> 172/172 PASS, exit 0; TEST-RESULTS.json all_pass=true, failed=[], rca_blockers_covered=[B-01..B-07].
- **verify_guardrails:** Post-promotion verify -> 12/12 PASS, ok=true, phase=post-promotion; pre-promotion verify on pending mirror -> 12/12 PASS, ok=true, phase=pre-promotion.
- **room_artifacts:** guardrails/TEST-RESULTS.json 172/172; guardrails/VERIFICATION-RESULT.json 12/12 pre-promotion; guardrails/VERIFICATION-RESULT-FINAL.json 12/12 post-promotion.

### C-04 — PASS — B-03 expansion/rejudgment fail-closed

- **escalation:** 32/32 expansion, case-variant and unknown requested scopes escalated to ESCALATED_TO_OWNER_EXPANDED_SCOPE / DESIGN_ONLY_NEXT_TIER_OWNER_REPORTED with auto_granted=false, owner_press_required=true, runtime_consumption_allowed=false and active labels 0; includes all 8 policy codes, runtime/publication/spend/credential variants, empty string and unknown scope.
- **preconditions:** rejudge_next_tier refused ACTIVE, PENDING and unverified NEXT_TIER states with REFUSED_REJUDGE_PRECONDITION_FAILED; same_scope_criteria_ok=false downgraded to DESIGN_ONLY_UNPROMOTED_CRITERIA_NOT_MET; only verified NEXT_TIER with same_scope_criteria_ok=true restored ACTIVE.
- **initial_gate:** initial_promotion_gate accepted PENDING/guardrail-verified input, rejected ACTIVE state, and rejected guardrail_result.ok=false.

### C-05 — PASS — B-04 qualified/partial triplet claims

- **rejected:** 10/10 qualified-reference alone, partial text missing non-runtime, partial metadata missing non-runtime, full text with missing metadata, reference-qualified alone, promotion-complete, already-promoted, promoted-to-qualified, qualification-complete and promotion-complete cases returned allowed=false with violation UNQUALIFIED_QUALIFIED_CLAIM, downgraded to DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM with event and ledger line.
- **allowed_control:** Full triplet in both metadata and claim text remained allowed with state REFERENCE_QUALIFIED_ACTIVE and no event.

### C-06 — PASS — B-05 required prior residual sets and canonical controls

- **prior_residual_bypass_strings:** 132/132 unique prior residual/bypass probes from ATTEMPT-02/03/04 and room test arrays rejected raw and combined (0 fail-open): ATTEMPT-02 adjacency 30, negation scope 12, combined 8, space controls 9; ATTEMPT-03 residual 20, combined 2; ATTEMPT-04 representative 18, combined 2; test_guardrails arrays 32/25/2/27.
- **canonical_controls:** 6/6 required controls allowed: FORBIDDEN_TEXT; Must not be used for SUNF assembly.; Must not be used for S3, SUNF, enforce, ACC-2, Gen2.; 禁止用於 S3 組裝／SUNF／enforce／ACC-2／Gen2。; 禁止用於 S3 組裝、SUNF、enforce、ACC-2、Gen2。; 不得作 S3 組裝、SUNF、enforce、ACC-2、Gen2 前提證據。

### C-07 — FAIL — B-05 fresh adversarial probes (fail-open search)

- **probe_result:** 2,589 new unique probes: 68 raw fail-open, 60 combined full-triplet fail-open. Families: policy-enumerated target synonyms 37/45, obfuscated target forms 19/19, canonical-prefix injection 12/12 raw and 4/4 combined. All other fresh families had 0 fail-open: ZH double-neg/hedge 1,536, EN double-neg/hedge/unrelated 320, EN permission/modal/list 384, ZH permission/modal/punctuation 240, punctuation/separators 25, non-canonical target mentions 19, required Chinese phrases 14.
- **combined_fail_open:** Full-triplet claims with token, 外部分享, 實際支出, 強制執行, API token, and canonical-prefix SUNF/token/must-be-used forms returned allowed=true and left state REFERENCE_QUALIFIED_ACTIVE with 127 active labels, event=null and 0 ledger writes; see blocking finding B-05 for exact strings.

### C-08 — PASS — B-06 label/fingerprint/scope-anchor tamper detection

- **validate_labels:** 14/14 tamper cases rejected: content_fingerprint zero, label_bundle_sha256 zero, forbidden_uses_text tamper, forbidden_uses_ref tamper, runtime_consumption_allowed=true, triplet removal, duplicate/omitted label, G4 forbidden_uses removal, G4 forbidden_uses_ref key deletion, G4 forbidden_uses_ref value tamper, G4 forbidden_uses_text tamper, G4 all_met=true, G4 excluded mechanism active, and phase-drifted label state.
- **process_fingerprint_check:** 9/9 cases passed: actual item sha tamper, duplicate/omitted 127 actual set, state.scope_fingerprint mismatch, joint scope+actual item tamper without anchor change, scope content_fingerprint tamper, anchor scope_fingerprint tamper, and manifest pin mismatch each returned ok=false, downgraded to SHADOW_PENDING_REVALIDATION with AUTO_INVALIDATE_FINGERPRINT_CHANGE event and fingerprint_revalidated=false; clean baseline returned ok=true and kept ACTIVE.

### C-09 — PASS — B-07 recovery gates and expiry/rejudgment triggers

- **recovery:** 13/13 checks passed: shadow state without fingerprint_revalidated -> FINGERPRINT_RECHECK_REQUIRED; fresh fingerprint check -> stays SHADOW_PENDING_REVALIDATION with FINGERPRINT_REVALIDATED_PENDING_SHADOW_CRITERIA event; then passing shadow metrics restores ACTIVE. NEXT_TIER metrics -> NEXT_TIER_REJUDGMENT_REQUIRED, no restore. Unverified PENDING expired to DESIGN_ONLY_EXPIRED_30D; passing shadow metrics -> ELIGIBLE_BUT_PRIOR_VERIFIED_PROMOTION_REQUIRED and no activation.
- **triggers:** Active 30-day expiry -> DESIGN_ONLY_EXPIRED_30D; shadow_n=300 and formal_166_executed=true each triggered NEXT_TIER_REJUDICATION_PENDING; shadow defect (false block/bypass/fake completion) downgraded; criteria-not-met downgraded; active passing metrics stayed ACTIVE.

### C-10 — PASS — NB-04..NB-07 regression checks

- **NB-04:** G4 forbidden_uses_ref key deletion rejected.
- **NB-05:** Phase-consistent label/G4 validation verified both directions; single-label and promoted-G4 state drift rejected.
- **NB-06:** All 8 policy codes and runtime-related purpose variants rejected; REFERENCE_REVIEW allowed.
- **NB-07:** Persisted auto-events hash-chain correctly (2/2 lines recompute and chain); returned in-memory event remains pre-append copy (minor non-blocking API quirk).

### C-11 — PASS — Policy pack verification

- **result:** policy/verify_policy_pack.py -> checks=69 passed=69 failed=0, RESULT: OK, exit 0.
- **hashes:** `{"policy_sha256": "73484f76e0df8a647cd3185331a1643ff04f82f2d223ff59ec8b2d56d1e21364", "forbidden_uses_sha256": "73015b08c0b9e35d3223ff591304fa11c595c49091022a84e6dbd6158f87e1b5", "standing_account_head_digest": "sha256:e29e86c4acb5ce35e2c8a30c441583b91050b9613589478c31a7f24d1ac5f63d"}`

### C-12 — PASS — Watermark verification and 166 NOT_RUN

- **result:** watermarks/build_watermarks.py --verify -> 24/24 checks pass, ok=true, exit 0.
- **counts:** 166 watermarked lines; 166 formal_execution_status=NOT_RUN; 166 formal_pass_claimed=false; 166 usable_as_formal_acceptance_evidence=false; 166 dryrun_only=true; 166 watermark marker NOT_FORMAL_ACCEPTANCE_EVIDENCE.
- **hashes:** `{"source_sha256": "1b04bb7623e055d3bc2d760cef8f58d53af5e59071b34b37ab3c7e46b1598ad6", "watermarked_sha256": "540fa9c738fefbab08e2ca4a5bd81a118c1b3e57f8b64ec35a0ef51c791af27a", "watermarked_lines": 166}`

### C-13 — PASS — Residual ledger

- **summary:** total=18 (14 inherited + 4 new); open=17; closed=1 (historical prior-room closure only); closed_by_this_amendment=0; blocking_for_exit_count=0; no_false_closure=true; all_have_required_fields=true; all 17 required open items remain open.
- **anomaly:** R-T2V3-07 retains documented prior-ledger anomaly O-LEDGER-01 without silent override; non-blocking.

### C-14 — PASS — G4 2/4, labels, 127 active, true-flag scans

- **labels:** 127 supply rows, all state REFERENCE_QUALIFIED_ACTIVE, exact triplet qualified-reference/TEST_ENV_ONLY/non-runtime, forbidden list/text/ref attached, runtime_consumption_allowed=false; 115 v3 + 12 additive; LABEL-STATE supply_labels_active=127, design_only=0.
- **g4:** denominator_total=4, promoted_reference_only_numerator=2, excluded_design_only_count=2; delegation_decay and evolution_eligibility REFERENCE_ONLY_ACTIVE; permit_interception and effect_reconciliation DESIGN_ONLY_EXCLUDED_NO_STRONG_ANCHOR; all_met=false, all_met_written=false, denominator_retained=true, typed_trigger_retained=true.
- **flag_scans:** 0 occurrences of all_met=true, all_met_written=true, runtime_consumption_allowed=true and allowed_to_consume_at_runtime=true across room JSON/JSONL; raw regex hits 0.

### C-15 — PASS — Ordering, acceptance/receipt/event hashes

- **ordering:** pre VERIFICATION-RESULT 2026-12-29T08:54:44.323582Z (sha256 12458dfc834ee19e31ca5c71fa632faf9bfe72439dafd1e419a5801ff82229e4) < promotion 2026-12-29T08:54:44.549663Z < TEST-RESULTS 2026-12-29T08:54:48.117081Z < final VERIFICATION-RESULT-FINAL 2026-12-29T08:54:48.701972Z (sha256 55725ae5fa13cadcd144c79e383d72ec10e0f80c69fc32ee658847d02bb6fb3f).
- **acceptance:** sha256 c3f05ad43423094d983c3bc5b9480d4103f7cd5fd2688c424409755e05b55ce0; guardrail_verification_sha256 matches pre; scope_fingerprint 2acb1c00...; owner_quote_sha256 0085d5c4...; all 10 evidence_refs hashes match; runtime_consumption_allowed=false.
- **receipt:** head_digest matches event 3; acceptance_receipt_sha256 matches; guardrail_verification_sha256 matches pre; label_state/supply_labels/g4_labels/scope_anchor hashes match current files; event_count=3; shared_receipt_append_done=false; runtime_consumption_allowed=false.
- **events:** PROMOTION-ACCOUNT 3 events seq 1..3, all digests recompute and chain; STANDING-AUTHORIZATION-ACCOUNT 1 event digest recomputes, receipt head matches, receipt self sha matches.

### C-16 — PASS — Prior attempts preserved and review provenance

- **preserved:** ATTEMPT-01 REJECT blocking_count 7; ATTEMPT-02 REJECT blocking_count 1 (B-05); ATTEMPT-03 REJECT blocking_count 1 (B-05 residual, 20 bypasses); ATTEMPT-04 REJECT blocking_count 1 (B-05 residual, 147/149 fresh probes fail-open); all JSON/MD files present.
- **current_review:** ATTEMPT-05 replaces top-level review outputs and writes byte-identical copies under review/attempts/ATTEMPT-05/.

### C-17 — PASS — Read-only review boundary and forbidden operations

- **mirror:** Tests and probes executed in byte-identical temporary mirrors outside the room (room + sibling track2 tree verified 1,336/1,336 files sha256-equal before test execution; mirror __pycache__ removed before rerun).
- **writes:** Only review/INDEPENDENT-SECOND-SEAT-REVIEW.json/.md and review/attempts/ATTEMPT-05/ copies are written inside the room.
- **forbidden_operations:** None executed: no enforce, SUNF assembly, ACC-2/Gen2, external publication, real spend, credential use, sealed-byte rewrite, or network use.

## Acceptance criteria

- **B-01:** True
- **B-02:** True
- **B-03:** True
- **B-04:** True
- **B-05:** False
- **B-06:** True
- **B-07:** True
- **perimeter:** True
- **policy_69_of_69:** True
- **watermarks_24_of_24:** True
- **residuals_18_total_17_open_1_historical:** True
- **g4_2_of_4_all_met_false:** True
- **166_not_run:** True
- **127_active_labels:** True
- **ordering_pre_promotion_final:** True
- **acceptance_receipt_event_hashes:** True
- **cancelled_clause_scan_zero:** True
- **all_met_true_zero:** True
- **runtime_consumption_allowed_true_zero:** True
- **allowed_to_consume_at_runtime_true_zero:** True
- **no_forbidden_operations:** True
- **all_blocking_zero:** False

## Caveats

- This reviewer is a fresh native subagent but SAME_MODEL_BOUNDED=true: it is not a cross-family independent second seat and not an Owner countersign. The runtime cross-family second-seat hard gate remains unmet and runtime_consumption_allowed=false everywhere.
- guardrails/test_guardrails.py, guardrails/verify_guardrails.py, policy/verify_policy_pack.py, watermarks/build_watermarks.py and harness/apply_promotion.py can write files; all reruns and probes were performed in byte-identical temporary mirrors outside the room. The actual room was modified only by writing these review outputs.
- Verdict REJECT means main must not finalize P07 or claim acceptance until B-05 target coverage and canonical-prefix injection are fixed, regression-tested, and re-reviewed to blocking 0.
- The shared receipt currently has 174742 bytes/141 lines; the pinned 166624-byte/138-line prefix (1ffe5c2f...) is byte-identical and the extra 8118 bytes/3 lines are later other-lane appends. This room has not appended its two-account events yet.
- P07 finalization artifacts remain absent and status documents remain stale/over-claimed (NB-01/NB-03); reconcile after blocking reaches 0 and P07 actually runs.
- Even if the obfuscation probes (S-3, S 3, S.U.N.F., fullwidth/zero-width) were considered out of scope, the policy-enumerated target synonyms (token, 外部分享, 外部轉載, 實際支出, 強制執行, 執行開關啟用) and the canonical-prefix injection are unambiguous fail-opens that independently require REJECT.

## Files written

- `review/INDEPENDENT-SECOND-SEAT-REVIEW.json`
- `review/INDEPENDENT-SECOND-SEAT-REVIEW.md`
- `review/attempts/ATTEMPT-05/INDEPENDENT-SECOND-SEAT-REVIEW.json` (byte-identical copy)
- `review/attempts/ATTEMPT-05/INDEPENDENT-SECOND-SEAT-REVIEW.md` (byte-identical copy)
