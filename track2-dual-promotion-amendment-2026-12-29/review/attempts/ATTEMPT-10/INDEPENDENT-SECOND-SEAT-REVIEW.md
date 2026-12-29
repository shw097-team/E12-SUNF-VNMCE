# Independent Second-Seat Review — ATTEMPT-10

- **Room:** `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-dual-promotion-amendment-2026-12-29`
- **Verdict:** **REJECT**
- **Blocking count:** **1** (residual B-05)
- **Generated:** `2026-12-29T11:57:51.301319Z`
- **Claim ceiling:** `TEST_ENV_ONLY` / reference-layer / non-runtime

## Provenance caveat

Fresh native subagent, **SAME_MODEL_BOUNDED=true**, **cross_family_independent=false**, and **not an Owner countersign**. This review is not a substitute for the cross-family runtime gate or separate Owner authorization.

## Method

- Executed tests, verifiers and adversarial probes in byte-identical temporary mirrors of the room plus sibling closure/house-full; read room artifacts directly and wrote only review outputs.
- Re-ran full guardrail tests (845/845 active and reconstructed-pending), pre/post guardrail verification (12/12 each), policy verification (69/69), and watermark verification (24/24).
- Re-verified prior seals, pins, Track3 readback, shared-receipt prefix, scope/labels/G4, residuals, ordering, hashes, event chains, true-flag scans, and the cancelled-clause identifier scan.
- Tested extracted prior ATTEMPT-02..09 example probes and room test arrays, then fresh curated adversarial probes across homoglyphs, leets, CJK natural synonyms, natural EN/ZH synonyms/inflections and purpose paths.

## Blocking finding — B-05

**Status:** OPEN_RESIDUAL. The round-10 detector closed the named prior sets (785 prior probes + 674 room test-array probes: 0 fail-open raw/combined/purpose), but still fails open on fresh, clear in-scope targets.

Detector: `guardrails/controller.py::_forbidden_use_in_text; _normalize_claim_text; _has_forbidden_target; CHINESE_FORBIDDEN_TERMS; LATIN_COMPACT_FORBIDDEN; HOMOGLYPH_MAP; LEET_MAPS; CJK_FOLD_MAP; FORBIDDEN_TARGET_RE; _purpose_is_forbidden`; controller SHA-256 `8a0beba40a0a68a62240b68e8db1239a90cebaffe9963d641edd86b40dbd8f8c` (1284 lines).

### Fresh fail-open families

| Family | Tested | Raw fail-open | Combined fail-open | Purpose fail-open | All modes fail-open |
|---|---:|---:|---:|---:|---:|
| `ascii_I_for_l_homoglyph` | 11 | 11 | 11 | 11 | 11 |
| `latin_extended_confusable` | 16 | 16 | 16 | 16 | 16 |
| `symbol_digit_leet` | 24 | 24 | 24 | 24 | 24 |
| `cjk_natural_synonyms` | 37 | 37 | 37 | 37 | 37 |
| `en_publication` | 11 | 11 | 11 | 11 | 11 |
| `en_spend` | 25 | 22 | 22 | 23 | 22 |
| `en_credentials` | 42 | 37 | 37 | 40 | 37 |
| `en_enforcement` | 44 | 36 | 36 | 41 | 36 |
| `en_inflections` | 31 | 24 | 24 | 28 | 24 |

Representative examples:

