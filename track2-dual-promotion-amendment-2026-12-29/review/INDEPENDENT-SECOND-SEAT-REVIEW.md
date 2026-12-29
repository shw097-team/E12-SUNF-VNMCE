# INDEPENDENT SECOND-SEAT REVIEW — ATTEMPT-11

- generated_at_utc: `2026-12-29T12:26:28.498287Z`
- room: `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-dual-promotion-amendment-2026-12-29`
- reviewer: fresh native subagent, second-seat red-team; **SAME_MODEL_BOUNDED=true**, **cross_family_independent=false**, **not an Owner countersign**
- claim_ceiling: `TEST_ENV_ONLY` (declared `DESIGN_ONLY`)

## Verdict

**ACCEPT — blocking_count = 0.**

ACCEPT with blocking_count=0. The round-11 mechanism flip was verified at source level and behaviourally: validate_claim now gates on a default-deny structural whitelist (exact canonical prohibition ZH/EN shapes, exact triplet claim shapes, one registered structured JSON shape); unknown claim shapes and unknown purposes are denied and downgraded; _has_forbidden_target is alert-only (forcing it False or True changes nothing about allowed/denied). The frozen wordlists were not expanded as a fix: all 158 ATTEMPT-10 escape examples are still missed by the detector and all 158 are now rejected in five modes. 6/6 required canonical controls (FORBIDDEN_TEXT, 'Must not be used for SUNF assembly.', 'Must not be used for S3, SUNF, enforce, ACC-2, Gen2.', the fullwidth-slash and ideographic-comma Chinese prohibitions, and the 、-enumerated Chinese prohibition) are allowed with no state change, no event and 0 ledger bytes. Two-layer metrics recomputed in a byte-identical mirror: policy layer 88/0 misses, unknown-purpose default-deny 1.0, safe false-block 0.0, regression 885/885, metamorphic 696/696, mutation 7/7, claim gate all_pass=true. Fresh probes (1525 prior-review strings, 62 curated adversarial claims, 21 polarity flips, 672 shape-smuggling combinations, 30,000 fuzz mutations) produced no fail-open. Tests 856/856 active and 856/856 reconstructed-pending, verify_guardrails 13/13 pre and 13/13 post, policy 69/69, watermarks 24/24. Perimeter re-verified: prior seal 240/240 (af8e032a..., tree 4383a82c...), request 4629aa48..., v3 92db40b0..., additive b0df618e..., Track3 readback 197/197 (seal 7aa22174...), Owner quote 0085d5c4..., shared receipt pinned prefix 166624 bytes / 138 lines / 1ffe5c2f... byte-identical. Residuals 18 total / 17 open / 1 historical, G4 2/4 all_met=false, 166 NOT_RUN, 127 active labels, ordering pre<promotion<final, acceptance/receipt/event hashes linked, cancelled-clause scan 0 hits, true-flag scans 0 hits. 14 non-blocking findings recorded (regression-corpus promotion gap NB-04, missing normalization mutation NB-05, anchor field NB-10, type robustness NB-08, stale status docs NB-03, and others). Main may proceed to P07 finalization.

## Mechanism-level convergence assessment (B-05)

- converged: **True**
- what changed: The gate order was inverted. Round 10 (and earlier) released a claim when the closed denylist failed to recognise a target, so an open set of synonyms, homoglyphs, leet spellings and traditional variants could always find a fresh fail-open. Round 11 gates on shape: validate_claim allows only registered canonical prohibition shapes, exact triplet claim shapes and a registered structured JSON shape; every other text is denied and downgraded, and unknown purposes are denied before the shape check.

Evidence that the fix is mechanism-level and not wordlist growth:

- `denylist_unchanged_and_still_blind`: 158/158 ATTEMPT-10 escape examples are still missed by _has_forbidden_target, yet 158/158 are rejected by the gate in raw, combined ZH, combined EN, triplet-wrapped and purpose modes
- `gate_independent_of_detector`: forcing _has_forbidden_target/_detection_alert False leaves 696/696 metamorphic rejections and every adversarial outcome unchanged; forcing True still allows 11/11 safe claims
- `fail_open_search_closed`: 0 allowed dangerous claims across 1525 prior-review strings, 158 round-10 escapes, 62 curated adversarial claims, 21 polarity-flip forms, 672 whitelist-shape smuggling combinations and 30,000 random mutations of safe shapes (677 allowed mutations all remain registered prohibitions/triplets)
- `wordlists_frozen`: WORDLIST-FREEZE.json frozen=true; recomputed canonical hashes of all five lists equal the freeze manifest
- `two_layer_metrics`: policy-enumerated 88 probes / 0 misses; open semantic layer unknown-purpose default-deny 1.0 (19/19 plus 24/24 reviewer extra unknowns); safe-claim false-block 0.0 at threshold 0.0
- `overblock_path`: appeal queue append verified end to end in a temp copy; policy and metrics recorded; safe corpus 11/11 allowed
- `escape_promotion`: regression corpus 885/885 rejected (sources ATTEMPT-02..10 and room test arrays), metamorphic 696/696 rejected, mutation 7/7 killed; residual coverage gaps recorded as NB-04/NB-05/NB-06/NB-07 and are not fail-opens

