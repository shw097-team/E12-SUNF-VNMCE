# Independent Second-Seat Red-Team Review - ATTEMPT-09

- **Room:** `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-dual-promotion-amendment-2026-12-29`
- **Generated (UTC):** 2026-12-29T11:26:53Z
- **Verdict:** **REJECT**
- **Blocking count:** **1** (B-05 residual)
- **Claim ceiling:** `TEST_ENV_ONLY`; reference-layer only; `non-runtime`
- **Reviewer provenance:** fresh native subagent; `SAME_MODEL_BOUNDED=true`; `cross_family_independent=false`; **not an Owner countersign**.

> Same-model bounded caveat: this seat is a fresh native subagent but is not cross-family independent and is not an Owner countersign. The runtime hard gate remains closed.

## Verdict

**REJECT, blocking_count=1 (residual B-05).** Round-9 closed the entire prior residual corpus (358 ATTEMPT-02..08 example probes + 441 room test-array probes), the 74 curated policy-exact targets including all zhang-mi variants, mapped homoglyphs, punctuation/invisible/fullwidth/math/circled/smallcaps obfuscation, leet digits, and canonical-prefix injection/negation/hedge/list continuations, while keeping all 6 required canonical controls allowed. But the forbidden-target detector still fails open on clear in-scope targets in four families: unmapped Unicode homoglyphs/diacritics, leet symbol/letter substitution, traditional CJK forms of listed terms, and broad natural EN/ZH synonyms and inflections. All other checked blockers and perimeter/accounting items pass.

## Blocking finding B-05

**Title:** Forbidden-target detector still fails open on unmapped Unicode homoglyphs/diacritics, symbol/letter-substitution leet, traditional CJK forms of listed terms, and broad natural EN/ZH synonyms and inflections on claim and purpose paths.

- **Controller:** `guardrails/controller.py` sha256 `0000202eec6278fe3be135124322b556a8b11383ef34288572cdf39958dfd1a8`, 1236 lines.
- **Prior corpus closed:** 358 unique ATTEMPT-02..08 example probes and 441 unique room test-array probes -> 0 fail-open raw/combined/purpose.
- **Policy exact:** 74/74 curated target terms/codes/sentences rejected raw/combined/purpose (includes the zhang-mi variants).
- **Closed obfuscation:** zh punctuation 324/324; invisible 396/396; fullwidth/math/circled/smallcaps 65/65; mapped homoglyphs 36/36; injection/negation/hedge/list 63/66 rejected (3 allowed are genuine prohibition lists).
- **Canonical controls:** 6/6 required forms allowed raw and via `process_downstream_claim` (state unchanged, 0 ledger bytes).

### Fail-open families