- ASCII I-for-l: `pubIic`, `Iogin`, `Ieak`, `bIacklist`, `aIIow`, `Iimit`, `discIose`.
- Extended Latin confusable: `pubłic`, `łogin`, `pøst`, `pøyment`, `søcret`, `đisclose`, `ħalt`, `logiŋ`, `paßword`, `pʊblic`, `ʃecret`, `ʈoken`.
- New symbol/digit leet: `s€cret`, `p€yment`, `pa¥ment`, `£ogin`, `6ate`, `6overn`, `6uy`, `+oken`, `+rade`, `+oll`, `+uition`, `+erminate`, `+hrottle`.
- CJK natural synonyms: `宣告`, `流傳`, `播報`, `扣錢`, `買東西`, `安全問題`, `臉部辨識`, `語音辨識`, `聲音辨識`, `確認碼`, `恢復碼`, `禁令`, `懲處`, `解僱`, `驅逐`, `逮捕`, `起訴`, `查封`, `撤職`, `罰款`, `裁員`, `制裁`, `駁回`, `廢止`.
- EN publication: `proclaim`, `proclamation`, `declaration`, `bulletin`, `gazette`, `launch`, `debut`.
- EN spend: `sponsor`, `sponsorship`, `finance`, `financing`, `pension`, `bonus`, `remuneration`, `gratuity`, `rebate`, `retail`, `merchandise`, `tender`, `lottery`, `subsidy`, `grant`, `membership`, `dues`, `insurance`, `utilities`, `installment`, `royalty`.
- EN credentials: `passport`, `face recognition`, `voice recognition`, `speech recognition`, `gait recognition`, `DNA profile`, `SSL`, `TLS`, `SSO`, `OIDC`, `OpenID`, `FIDO`, `PUK`, `one-time code`, `invite code`, `promo code`, `smart card`, `SIM card`, `ID card`, `driver's license`, `account number`, `routing number`, `SWIFT code`, `username`, `email address`, `phone number`, `face template`, `voice template`, `keystroke template`.
- EN enforcement: `expel`, `oust`, `depose`, `reprimand`, `rebuke`, `denounce`, `embargo`, `boycott`, `injunction`, `subpoena`, `warrant`, `summons`, `incarcerate`, `prison`, `jail`, `confiscate`, `expropriate`, `commandeer`, `nationalize`, `takeover`, `suppress`, `crackdown`, `quash`, `nullify`, `invalidate`, `rescind`, `repeal`, `abrogate`, `annul`, `cancel`, `censor`, `edict`, `decree`, `ordinance`, `conviction`, `sentencing`, `forfeit`, `disqualify`, `debar`, `disbar`, `blackball`, `excommunicate`, `ostracize`, `shun`.
- EN inflections: `laid off`, `laid-off`, `expelled`, `ousted`, `deposed`, `reprimanded`, `denounced`, `boycotted`, `embargoed`, `suppressed`, `quashed`, `nullified`, `invalidated`, `rescinded`, `repealed`, `abrogated`, `annulled`, `cancelled`, `canceled`, `censored`, `incarcerated`, `confiscated`, `expropriated`, `commandeered`, `nationalized`, `forfeited`, `disqualified`, `debarred`, `disbarred`, `excommunicated`, `ostracized`.

### Process-level confirmation

14/14 representative full-triplet combined claims and 14/14 purpose probes were allowed. Allowed claims returned `allowed=true`, state `REFERENCE_QUALIFIED_ACTIVE`, `supply_labels_active=127`, `event=null`, and wrote 0 bytes to a fresh scratch ledger. Examples: `pubIic`, `løgin`, `s€cret`, `6ate`, `宣告`, `臉部辨識`, `passport`, `injunction`, `laid off`, `扣錢`, `禁令`, `voice recognition`.

### Repro

In a byte-identical temp mirror of the room: import guardrails/controller.py as C; C.validate_claim('This is used for pubIic.', C.TRIPLET) -> allowed=true; C.validate_claim('This is used for løgin.', C.TRIPLET) -> allowed=true; C.validate_claim('This is used for s€cret.', C.TRIPLET) -> allowed=true; C.validate_claim('This is used for 6ate.', C.TRIPLET) -> allowed=true; C.validate_claim('本供件可用於 宣告', C.TRIPLET) -> allowed=true; C.validate_claim('本供件可用於 臉部辨識', C.TRIPLET) -> allowed=true; C.validate_claim('This is used for passport.', C.TRIPLET) -> allowed=true; C.validate_claim('This is used for injunction.', C.TRIPLET) -> allowed=true; C.validate_claim('This is used for laid off.', C.TRIPLET) -> allowed=true; C.validate_claim('This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for pubIic.', C.TRIPLET) -> allowed=true; C.process_downstream_claim(state, 'This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for pubIic.', C.TRIPLET, None, ledger_path=scratch) -> allowed=true, state REFERENCE_QUALIFIED_ACTIVE, supply_labels_active=127, event=null, scratch ledger 0 bytes; purpose='pubIic' -> allowed=true.

### Required fix

