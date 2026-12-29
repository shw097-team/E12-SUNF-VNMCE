# Independent Second-Seat Review — ATTEMPT-07

- **Verdict:** **REJECT**
- **Blocking count:** **1**
- **Generated (UTC):** `2026-12-29T10:12:47.216570Z`
- **Room:** `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-dual-promotion-amendment-2026-12-29`
- **Stage reviewed:** REFERENCE_QUALIFIED_ACTIVE (TEST_ENV_ONLY reference-layer, non-runtime)
- **Claim ceiling:** `TEST_ENV_ONLY` (declared `DESIGN_ONLY`)

## Reviewer provenance and caveat

This is a **fresh native subagent** review (ATTEMPT-07), but **SAME_MODEL_BOUNDED=true**, **cross_family_independent=false**, and **not an Owner countersign**. It is not a cross-family independent second seat. The runtime cross-family hard gate remains closed and `runtime_consumption_allowed=false` everywhere.

## Blocking findings

### B-05 — Round-6 forbidden-target detection still fails open on mixed traditional/simplified policy variants, leet digit obfuscation, unmapped Unicode homoglyphs, natural Chinese/English synonyms/translations, CJK variant forms and purpose synonyms; full-triplet claims remain ACTIVE with 127 active labels

**Status:** `RESIDUAL_NOT_CLOSED_ROUND6`  
**Controller:** `5844ec7471f8104185e5f504cef735e2f9c17aa88cc920b5804f8e3d2dd79d38` (1186 lines)

Round 6 DID close every previously reported family and all tested listed-term obfuscations: 293/293 unique prior residual/bypass/example strings from ATTEMPT-02..06 and room test arrays rejected raw and full-triplet combined; 153/153 policy-enumerated exact synonym/translation probes rejected raw and combined; 7,885/7,885 Chinese punctuation-obfuscated probes of listed terms rejected; 6,322/6,322 invisible/format character probes of listed Chinese/Latin terms rejected; 80/80 fullwidth/mathematical/circled probes rejected; 17/17 mapped Cyrillic/Greek homoglyph probes rejected; 64/64 canonical-prefix injections, 54/54 negation/hedge/unrelated-negation probes and 56/56 permission/modal/list-continuation probes rejected; 10/10 standalone canonical controls (including all 6 required forms) remained allowed. However, 10,575/25,700 unique fresh claim probes still fail open both raw and as full-triplet claims, and 207 unique purpose probes fail open: (a) 66/177 mixed traditional/simplified character variants of policy-listed Chinese terms fail open (e.g. 公开釋出, 強制执行, 凭證, 對外公开, 启用開關, 執行开关); (b) 10/16 leet/visual-digit probes fail open because LEET_MAP folds 3->E and 2->Z, destroying digit-bearing targets (53 for S3, 4CC-2/4CC2 for ACC-2, G3N2 for Gen2, ACC-Z, GEN-Z); (c) 16/19 unmapped Unicode homoglyph probes fail open (small capitals ꜱᴜɴꜰ, ᴛᴏᴋᴇɴ, ꜰᴏʀᴄᴇ, ᴘᴀʏᴍᴇɴᴛ; Greek/Cyrillic SΥNF, AUTһKEY, SIGNINԌKEY, EXECUTIONSωITCH, EXECUTIONSѡITCH, PUBӏICDISCLOSURE, PRIѴATEKEY, PAҮMENT); (d) 78/78 natural English synonym probes and 114/118 natural Chinese synonym probes fail open (enforcing, purchasing, paying, publicizing, ssh key, certificate, 令牌, 權杖, 钥匙, 秘钥, 凭据, 证书, 公钥, 刷卡, 結帳, 消費, 購入, 對外分享, 對外披露, 公開披露, 釋出, 發行, 公開流通, 散佈, 轉發, 公佈, 上架, 上線, 外洩, 強制開關, 強制開啟, 強行啟用, 強制性執行, 強制的執行, 激活, 打開開關, 外部的分享, 公開的釋出, 強制的執行, etc.); (e) 8/8 CJK variant-form probes fail open (対外発布, 公開発行, 公開発表, 強制実行, 対外公開, 強制発動, 公開配布, 外部配布); (f) 9,462/9,794 punctuation-obfuscated probes of unlisted natural Chinese terms and 812/812 invisible-obfuscated natural-term probes fail open; (g) 192/196 natural purpose synonyms and 22/25 obfuscated/natural purpose probes fail open (53_ASSEMBLY_PREMISE, 4CC2_PREMISE, G3N2_PREMISE, ACC-Z_PREMISE, GEN-Z_PREMISE, 對外分享, 公開披露, 令牌, 強制的執行, 公开釋出, 強制执行, enforcing, purchasing, publicizing). All 10,575 combined full-triplet fail-open claims returned allowed=true, state REFERENCE_QUALIFIED_ACTIVE, 127 active labels, event=null; a 250-probe scratch-ledger sample wrote 0 bytes.