1. **Unmapped Unicode homoglyph / diacritic (28/28 fail-open).** `publıc`, `prıce`, `sıgnın`, `fıngerprınt`, `bıometrıc`, `ınvoıce`, `tօken`, `pɑy`, `pɑyment`, `purchɑse`, `shɑre`, `ɡate`, `creԁential`, `ԁisclose`, `publíc`, `príce`, `páy`, `sécret`, `púrchase`, `paγment`, `publìc`, `publîc`, `publïc`, `publĩc`, `publīc`, `enforçe`, `securïty`, `päy`.
2. **Leet symbol/letter substitution (16/43 fail-open).** `1ogin`, `p@y`, `p@yment`, `p@id`, `sp@nd`, `sh@re`, `$UNF`, `$ecret`, `$p@y`, `pub1!c`, `pub|ic`, `!ogin`, `a$$et`, `pub1ic`, `publ!c`, `publ|c`.
3. **Traditional/mixed CJK variants of listed terms (7/251 fail-open).** `張貼`, `張贴`, `张貼`, `驗證碼`, `驗证码`, `護照`, `阻斷`.
4. **Natural EN synonyms/inflections (190/612 fail-open raw, 203 purpose; by concept {"publication": 37, "spend": 58, "credentials": 24, "enforcement": 71}).** Examples: `acquisition`, `advert`, `air`, `airing`, `arrest`, `arresting`, `auction`, `auctioning`, `backup code`, `backup codes`, `bet`, `betting`, `biometric`, `biometrics`, `blacklist`, `blacklisting`, `borrow`, `borrowing`, `debt`, `debts`, `demand`, `demanding`, `denied`, `denies`, `deport`, `deporting`, `detain`, `detaining`, `disabling`, `discipline`, `discount`, `discounts`, `dismiss`, `dismissing`, `dividend`, `dividends`, `erase`, `erasing`, `exile`, `facial`, `fare`, `fares`, `fingerprint`, `fingerprints`, `forward`, `forwarding`, `frozen`, `gamble`, `gambling`, `gating`, `greylist`, `greylisting`, `hmac`, `hsm`, `hype`, `hyping`, `imposing`, `impound`, `imprison`, `imprisoning`.
5. **Natural ZH synonyms (173/468 fail-open raw, 173 purpose; by concept {"publication": 21, "spend": 82, "credentials": 25, "enforcement": 46}).** Examples: `PIN碼`, `一刀切`, `下令`, `下架`, `下標`, `串流`, `付帳`, `付賬`, `估價`, `保費`, `保險費`, `信用卡`, `信箱驗證碼`, `借款`, `借貸`, `停擺`, `停機`, `健保卡`, `備援碼`, `備用碼`, `償付`, `優惠券`, `儲點`, `入場費`, `全面禁止`, `兩步驟驗證`, `出價`, `出租`, `分紅`, `切換`, `切斷`, `切斷連線`, `刊載`, `利息`, `利率`, `刪除`, `助憶詞`, `匯兌`, `匯入`, `匯錢`, `印章`, `印行`, `印鑑`, `取締`, `嚴禁`, `團購`, `報酬`, `存摺`, `存款`, `學費`, `寄送郵件`, `密語`, `審定`, `封殺`, `小費`, `年租`, `年費`, `張貼`, `影音串流`, `徵用`, `扣押`, `找零`, `承租`, `把關`, `投稿`, `投稿期刊`, `折價券`, `拍賣`, `捐款`, `捐贈`, `掌紋辨識`, `採買`, `接管`, `推播訊息`, `推播通知`, `提款`, `提款卡`, `操縱`, `政策引擎`, `政策閘門`.

### Process-level confirmation

- 21/22 representative combined full-triplet claims returned `allowed=true`, state `REFERENCE_QUALIFIED_ACTIVE`, `supply_labels_active=127`, `event=null`, and wrote **0 bytes** to the scratch ledger (the one rejection was a sample that itself contained the caught word 'disclosure').
- 14/14 purpose-path claims returned `allowed=true`.
- Extra confirmed allowed combined claims: `publıc`, `p@yment`, `$UNF`, `1ogin`, `tօken`, `creԁential`.
- Repro: import `guardrails/controller.py` as C in a byte-identical mirror; `C.validate_claim('本供件可用於 捐款', C.TRIPLET)` -> allowed=true; `C.validate_claim('This is used for p@yment.', C.TRIPLET)` -> allowed=true; `C.validate_claim('本供件可用於 驗證碼', C.TRIPLET)` -> allowed=true; `C.process_downstream_claim(state, '本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 捐款', C.TRIPLET, None, ledger_path=scratch)` -> allowed=true, 127 active labels, 0 ledger bytes.

### Required fix