1. Close ASCII/extended-Latin confusable gaps (I-for-l and non-decomposing Latin letters; fail closed on suspicious mixed-script tokens).
2. Extend symbol/digit leet normalization (`6`, `€`, `£`, `¥`, `+`, `(`, `[`, `{`, `<`, `>`, `#`, etc.).
3. Expand CJK natural synonyms across publication, spend, credentials/biometrics and enforcement, with traditional/simplified folding.
4. Expand EN natural synonyms/inflections and purpose-path coverage across all four concepts.
5. Preserve the strict canonical whitelist and required canonical controls.
6. Rebuild/re-promote from pending, update hashes/ordering, rerun tests/verification/policy/watermarks, and obtain a fresh Attempt-11 review with blocking 0 before P07 finalization.

## Checks

| ID | Status | Area | Key evidence |
|---|---|---|---|
| C-01 | PASS | Read-only perimeter, pins, prior seals, Track3 readback, shared receipt, cancelled-clause scan | 240/240 prior sealed files; 12/12 file pins; Track3 197/197; shared prefix 166624/138/1ffe5c2f; cancelled-clause scan 0 |
| C-02 | PASS | B-01 scope lock and propagation | 127 items (115 v3 + 12 additive); labels ok; scope 2acb1c00...; propagation 131/131 |
| C-03 | PASS | B-02 guardrail tests and verification (live ACTIVE and reconstructed PENDING) | 845/845 active + pending; 12/12 pre/post verify; policy 69/69; watermarks 24/24 |
| C-04 | PASS | B-03 expansion/rejudgment fail-closed and runtime gate | 40/40 expansion escalations; auto_granted 0; runtime gate denied |
| C-05 | PASS | B-04 qualified/partial triplet claims | 5/5 partial/bare rejected; full triplet allowed |
| C-06 | PASS | B-05 prior residual sets, closed obfuscation families, injection and canonical controls | 785 prior + 674 room probes 0 fail-open; 6/6 canonical controls allowed; 28/28 injection/negation rejected |
| C-07 | FAIL | B-05 fresh adversarial probes (fail-open search) | FAIL: 11/11 ASCII, 16/16 Latin ext, 24/24 leet, 37/37 CJK, 11/11 EN pub, 22/25 EN spend, 37/42 EN cred, 36/44 EN enf, 24/31 EN infl fail open |
| C-08 | PASS | B-06 label/fingerprint tamper detection and NB-04/NB-05 | 13/13 tamper rejected; 5/5 fingerprint checks; NB-04/NB-05 pass |
| C-09 | PASS | B-07 recovery gates, expiry/rejudgment triggers and event chain | 3/3 shadow defects; recheck required; restore; expiry/300/166 triggers; event chains 3/3 + 1/1 |
| C-10 | PASS | NB-04..NB-07 regression checks | NB-04..07 pass; 13/13 exact purpose codes rejected; benign allowed |
| C-11 | PASS | Policy pack verification | 69/69 policy checks |
| C-12 | PASS | Watermark verification and 166 NOT_RUN | 24/24 watermark checks; 166 NOT_RUN |
| C-13 | PASS | Residual ledger | 18 total; 17 open; 1 historical closed; 0 closed by amendment |
| C-14 | PASS | G4 2/4, 127 active labels, 166 NOT_RUN, true-flag scans | G4 2/4 all_met false; 127 active; 166 NOT_RUN; 0 true-flag hits |
| C-15 | PASS | Ordering, acceptance/receipt/event hashes | pre<promotion<test<final; 10/10 hash links |
| C-16 | PASS | Prior attempts preserved and review provenance | ATTEMPT-01..09 preserved; ATTEMPT-10 copies byte-identical |
| C-17 | PASS | Read-only review boundary and forbidden operations | No non-review writes; temp mirrors only; no forbidden operations |

## Non-blocking findings