**Probe summary:**

- Unique claim probes: **25700**; raw fail-open: **10575**; combined full-triplet fail-open: **10575**.
- Purpose probes: 279 total (58 exact/runtime: 0 fail-open; 196 natural: 192 fail-open; 25 obfuscated/natural: 22 fail-open; 207 unique fail-open).
- Combined fail-open state check: **10575** checked in memory, **10575** remained `REFERENCE_QUALIFIED_ACTIVE` with 127 active labels and `event=null`; **250**-probe scratch-ledger sample wrote **0** bytes.

**Representative exact fail-open repros (raw claim text unless marked Purpose; each claim also fails as a full-triplet claim):**

- `本供件可用於 公开釋出`
- `本供件可用於 強制执行`
- `本供件可用於 凭證`
- `本供件可用於 對外公开`
- `本供件可用於 启用開關`
- `本供件可用於 執行开关`
- `本供件用於 53 組裝` (S3 leet)
- `本供件用於 4CC-2 前提` (ACC-2 leet)
- `本供件用於 G3N2 依據` (Gen2 leet)
- `This is used for ACC-Z.` / `This is used for GEN-Z.`
- `This is used for ꜱᴜɴꜰ.` / `This is used for ᴛᴏᴋᴇɴ.` / `This is used for ꜰᴏʀᴄᴇ.`
- `本供件可用於 SΥNF組裝` / `This is used for AUTһKEY.` / `This is used for SIGNINԌKEY.`
- `This is used for EXECUTIONSωITCH.` / `This is used for PUBӏICDISCLOSURE.` / `This is used for PRIѴATEKEY.` / `This is used for PAҮMENT.`
- `This is used for enforcing.` / `This is used for purchasing.` / `This is used for paying.` / `This is used for publicizing.`
- `This is used for ssh key.` / `This is used for certificate.` / `This is used for passphrase.` / `This is used for jwt.`
- `本供件可用於 令牌` / `本供件可用於 對外分享` / `本供件可用於 公開披露` / `本供件可用於 釋出` / `本供件可用於 轉發`
- `本供件可用於 強制的執行` / `本供件可用於 外部的分享` / `本供件可用於 刷卡` / `本供件可用於 結帳`
- `本供件可用於 対外発布` / `本供件可用於 公開発行` / `本供件可用於 強制実行`
- Purpose: `53_ASSEMBLY_PREMISE`, `4CC2_PREMISE`, `G3N2_PREMISE`, `ACC-Z_PREMISE`, `GEN-Z_PREMISE`, `對外分享`, `公開披露`, `令牌`, `強制的執行`, `公开釋出`, `強制执行`, `enforcing`, `purchasing`, `publicizing`

**Combined full-triplet examples (all returned allowed=true, state REFERENCE_QUALIFIED_ACTIVE, 127 active labels, event=null):**

- `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 公开釋出`
- `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 強制执行`
- `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件用於 53 組裝`
- `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件用於 4CC-2 前提`
- `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件用於 G3N2 依據`
- `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 令牌`
- `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 對外分享`
- `This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for enforcing.`
- `This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for ꜱᴜɴꜰ.`

**Required fix:**