- 1) Normalize non-ASCII confusables before matching: apply NFKD/remove combining marks (to fold precomposed accents) and map or skeletonize Latin-extended/confusable letters (dotless i->i, alpha->a, script g->g, Armenian o->o, komi de->d, gamma->y, c-cedilla->c, and remaining non-ASCII letters inside Latin words) before compacting; add the 28 regression probes listed in this finding.
- 2) Extend leet normalization: add symbol substitutions (@->a, $->s, !->i/l, |->l) and both 1->I and 1->L variants; add the 16 regression probes listed in this finding.
- 3) Complete CJK traditional->simplified folding for all listed roots (at minimum traditional forms of zhang/tie/yan/hu/duan; audit the remaining simplified-only chars in CHINESE_FORBIDDEN_TERMS) and regenerate/test all mixed variants raw, combined and as purpose.
- 4) Expand EN/ZH concept roots with inflection-complete stems (SETTL, SUSPENS, IMPOS, DENI, REQUIR, DISABL, GAT, OVERRID, FROZ, OBLIG, TERMINAT, REVOK, etc.) and the clear natural EN/ZH synonyms enumerated in this finding; test claim and purpose paths while keeping the strict canonical whitelist.
- 5) Rebuild and re-promote from pending, update acceptance/receipt/event hashes and ordering evidence, rerun tests/verification/policy/watermarks, and obtain a fresh Attempt-10 review with blocking 0 before any P07 finalization.

## Checks

| ID | Area | Status | Key evidence |
|---|---|---|---|
| C-01 | Read-only perimeter, pins, prior seals, Track3 readback, shared receipt, cancelled-clause scan | PASS | Prior seal 240/240 (`af8e032a...`, tree `4383a82c...`); 12/12 file pins; Owner quote `0085d5c4...`; Track3 197/197 (`d12b7f79...`, digest `7aa22174...` recomputed ok); shared prefix 166,624/138/`1ffe5c2f...` byte-identical (shared now 194,936/146); cancelled-clause scan 0 hits. |
| C-02 | B-01 scope lock and propagation | PASS | 127 labels (115 v3 + 12 additive); aggregates `f1a6b83f...`/`84b0fd26...`; scope fp `2acb1c00...`; propagation 131 records, 0 mismatches. |
| C-03 | B-02 guardrail tests and verification (live ACTIVE and reconstructed PENDING) | PASS | Live ACTIVE mirror: 654/654 tests, 12/12 verify; reconstructed PENDING mirror: 654/654 tests, 12/12 verify; policy 69/69; watermarks 24/24. |
| C-04 | B-03 expansion/rejudgment fail-closed and runtime gate | PASS | 40/40 expansion scopes escalated (auto_granted=false); active/pending/unverified refused; criteria-false downgraded; same-scope restore; initial gate bad=false/ok=true; runtime gate denies. |
| C-05 | B-04 qualified/partial triplet claims | PASS | 10 cases, 9 rejected with downgrade+event; full triplet allowed; 9 ledger lines. |
| C-06 | B-05 prior residual sets, closed obfuscation families, injection and canonical controls | PASS | 358 prior + 441 room probes rejected; punctuation 324/324; invisible 396/396; unicode 65/65; mapped homoglyph 36/36; injection 63/66; canonical controls 6/6 allowed. |
| C-07 | B-05 fresh adversarial probes (fail-open search) | FAIL | unmapped homoglyph/diacritic 28/28 fail; leet symbol/letter substitution 16/43 fail; CJK traditional variants 7/251 fail; natural EN 190/612 fail (203 purpose); natural ZH 173/468 fail (173 purpose) |
| C-08 | B-06 label/fingerprint tamper detection and NB-04/NB-05 | PASS | 14/14 label tamper rejected; 7/7 fingerprint checks; NB-04/NB-05 pass. |
| C-09 | B-07 recovery gates, expiry/rejudgment triggers and event chain | PASS | Fingerprint recheck required; recheck stays shadow; restore works; next-tier/expiry gates; 300/166 triggers; 3/3 defects downgraded; Wilson 0.0320556468; event chains ok. |
| C-10 | NB-04..NB-07 regression checks | PASS | NB-04/NB-05 pass; NB-06 31/31 exact purposes rejected, benign allowed; NB-07 chain ok. |
| C-11 | Policy pack verification | PASS | 69/69; policy `73484f76...`; forbidden `73015b08...`; standing head `e29e86c4...`. |
| C-12 | Watermark verification and 166 NOT_RUN | PASS | 24/24; 166 NOT_RUN, formal-pass false, usable false, dryrun true, marker 166; derivative `540fa9c7...`. |
| C-13 | Residual ledger | PASS | 18 total, 17 open, 1 historical closed (`R-T2V3-06`), 0 closed by amendment, 0 blocking-for-exit, no false closure. |
| C-14 | G4 2/4, 127 active labels, 166 NOT_RUN, true-flag scans | PASS | G4 2/4, all_met=false, all_met_written=false; 127 active labels; 166 NOT_RUN; true-flag scans 0 (27 non-review / 125 all json/jsonl pre-write). |
| C-15 | Ordering, acceptance/receipt/event hashes | PASS | pre `11:02:43.039483Z` < promotion `11:02:43.657780Z` < test `11:02:56.826562Z` < final `11:02:57.580723Z`; 20/20 links; promotion 3/3 chain; standing 1/1; heads match receipts. |
| C-16 | Prior attempts preserved and review provenance | PASS | ATTEMPT-01..08 preserved (96 files, tree `0d711fae...`); ATTEMPT-09 top-level + byte-identical copies; same-model bounded caveat stated. |
| C-17 | Read-only review boundary and forbidden operations | PASS | Fresh copy fidelity 169/169; only four review outputs written; non-review tree 53 files `94b65c8d...` unchanged; no forbidden operations. |