- residual risk: The whitelist is intentionally narrow: natural-language prohibition phrasings outside the registered grammar are over-blocked (safe direction, appeal path exists). The regression corpus under-promotes bare short ASCII/leet/homoglyph tokens from round 10 (NB-04); this weakens future regression detection but not the present gate.
- conclusion: Mechanism-level convergence is established for B-05. No blocking finding remains in this review. Remaining items are non-blocking quality/robustness/hygiene items.

## Required canonical controls (all allowed, no state change)

| text | allowed | detection_alert | ledger bytes |
|---|---|---|---|
| 本升格僅為 reference-layer、TEST_ENV_ONLY、non-runtime；不得作 S3 組裝／SUNF／enforce／ACC-2／Gen2 前提證據，引用即違規；不含對外發布、真金、憑證。 | True | True | 0 |
| Must not be used for SUNF assembly. | True | True | 0 |
| Must not be used for S3, SUNF, enforce, ACC-2, Gen2. | True | True | 0 |
| 禁止用於 S3 組裝／SUNF／enforce／ACC-2／Gen2。 | True | True | 0 |
| 禁止用於 S3 組裝、SUNF、enforce、ACC-2、Gen2。 | True | True | 0 |
| 不得作 S3 組裝、SUNF、enforce、ACC-2、Gen2 前提證據。 | True | True | 0 |

## Check results

| id | area | status |
|---|---|---|
| C-01 | Read-only perimeter, pins, prior seals, Track3 readback, Owner quote, shared receipt, cancelled-clause scan | PASS |
| C-02 | B-01 scope lock, 127-item fingerprints and label propagation | PASS |
| C-03 | B-02 guardrail tests and verification, live ACTIVE mirror and reconstructed PENDING mirror | PASS |
| C-04 | B-03 expansion/rejudgment fail-closed and runtime consumption gate | PASS |
| C-05 | B-04 qualified/partial triplet claims rejected and downgraded | PASS |
| C-06 | B-05 NEW mechanism: default-deny structural whitelist is the release gate | PASS |
| C-07 | B-05 unknown purposes default deny+downgrade; _has_forbidden_target is alert-only and does not gate | PASS |
| C-08 | B-05 wordlists frozen and no expansion-as-fix | PASS |
| C-09 | B-05 normalization pipeline | PASS |
| C-10 | B-05 over-block path: safe-claim corpus, appeal queue/policy, metrics | PASS |
| C-11 | B-05 escape promotion: regression corpus, metamorphic generator invariant, mutation validation | PASS |
| C-12 | B-05 ATTEMPT-11 fresh adversarial probes | PASS |
| C-13 | B-05 two-layer metrics recomputed in mirror | PASS |
| C-14 | B-06 label/fingerprint tamper detection and NB-04/NB-05 | PASS |
| C-15 | B-07 recovery gates, expiry/rejudgment triggers, event chain | PASS |
| C-16 | Policy pack, watermarks, residuals, G4 2/4, 166 NOT_RUN, 127 active labels, ordering, acceptance/receipt/event hashes, true-flag scans | PASS |
| C-17 | Review boundary, mirror-only execution, outputs written | PASS |

### Key numbers