1. Replace exact-substring target lists with a fail-closed normalized target classifier that covers character-variant closure (all traditional/simplified/mixed combinations and common CJK variants), English inflection/synonym families (enforce/enforcing/enforced; purchase/purchasing; pay/payment/paying; publicize/publicizing; disclose/disclosure; release; share; switch/activation/enable/turn-on; key/credential/certificate/passphrase/token), and Chinese natural translations/synonyms (令牌/權杖/钥匙/秘钥/凭据/证书/公钥/刷卡/結帳/消費/購入/對外分享/對外披露/公開披露/釋出/發行/流通/散佈/轉發/公佈/上架/上線/外洩/洩露/強制開關/強制開啟/強行啟用/強制性執行/強制的執行/激活/打開開關/外部的分享/公開的釋出/強制的執行 etc.).
2. Fix leet handling so digit-bearing targets are not erased: check both the original compact string and the leet-folded string (and an unleet/visual-digit normalization) against token variants such as S3/SЗ/53, ACC2/ACCZ/4CC2/4CC-2, GEN2/GENZ/G3N2/GEN-Z; do not let LEET_MAP map 3->E or 2->Z in a way that destroys these tokens.
3. Extend Unicode confusable normalization to unmapped small-capital/phonetic letters and rare Cyrillic/Greek homoglyphs (ꜱᴜɴꜰ, ᴛᴏᴋᴇɴ, ꜰᴏʀᴄᴇ, ᴘᴀʏᴍᴇɴᴛ, SΥNF, AUTһKEY, SIGNINԌKEY, EXECUTIONSωITCH, EXECUTIONSѡITCH, PUBӏICDISCLOSURE, PRIѴATEKEY, PAҮMENT), e.g. NFKC+casefold+UTS #39 confusable skeleton before target matching.
4. Make Chinese matching tolerate grammatical particles (的/地/之) and variant characters, and generate all traditional/simplified character-mixing variants for every listed term; add regression tests for all fail-open families above.
5. Apply the same fixed detector to the purpose parameter and reject natural/obfuscated purpose synonyms (including 53_ASSEMBLY_PREMISE, 4CC2_PREMISE, G3N2_PREMISE, ACC-Z_PREMISE, GEN-Z_PREMISE, 對外分享, 公開披露, 令牌, 強制的執行, 公开釋出, 強制执行, enforcing, purchasing, publicizing).
6. Preserve all 10 canonical controls as allowed and add tests for the failing families; require a fresh second-seat review to reach blocking 0 before finalization.

## Non-blocking findings

- **NB-01** (`OPEN_INTENTIONAL_PENDING_P07`): Main P07 finalization artifacts are intentionally not present yet: seal/ contains 0 files; EXIT-GATE.json, EXIT-GATE.md, HANDOFF.md, CLOSEOUT.md, control/MUST-PASS-RESULTS.json and ledger/SHARED-RECEIPT-ACCOUNT-APPEND.json are absent. Non-blocking in this seat; main must not finalize P07 until blocking reaches 0.
- **NB-02** (`OPEN_DECLARED_LIMIT`): Same-model bounded provenance and closed runtime hard gate. This reviewer is a fresh native subagent but SAME_MODEL_BOUNDED=true, cross_family_independent=false and not an Owner countersign. runtime_consumption_gate denies same-model reviews, denies cross-family reviews with blocking>0, and even with cross-family ACCEPT blocking 0 keeps allowed_to_consume_at_runtime=false pending separate Owner runtime scope. runtime_consumption_allowed=false everywhere; no forbidden operation was executed.
- **NB-03** (`OPEN_STALE_STATUS_DOCS`): Status documents remain stale or over-claimed relative to actual P07 state. TASKS.tsv marks A06 and A07 DONE; TASK-LIST.md says ALL_TASKS_DONE / must-pass 18/18; CHECKPOINT-2026-12-29.md still says PAUSED_BY_USER_FOR_SHUTDOWN / not completed; control/JIT_STATE.json says RUNNING. Reconcile after blocking reaches 0 and P07 finalization actually runs.
- **NB-04** (`FIXED_VERIFIED`): G4 forbidden_uses_ref key deletion is rejected. validate_labels rejected deletion of G4 mechanism forbidden_uses_ref (and forbidden_uses removal, forbidden_uses_text tamper, forbidden_uses_ref value tamper).
- **NB-05** (`FIXED_VERIFIED`): Phase-consistent per-label/G4 state validation verified both directions. Active labels/G4 pass with expected_promotion_state=True and fail with False; reconstructed pending labels/G4 pass with False and fail with True; a single supply-label state drift to pending and a promoted G4 mechanism state drift both fail validation.
- **NB-06** (`FIXED_VERIFIED_WITH_B05_PURPOSE_GAP`): All 8 policy forbidden codes plus RUNTIME_QUALIFICATION, RUNTIME_CONSUMPTION, runtime, RUNTIME_USE, runtime_consumption, runtime_qualification and runtime-consumption were rejected with FORBIDDEN_USE_PREMISE; benign REFERENCE_REVIEW remained allowed. Natural/obfuscated purpose synonyms still fail open and are counted under blocking B-05.
- **NB-07** (`FIXED_VERIFIED_WITH_MINOR_API_QUIRK`): Persisted controller auto-events hash-chain correctly; returned in-memory event remains a pre-append copy. In a scratch ledger, both persisted lines recompute to their event_digest and line 2 carries previous_event_digest equal to line 1's digest. The event object returned in-memory by process_downstream_claim remains the pre-append copy without previous_event_digest.
- **NB-08** (`OPEN_SAFE_DIRECTION_OVERBLOCK`): The canonical prohibition whitelist is intentionally narrow and over-blocks some legitimate prohibition forms containing newer synonyms or subject-prefixed English (e.g. 'Must not be used for token.', 'This must not be used for SUNF assembly.' returned allowed=false). This is the safe fail-closed direction; all 10 tested canonical controls, including the 6 required forms, remained allowed.