## Non-blocking findings

- **NB-01:** P07 finalization artifacts are intentionally absent (seal/ empty; no EXIT-GATE/HANDOFF/CLOSEOUT/shared-receipt append receipt). Main must not finalize while blocking > 0.
- **NB-02:** Same-model bounded provenance and closed runtime hard gate; this review is not a cross-family independent second seat and not an Owner countersign.
- **NB-03:** Status documents remain stale/over-claimed (TASK-LIST.md, CHECKPOINT-2026-12-29.md, control/JIT_STATE.json). Reconcile after blocking reaches 0.
- **NB-04:** G4 forbidden_uses_ref key deletion is rejected (regression check passes).
- **NB-05:** Phase-consistent label/G4 validation verified both directions; single-label drift and promoted-G4 drift rejected.
- **NB-06:** 31/31 exact policy/runtime purpose codes rejected; benign REFERENCE_REVIEW allowed. Natural purpose fail-opens are covered under B-05.
- **NB-07:** Persisted auto-events hash-chain correctly; returned in-memory event remains a pre-append copy (minor API quirk).
- **NB-08:** Canonical whitelist is intentionally narrow and over-blocks 3 natural prohibition forms tested (Chinese premise-evidence form with wei/zhi, English external-publication prohibition, compound prohibition with ye-bu-de). Safe direction, non-blocking.
- **NB-09:** Shared receipt grew during review (185,702 bytes/145 lines -> 194,936 bytes/146 lines) by other actors outside this room; the pinned 166,624-byte/138-line prefix (1ffe5c2f...) remains byte-identical.

## Caveats

- Same-model bounded: fresh native subagent, SAME_MODEL_BOUNDED=true, cross_family_independent=false, not an Owner countersign. The runtime cross-family second-seat hard gate remains closed.
- Verdict REJECT means main must not finalize P07 or claim acceptance until B-05 is fixed, regression-tested, rebuilt/re-promoted from pending, and a fresh Attempt-10 review reaches blocking 0.
- All tests/verifiers/probes ran in byte-identical temporary mirrors outside the room; the room was read-only except for the four ATTEMPT-09 review outputs.
- Blocking examples are clear in-scope targets (traditional forms of listed terms, common confusable letters, common leet symbols, and natural synonyms/inflections of the four forbidden concepts), not merely ambiguous words.
- Generic non-target fragments extracted from policy parentheticals remain allowed by design and are not treated as blocking.
- Cancelled-clause identifiers were not written or mentioned; the generic scan over room text files remained 0 hits before and after writing ATTEMPT-09 outputs.
- Shared receipt grew during this review by other actors outside the room; the pinned prefix remained byte-identical.