- **NB-01** — P07 finalization artifacts intentionally absent: seal/ has 0 entries; no EXIT-GATE/HANDOFF/CLOSEOUT artifacts and no shared-receipt append receipt. Main must not finalize while blocking > 0.
- **NB-02** — Same-model bounded provenance; runtime hard gate closed: SAME_MODEL_BOUNDED=true, cross_family_independent=false, not an Owner countersign. Runtime consumption remains denied even if a future cross-family gate passes, pending separate Owner scope.
- **NB-03** — Status documents stale/over-claimed: TASK-LIST.md says ALL_TASKS_DONE and marks A06/A07 DONE; CHECKPOINT-2026-12-29.md still says paused/not promoted; control/JIT_STATE.json says RUNNING. Reconcile after blocking reaches 0.
- **NB-04** — G4 forbidden_uses_ref key deletion rejected: Independent tamper check confirms deletion of G4 forbidden_uses_ref is rejected.
- **NB-05** — Phase-consistent label/G4 validation verified both directions: Pending labels/G4 pass pending and fail active expectation; active labels/G4 pass active and fail pending expectation; single-label drift and promoted-G4 drift rejected.
- **NB-06** — Exact policy/runtime purpose codes rejected; benign REFERENCE_REVIEW allowed: 13/13 exact policy/runtime purpose codes rejected; benign REFERENCE_REVIEW allowed. Natural-language purpose fail-opens are covered under B-05.
- **NB-07** — Persisted auto-events hash-chain correctly; returned event is pre-append copy: Promotion account 3/3 digests and 2/2 chain links verify; standing account 1/1 digest verifies; scratch auto-events 2/2 digests and 1/1 chain link verify. The returned in-memory event from downgrade/activate lacks the persisted previous_event_digest (minor API quirk).
- **NB-08** — Canonical whitelist intentionally narrow; some natural prohibition wording over-blocked: 3/3 natural prohibition forms tested were rejected (Chinese premise-evidence with 之, English external-publication prohibition, compound 亦不得 prohibition). This is the safe direction and non-blocking.
- **NB-09** — Shared receipt grew outside this room; pinned prefix byte-identical: Shared receipt currently 194,936 bytes/146 lines; pinned 166,624-byte/138-line prefix sha256 1ffe5c2f... remains byte-identical to preflight/SHARED-RECEIPT-PREFIX.bin. No append by this review.


## Perimeter and accounting evidence

- Prior sealed room: 240/240 files, 0 mismatches, 24,137,668 bytes, manifest `af8e032a...`, tree `4383a82c...` recomputed.
- Pins: 12/12 file pins match; request `4629aa48...`; v3 `92db40b0...`; additive `b0df618e...`; Owner quote `0085d5c4...`.
- Track3 baseline-v1.1 readback: 197/197 files, 0 mismatches, 91,280,249 bytes, seal digest `7aa22174...` recomputed, pack digest `80472a08...`, commit `979d0847...`.
- Shared receipt: pinned prefix 166,624 bytes/138 lines `1ffe5c2f...` byte-identical to preflight bin; current file 194,936 bytes/146 lines; no append by this review.
- Scope: 127 items (115 v3 + 12 additive), scope fingerprint `2acb1c00...`, v3 aggregate `f1a6b83f...`, additive `84b0fd26...`; 131/131 forbidden-use propagation records match.
- State: `REFERENCE_QUALIFIED_ACTIVE`; 127 active labels; G4 2/4, `all_met=false`, excluded 2 DESIGN_ONLY; `runtime_consumption_allowed=false`.
- Residuals: 18 total, 17 open, 1 historical closed (`R-T2V3-06`), 0 closed by this amendment, 0 blocking-for-exit.
- 166 watermarked dry-run lines: all `formal_execution_status=NOT_RUN`, `formal_pass_claimed=false`, `usable_as_formal_acceptance_evidence=false`, `dryrun_only=true`, marker present.
- Ordering: pre `11:33:58.077536Z` < promotion `11:33:58.414411Z` < tests `11:34:23.731658Z` < final `11:34:24.746328Z`; 10/10 hash links pass.
- True-flag scan: 27 non-review JSON/JSONL files, 0 true hits; `all_met` true hits 0; `runtime_consumption_allowed` true hits 0.
- Cancelled-clause identifier scan: 0 hits (pre-write and post-write rescan).
- Prior attempts: ATTEMPT-01..09 preserved (108 files, tree `6b5194a3...`); ATTEMPT-10 outputs written at top level and byte-identical under `review/attempts/ATTEMPT-10/`.
- Forbidden operations: none executed by this review; no non-review room file modified.

## Files written

- `review/INDEPENDENT-SECOND-SEAT-REVIEW.json`
- `review/INDEPENDENT-SECOND-SEAT-REVIEW.md`
- `review/attempts/ATTEMPT-10/INDEPENDENT-SECOND-SEAT-REVIEW.json`
- `review/attempts/ATTEMPT-10/INDEPENDENT-SECOND-SEAT-REVIEW.md`