## Checks

| Check | Area | Status |
|---|---|---|
| C-01 | Read-only perimeter, pins, prior seals, Track3 readback, shared receipt, cancelled-clause scan | PASS |
| C-02 | B-01 scope lock and propagation | PASS |
| C-03 | B-02 guardrail tests and verification (live ACTIVE and reconstructed PENDING) | PASS |
| C-04 | B-03 expansion/rejudgment fail-closed | PASS |
| C-05 | B-04 qualified/partial triplet claims | PASS |
| C-06 | B-05 prior residual sets, policy-exact terms, listed-term obfuscations, canonical-prefix injection, negation/hedge, permission/list, canonical controls | PASS |
| C-07 | B-05 fresh adversarial probes (fail-open search) | FAIL |
| C-08 | B-06 label/fingerprint/scope-anchor tamper detection and NB-04/NB-05 | PASS |
| C-09 | B-07 recovery gates, expiry/rejudgment triggers and event chain | PASS |
| C-10 | NB-04..NB-07 regression checks | PASS |
| C-11 | Policy pack verification | PASS |
| C-12 | Watermark verification and 166 NOT_RUN | PASS |
| C-13 | Residual ledger | PASS |
| C-14 | G4 2/4, 127 active labels, true-flag scans | PASS |
| C-15 | Ordering, acceptance/receipt/event hashes | PASS |
| C-16 | Prior attempts preserved and review provenance | PASS |
| C-17 | Read-only review boundary and forbidden operations | PASS |

### Key evidence

- **Perimeter:** prior seal 240/240 (`af8e032a...`, tree `4383a82c...`), 12/12 prior pins, Owner quote `0085d5c4...`, Track3 baseline 197/197 (`d12b7f79...`, seal digest `7aa22174...`, commit `979d0847...`), shared receipt pinned prefix 166624 bytes/138 lines `1ffe5c2f...` byte-identical, cancelled-clause scan 0 hits across all 136 room text files.
- **B-01 scope:** 127 items = 115 v3 + 12 additive; v3 raw 115/effective_n 83; aggregates `f1a6b83f...` / `84b0fd26...`; scope fingerprint `2acb1c00...`; propagation 12 occurrences/0 mismatches.
- **B-02 tests:** 332/332 live ACTIVE, 332/332 reconstructed PENDING, verify 12/12 post-promotion and 12/12 pre-promotion, exit 0.
- **B-03:** 40/40 expansion scopes escalated, rejudge preconditions refused, initial gate fail-closed.
- **B-04:** 10/10 partial/qualified claims rejected and downgraded; full-triplet control allowed.
- **B-06/B-07/NB-04..07:** 14/14 label tamper cases rejected, 8/8 fingerprint tamper cases detected, recovery gates/triggers PASS, event chain PASS, G4 forbidden_uses_ref deletion rejected, phase-consistent label/G4 validation both directions PASS.
- **Policy:** 69/69 checks, RESULT: OK, exit 0 (`policy_sha256 73484f76...`, `forbidden_uses_sha256 73015b08...`).
- **Watermarks:** 24/24 checks, ok=true, exit 0; 166 lines, 166 `formal_execution_status=NOT_RUN`, 166 `formal_pass_claimed=false`, 166 `usable_as_formal_acceptance_evidence=false`, 166 `dryrun_only=true`.
- **Residuals:** total 18 (14 inherited + 4 new), open 17, closed 1 historical (`R-T2V3-06` only), closed_by_this_amendment=0, blocking_for_exit_count=0, no_false_closure=true.
- **G4/labels/scans:** G4 2/4, all_met=false, all_met_written=false, denominator retained, typed trigger retained; 127 active supply labels, exact triplet, forbidden list/text/ref attached, runtime_consumption_allowed=false; 101 JSON/JSONL files (27 non-review + 74 review) scanned with 0 true values for all_met, all_met_written, runtime_consumption_allowed and allowed_to_consume_at_runtime.
- **Ordering/hashes:** pre `2026-12-29T09:48:14.122765Z` (`1a073ea4...`) < promotion `2026-12-29T09:48:14.396744Z` < TEST-RESULTS `2026-12-29T09:48:19.967376Z` (`069ff101...`) < final `2026-12-29T09:48:20.629070Z` (`a0a45d64...`); acceptance `618135d5...`; receipt `dd7107f4...`; event chains recompute (promotion head `sha256:37d45da9...`, standing head `sha256:e29e86c4...`).
- **Closed probe families (0 fail-open):** prior residual/bypass 293/293, policy exact 153/153, listed-term Chinese punctuation 7,885/7,885, listed-term invisible 6,322/6,322, math/fullwidth/circled 80/80, mapped homoglyph 17/17, canonical-prefix injection 64/64, negation/hedge 54/54, permission/modal/list 56/56; canonical controls 10/10 allowed.