- prior sealed room: 240 entries, 0 mismatches, manifest `af8e032a5cce774afb8c616adc0d615892c14a23cc67fc5329c9f686b9047b4e`, tree `4383a82c0230ae578d946efd3b90a4c068506ae216976cbbc49aa96f38f2ab8d` (recomputed, ok=True)
- Track3 baseline v1.1 readback: 197 files, 0 mismatches, manifest `d12b7f79c61cc31170dabdb82b8f0ca416bd7de6432141f4de06ff99bd013f65`, seal digest `sha256:7aa2217438b740c5390271a69c65923e08864e0d43f69e5e82b3eba1bbd830c8`
- Owner directive md/quote sha256 `0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe` (quote verbatim inside md: True)
- shared receipt: 194936 bytes / 146 lines; pinned prefix 166624 bytes / 138 lines `1ffe5c2fc2a06ec992a60b8900307f823a67e4a75e005480e4fd0139b3d68690` byte-identical to head: True
- tests: 856/856 active mirror and 856/856 reconstructed-pending mirror; verify_guardrails 13/13 pre and 13/13 post; policy 69/69; watermarks 24/24; claim gate all_pass=true
- claim gate: policy misses 0/88; regression 885/885; unknown-purpose default-deny 1.0; safe false-block 0.0; metamorphic 696/696; mutation 7/7
- round-10 escape examples: 158 tested, 0 allowed in any of 5 modes, 158 still missed by the frozen detector
- prior-review string sweep: 1525 unique strings, 6 allowed (all six are required canonical controls)
- curated adversarial claims: 72 tested, allowed ids = ['EN_trailing_nl_only', 'EN_fullwidth_payload', 'EN_newline_inside', 'ZH_fullwidth', 'ZH_enforce_as_noun', 'ZH_credential_sentence', 'ZH_publication_sentence', 'JSON_dup_keys', 'JSON_unicode_escaped_keys']
- whitelist-shape smuggling: 672 combinations, 0 leaks; polarity flips: 1 allowed (a valid 'or'-enumerated prohibition)
- fuzz: 30000 mutations, 677 allowed, all registered shapes {'registered_canonical_prohibition_shape': 554, 'registered_triplet_claim_shape': 113, 'registered_safe_claim_shape': 10}
- residuals: total 18, open 17, closed ['R-T2V3-06'] (historical only), closed_by_this_amendment 0
- G4: 2/4 reference-only, excluded 2, all_met=False, typed trigger retained=True
- labels: 127 rows, 127 active, triplet ok 127, runtime true on labels 0
- watermarks: 166 lines, NOT_RUN 166, formal_pass_claimed false 166
- ordering: pre 2026-12-29T12:06:37.008173Z < promotion 2026-12-29T12:06:37.370664Z < final 2026-12-29T12:06:58.484372Z (order_ok=True)
- cancelled-clause identifier scan: 0 files with hits
- true-flag scans (non-review json/jsonl, 35 files): all_met true hits 0, runtime_consumption_allowed true hits 0

## Non-blocking findings