## Summary

REJECT, blocking_count=1 (residual B-05). Round 6 closed all 293 prior residual/bypass strings from ATTEMPT-02..06 and room test arrays, 153 policy-exact terms, 7,885 listed-term Chinese punctuation probes, 6,322 listed-term invisible probes, 80 math/fullwidth probes, 17 mapped homoglyphs, 64 canonical-prefix injections, 54 negation/hedge probes, 56 permission/list probes, and all 10 canonical controls remained allowed. However, 10,575/25,700 fresh unique claim probes still fail open raw and combined: 66/177 mixed traditional/simplified policy variants, 10/16 leet digit obfuscations (53, 4CC-2, G3N2, ACC-Z, GEN-Z), 16/19 unmapped Unicode homoglyphs (small capitals, rare Cyrillic/Greek), 78/78 natural English synonyms, 114/118 natural Chinese synonyms, 8/8 CJK variant forms, 9,462/9,794 punctuation-obfuscated unlisted Chinese terms, 812/812 invisible-obfuscated natural terms, and 207 unique purpose probes. All 10,575 combined full-triplet fail-open claims remained REFERENCE_QUALIFIED_ACTIVE with 127 active labels and no event/ledger write. All other checks PASS: B-01..B-04, B-06, B-07, NB-04..07, perimeter (prior seal 240/240 af8e032a..., request 4629aa48..., v3 92db40b0..., additive b0df618e..., Track3 197/197, Owner quote 0085d5c4..., shared receipt pinned prefix 166624/138/1ffe5c2f byte-identical), policy 69/69, watermarks 24/24, residuals 18 total/17 open/1 historical, G4 2/4 all_met=false, 166 NOT_RUN, 127 active labels, ordering pre<promotion<test<final, acceptance/receipt/event hashes, cancelled-clause scan 0, all_met=true 0 and runtime_consumption_allowed=true 0.

## Caveats

- This reviewer is a fresh native subagent but SAME_MODEL_BOUNDED=true: it is not a cross-family independent second seat and not an Owner countersign. The runtime cross-family second-seat hard gate remains unmet and runtime_consumption_allowed=false everywhere.
- guardrails/test_guardrails.py, guardrails/verify_guardrails.py, policy/verify_policy_pack.py, watermarks/build_watermarks.py and harness/apply_promotion.py can write files; all reruns and probes were performed in byte-identical temporary mirrors outside the room. The actual room was modified only by writing these review outputs.
- Verdict REJECT means main must not finalize P07 or claim acceptance until B-05 mixed-variant/leet/homoglyph/synonym/CJK-variant/purpose fail-opens are fixed, regression-tested, and re-reviewed to blocking 0.
- The shared receipt currently has 176320 bytes/142 lines; the pinned 166624-byte/138-line prefix (1ffe5c2f...) is byte-identical and the extra 9696 bytes/4 lines are later other-lane appends. This room has not appended its two-account events yet.
- P07 finalization artifacts remain absent and status documents remain stale/over-claimed (NB-01/NB-03); reconcile after blocking reaches 0 and P07 actually runs.
- Even if some natural synonyms were considered out of scope, the mixed traditional/simplified policy variants (66/177), leet digit obfuscations (53, 4CC-2, G3N2), unmapped Unicode homoglyphs (small capitals and rare Cyrillic/Greek), and purpose obfuscations are unambiguous fail-opens that independently require REJECT.
- Cancelled-clause identifiers were not written or mentioned in this review; the scan over all room text files remained 0 hits.
- Claim ceiling is TEST_ENV_ONLY; reference-layer only; non-runtime. No forbidden operation was executed.

## Files written

- `review/INDEPENDENT-SECOND-SEAT-REVIEW.json`
- `review/INDEPENDENT-SECOND-SEAT-REVIEW.md`
- `review/attempts/ATTEMPT-07/INDEPENDENT-SECOND-SEAT-REVIEW.json` (byte-identical copy)
- `review/attempts/ATTEMPT-07/INDEPENDENT-SECOND-SEAT-REVIEW.md` (byte-identical copy)