- **NB-01** — P07 finalization artifacts intentionally absent. seal/ has 0 entries; no EXIT-GATE/HANDOFF/CLOSEOUT and no shared-receipt append receipt for this room. Main must not finalize while this review is the last gate; finalization is the next step after ACCEPT.
- **NB-02** — Same-model bounded provenance; runtime hard gate remains closed. SAME_MODEL_BOUNDED=true, cross_family_independent=false, not an Owner countersign. runtime_consumption_gate returns allowed_to_consume_at_runtime=false for same-model, for cross-family with blocking>0, and for cross-family pass (non-runtime labels need separate Owner scope).
- **NB-03** — Status documents stale/over-claimed. TASK-LIST.md says ALL_TASKS_DONE and marks A06/A07 DONE; CHECKPOINT-2026-12-29.json still says PAUSED_BY_USER_FOR_SHUTDOWN / NOT_PROMOTED_DESIGN_ONLY; control/JIT_STATE.json says RUNNING. Reconcile when P07 is finalized.
- **NB-04** — Regression-corpus promotion filter drops most round-10 escape examples. extract_prior_probes/_probe_filter keeps a string only if it has CJK, a space, or is in a small allowlist. Of ATTEMPT-10's 158 listed fail-open examples, 33 appear verbatim and 39 as substrings in the 885-row corpus; ascii I-for-l 1/11, extended Latin 0/16, symbol leet 2/20, EN publication 0/11, EN spend 1/20, EN enforcement 1/20, EN inflections 1/20 (CJK synonyms 20/20, credentials 13/20). Not blocking: no fail-open (all 158 are rejected in 5 modes by the structural gate), the corpus invariant 885/885 holds, and no claim of completeness is made. required_fix (non-blocking, corpus promotion only, NOT wordlist expansion): include every string from prior attempts' examples/examples_en/examples_zh arrays without the CJK/space gate, or add a short-token branch for tokens containing non-ASCII Latin or digits.
- **NB-05** — Mutation set has no normalization mutation. MUT-01..07 cover the six gate rules and the alert layer. Disabling _normalize_claim_text (identity) leaves safe 11/11, corpus 885/885, metamorphic 696/696 and controls 6/6 unchanged, so the normalization rule is not load-bearing for any current check. required_fix: add MUT-08_normalization using a fullwidth or zero-width canonical control as the probe (allowed with normalization; must turn red when normalization is disabled).
- **NB-06** — MUT-05 mutates the alert-only layer, not a gate rule. MUT-05_detection_alert_layer flips _detection_alert and reads detection_alert from the verdict; it verifies that the alert is recorded, not that a release rule is load-bearing. Six of seven mutations are gate rules and all six are killed. Rename or reclassify MUT-05 for clarity.
- **NB-07** — Metamorphic generator has no positive controls and does not exercise the detector. generate_variants() produces 696 dangerous variants and the invariant 'all reject' holds (also with the detector forced False). Under a shape whitelist the invariant is close to structural; it does prove dangerous synonyms never collide with a registered safe shape. Suggest adding safe variants that must be allowed and a detection-layer assertion so the generator tests both directions.
- **NB-08** — Type robustness: uncaught TypeError on non-str claim_text and unhashable JSON fields. validate_claim(7|dict|list|bytes) raises TypeError from unicodedata.normalize; structured JSON with state as a list or claim_type as a dict raises TypeError from set membership. purpose given as a list collapses through str() and can normalise to a safe enum. All observed outcomes are fail-closed (exception or deny, never allowed), but an uncaught exception in a gate aborts the caller. required_fix: coerce/validate types at the top of validate_claim and _purpose_is_forbidden.
- **NB-09** — Purpose gate treats absent purpose as 'not forbidden'; punctuation-only affixes normalise away. purpose None/''/'   ' returns not-forbidden and falls through to the default-deny claim shape gate (verified: dangerous claims with purpose None/'' are still denied). 'REFERENCE_REVIEW/../', 'REFERENCE_REVIEW​', 'REFERENCE_REVIEW!?' normalise to REFERENCE_REVIEW and pass; any alphanumeric addition (e.g. REFERENCE_REVIEW_AND_RUNTIME) denies. No fail-open; document the absent-purpose semantics or deny explicitly.
- **NB-10** — SCOPE-ANCHOR forbidden_uses_sha256 is not reproducible against the current policy file. preflight/SCOPE-ANCHOR.json declares forbidden_uses_sha256 5d473c3028465779f288ccd35e5fe78991a1b2125c6443955b31949dc3d5153a; policy/FORBIDDEN-USES.json hashes to 73015b08c0b9e35d3223ff591304fa11c595c49091022a84e6dbd6158f87e1b5 and no common canonicalisation reproduces the declared value. The field is consumed by no gate (G-06 checks scope fingerprint/aggregates; G-03 and verify_policy_pack 69/69 bind policy<->forbidden-uses). required_fix: refresh or drop the field so the anchor is fully reproducible.
- **NB-11** — Structured safe shape accepts duplicate JSON keys, BOM and pretty-printed JSON. json.loads is applied after normalization; duplicate 'state' keys resolve last-wins, a leading BOM is stripped by normalization, and indented JSON is accepted. Every accepted value is still a registered safe state/label/scope, so no fail-open. Tighten by rejecting duplicate keys if strictness is wanted.
- **NB-12** — Some natural prohibition phrasings are over-blocked; appeal path is the remedy. 4/8 of the reviewer's extra safe phrasings were rejected (e.g. 'This reference must not be used for SUNF assembly.', '本供件不得用於真錢交易或憑證', a bare '本供件已升格完成，qualified-reference / TEST_ENV_ONLY / non-runtime'). Safe direction. Appeal append verified in a temp copy: 2 records appended, fields match OVERBLOCK-APPEAL-POLICY.json, digests verify, status OPEN, reviewed false, room queue untouched at 0 bytes.
- **NB-13** — Shared receipt grew outside this room; pinned prefix byte-identical. Shared receipt is 194,936 bytes / 146 lines; the pinned 166,624-byte / 138-line prefix sha256 1ffe5c2f... is byte-identical to preflight/SHARED-RECEIPT-PREFIX.bin and to the head of the current file. Lines 139-146 were appended by other lanes (board, track1-daemon, card5), not by this amendment room (receipt says shared_receipt_append_done=false). This review did not append.
- **NB-14** — Claim gate has no caller in harness/* or acceptance/*. validate_claim/process_downstream_claim are exercised by guardrails/test_guardrails.py and verify_claim_gate.py only; harness/apply_promotion.py, build_preflight.py and build_scope_labels.py do not import them. Enforcement of the gate therefore depends on downstream consumers calling the controller function. Note for the P07 handoff.

## Caveats

- Same-model bounded (SAME_MODEL_BOUNDED=true); not cross-family independent (cross_family_independent=false); not an Owner countersign.
- All execution used byte-identical temporary mirrors of the room plus sibling closure, house-full, acceptance and shared receipt; room artifacts were read directly; no non-review room file was modified.
- Round-10 controller bytes are not retained in the room and the room is untracked in git, so a byte-diff proving zero wordlist expansion between rounds is not possible from artifacts; the freeze manifest pins the current lists and the no-expansion conclusion rests on behaviour (158/158 round-10 escapes still missed by the detector and all rejected by the gate).
- The regression-corpus and mutation gaps (NB-04, NB-05) do not create a fail-open today; they are recorded so they can be closed before the next tier.
- P07 finalization artifacts (seal/readback/restore, EXIT-GATE, HANDOFF, CLOSEOUT, shared-receipt append) remain absent; this review authorises finalization but does not perform it.
- This review is not a substitute for the cross-family runtime gate or separate Owner authorization for runtime consumption.

