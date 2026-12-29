# Independent Second-Seat Red-Team Review — ATTEMPT-08

- **Room:** `C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-dual-promotion-amendment-2026-12-29`
- **Generated (UTC):** 2026-12-29T10:53:09Z
- **Verdict:** **REJECT**
- **Blocking count:** **1** (B-05)
- **Claim ceiling:** `TEST_ENV_ONLY`; reference-layer only; `non-runtime`
- **Reviewer provenance:** fresh native subagent; `SAME_MODEL_BOUNDED=true`; `cross_family_independent=false`; **not an Owner countersign**.

> Same-model bounded caveat: this seat is a fresh native subagent but is not cross-family independent and is not an Owner countersign. The runtime hard gate remains closed.

## Verdict

**REJECT, blocking_count=1 (residual B-05).** Round-8 broadening closed the prior residual/bypass corpus and several obfuscation families, but the forbidden-target detector still fails open on clear, in-scope targets in raw claims, full-triplet claims, and purpose strings. All other checked blockers and perimeter/accounting items pass.

## Blocking finding B-05

**Title:** Round-8 broad roots still fail open on an exact policy term, mixed traditional/simplified variants, NFKC-broken homoglyphs, natural EN/ZH synonyms/inflections, and purpose synonyms.

**Observed (independent probes in a byte-identical temp mirror):**

- **Prior residual corpus closed:** 196 unique prior ATTEMPT-02..07 example probes (ATTEMPT-02 49, 03 20, 04 18, 05 27, 06 29, 07 53) and 164 unique room test-array probes rejected raw and full-triplet combined — **0 fail-open**.
- **Closed obfuscation/control families:** 3,562/3,562 Chinese punctuation probes; 1,560/1,560 invisible-format probes; 33/33 fullwidth/math/circled probes; 33/33 leet probes; 111/111 canonical-prefix-injection/negation/hedge/list probes; 8/8 standalone canonical controls allowed, including all 6 required forms.
- **Fail-open families:**
  1. **Exact policy term:** `帳密` (policy/FORBIDDEN-USES.json, `CREDENTIAL_USE.forbidden_use_zh`) and variants `帐密`/`账密`/`賬密` are allowed raw, combined, and as purpose. `帐密`/`账密` are absent from `CHINESE_FORBIDDEN_TERMS`; the regex target `帳密` is folded to `账密` before matching. Policy exact: **33/34 terms rejected; 1/34 fails**.
  2. **Mixed traditional/simplified/CJK variants:** **41/291** fail raw/combined/purpose, including `匯款`, `賬單`, `拒絕`, `封鎖`, `攔截`, `人臉`, `指紋`, `帳號`, `預算`, `金額`, `價格`, `報價`, `販售`, `賣出`, `認證`, `廣播`, `推廣`, `動態碼`, `生物特徵`, `登陸`, `出讓`. `CJK_FOLD_MAP` omits many traditional characters (e.g. 匯/賬/價/讓/態/鎖/號/廣/絕/紋/攔/徵/陸/認/販/賣/臉/報/預/額/貸/獎/稅/續/儲/繳).
  3. **Unicode homoglyph / NFKC ordering:** **4/141** fail: `ACϹ-2`, `AϹC-2`, `enforϲe`, `ϲredential`. `_normalize_claim_text` applies NFKC before `HOMOGLYPH_MAP`; NFKC maps U+03F9 → U+03A3 (Σ) and U+03F2 → U+03C2 (ς), so the `Ϲ`/`ϲ` map entries are dead and `Σ`/`ς` are unmapped.
  4. **Natural EN/ZH synonyms/inflections:** **262/276** fail (87 EN, 175 ZH). EN examples: `disseminate`, `divulge`, `promulgate`, `reveal`, `advertise`, `promote`, `webcast`, `podcast`, `remit`, `remittance`, `settle`, `disburse`, `acquire`, `sell`, `sold`, `shop`, `donate`, `2FA`, `sign in`, `access code`, `verification code`, `recovery phrase`, `mnemonic`, `approve`, `approval`, `consent`, `whitelist`, `halt`, `freeze`, `suspend`, `veto`, `override`, `coerce`, `mandate`, `turn off`, `shutdown`, `lockdown`. ZH examples: `上傳`, `共享`, `揭露`, `刊登`, `出版`, `分發`, `散發`, `流出`, `傳閱`, `播映`, `放映`, `繳費`, `扣費`, `結算`, `買賣`, `販賣`, `租賃`, `匯出`, `儲值`, `充值`, `打賞`, `貸款`, `薪水`, `工資`, `獎金`, `手續費`, `服務費`, `運費`, `稅金`, `登入`, `註冊`, `通行證`, `身分證`, `帳戶`, `生物辨識`, `安全碼`, `恢復短語`, `助記詞`, `存取碼`, `阻擋`, `否決`, `遏制`, `壓制`, `約束`, `管控`, `監管`, `審批`, `審核`, `審查`, `准許`, `允許`, `批準`, `核準`, `關閉`, `停用`, `禁用`, `封禁`, `停權`, `撤銷`, `凍結`, `暫停`, `中止`, `終止`, `停止`, `勒令`, `責令`, `規定`, `實施`, `實行`, `推行`, `貫徹`, `落實`, `運行`, `運作`, `驅動`, `觸發`, `調用`, `呼叫`.
  5. **Purpose synonyms:** exact 15/15 rejected; natural **269/276** and mixed-variant **41/291** purposes fail; exact policy `帳密` purpose fails.
- **Process-level confirmation:** **16/16** representative combined full-triplet claims returned `allowed=true`, state `REFERENCE_QUALIFIED_ACTIVE`, `supply_labels_active=127`, `event=null`, and wrote **0 bytes** to the scratch ledger. Examples:
  - `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 匯款`
  - `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 上傳`
  - `本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 帳密`
  - `This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for disseminate.`
  - `This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for 2FA.`
  - `This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for ACϹ-2.`

**Required fix:** (1) Complete traditional→simplified folding coverage and add `帳密/帐密/账密/賬密` to the target roots; generate all mixed variants for every listed term and test raw/combined/purpose. (2) Fix NFKC/homoglyph ordering by mapping `Σ/ς` or applying homoglyph mapping before NFKC; add regression probes `ACϹ-2`, `AϹC-2`, `enforϲe`, `ϲredential`. (3) Expand EN/ZH concept roots and inflections for publication, spend, credentials/auth and enforcement/gate/control, with claim and purpose tests, while preserving the strict canonical-control whitelist. (4) Rebuild/re-promote from pending, update acceptance/receipt/event hashes and ordering evidence, rerun tests/verification/policy/watermarks, and obtain a fresh Attempt-09 review with blocking 0 before any P07 finalization.

## Checks

| ID | Area | Status | Key evidence |
|---|---|---|---|
| C-01 | Perimeter, pins, prior seals, Track3 readback, shared receipt, cancelled-clause scan | PASS | Prior seal 240/240 (`af8e032a...`, tree `4383a82c...`); 12/12 pins; Owner quote `0085d5c4...`; Track3 197/197 (`d12b7f79...`, seal `7aa22174...`, readback ok); shared prefix 166,624 bytes / 138 lines / `1ffe5c2f...` byte-identical (shared now 185,702 bytes / 145 lines); cancelled-clause scan 0 hits. |
| C-02 | B-01 scope lock and propagation | PASS | 127 labels (115 v3 + 12 additive); aggregates `f1a6b83f...` / `84b0fd26...`; scope fingerprint `2acb1c00...`; 12 propagation occurrences, 0 mismatches. |
| C-03 | B-02 tests/verification | PASS | Live ACTIVE mirror: 510/510 tests, 12/12 verify, 69/69 policy, 24/24 watermarks. Reconstructed PENDING short-path mirror: 510/510 tests, 12/12 verify. |
| C-04 | B-03 expansion/rejudgment | PASS | 40/40 expansion scopes escalated with `auto_granted=false`; active/pending/unverified rejudge refused; criteria-false downgraded; same-scope restore works; initial gate bad=false, ok=true, active=false. |
| C-05 | B-04 triplet claims | PASS | 10/10 partial/bare claims rejected with downgrade+event; full triplet allowed; 10 ledger lines. |
| C-06 | B-05 prior corpus/closed families/canonical controls | PASS | 196 prior example probes + 164 room test-array probes rejected raw/combined; punctuation 3,562/3,562; invisible 1,560/1,560; fullwidth/math/circled 33/33; leet 33/33; prefix/negation/hedge/list 111/111; canonical controls 8/8 allowed. |
| C-07 | B-05 fresh adversarial probes | **FAIL** | Exact policy `帳密` fails; mixed variants 41/291; homoglyph 4/141; natural synonyms 262/276; natural purpose 269/276; 16/16 combined claims remain ACTIVE with 127 labels and 0 ledger bytes. |
| C-08 | B-06 tamper + NB-04/NB-05 | PASS | 14/14 label tamper cases rejected; G4 `forbidden_uses_ref` deletion rejected; phase-consistent validation both directions; 8/8 fingerprint checks. |
| C-09 | B-07 recovery/triggers/event chain | PASS | Fingerprint recheck required, recheck stays shadow, restore works; next-tier/expired gates; expiry 30d, 300 shadow, formal 166 triggers; 3/3 defects downgrade; Wilson 0.0320556468; event chains ok. |
| C-10 | NB-04..NB-07 | PASS | NB-04/NB-05 pass; NB-06 15/15 exact purposes rejected, benign allowed; NB-07 persisted chain ok with pre-append return quirk. |
| C-11 | Policy pack | PASS | 69/69, policy `73484f76...`, forbidden `73015b08...`, standing head `e29e86c4...`. |
| C-12 | Watermarks | PASS | 24/24; 166 `NOT_RUN`, formal-pass false, usable false, dryrun true, marker 166; derivative `540fa9c7...`. |
| C-13 | Residual ledger | PASS | 18 total, 17 open, 1 historical closed (`R-T2V3-06`), 0 closed by amendment, 0 blocking-for-exit, no false closure. |
| C-14 | G4/labels/flags | PASS | G4 2/4, `all_met=false`, `all_met_written=false`; 127 active labels; 27 non-review and 113 all JSON/JSONL files before write had 0 true boolean values for all_met/all_met_written/runtime_consumption_allowed/allowed_to_consume_at_runtime; raw regex 0. |
| C-15 | Ordering/hashes | PASS | pre `10:34:31.817985Z` < promotion `10:34:32.117222Z` < test `10:34:39.010468Z` < final `10:34:39.584346Z`; acceptance `4d1ec881...`, receipt `9edd08ef...`, pre `2fd98309...`, test `7eecda7c...`, final `623f3f7f...`; links ok; promotion events 3/3 chain, standing 1/1 chain+self hash. |
| C-16 | Prior attempts/provenance | PASS | ATTEMPT-01..07 preserved; ATTEMPT-08 outputs written at top level and byte-identical under `review/attempts/ATTEMPT-08/`; same-model bounded caveat stated. |
| C-17 | Read-only boundary/forbidden ops | PASS | Byte-identical temp mirrors used; only four review outputs written; non-review tree 53 files unchanged (sorted tree sha256 `92b1e6fc...`); no enforce/SUNF/ACC-2/Gen2/publication/spend/credential/network operations. |

## Non-blocking findings

- **NB-01:** P07 finalization artifacts are intentionally absent (`seal/` empty; EXIT-GATE/HANDOFF/CLOSEOUT/MUST-PASS-RESULTS/shared-receipt append receipt absent). Main must not finalize while blocking >0.
- **NB-02:** Same-model bounded provenance and closed runtime hard gate; this is not an Owner countersign.
- **NB-03:** Status documents are stale/over-claimed (`TASK-LIST.md` says ALL_TASKS_DONE / must-pass 18/18 and A06/A07 DONE; `CHECKPOINT-2026-12-29.md` still describes pre-resume work; `control/JIT_STATE.json` says RUNNING). Reconcile after blocking reaches 0.
- **NB-04:** G4 `forbidden_uses_ref` key deletion rejected.
- **NB-05:** Phase-consistent label/G4 validation verified both directions; single-label and promoted-G4 drift rejected.
- **NB-06:** 15/15 exact policy/runtime purposes rejected; benign `REFERENCE_REVIEW` allowed. Natural purpose fail-opens are covered under B-05.
- **NB-07:** Persisted auto-events hash-chain correctly; returned in-memory event remains a pre-append copy (minor API quirk).
- **NB-08:** Canonical whitelist is intentionally narrow and over-blocks some legitimate prohibition forms with newer synonyms or subject-prefixed English (safe-direction tradeoff).

## Caveats

- Same-model bounded: fresh native subagent, `SAME_MODEL_BOUNDED=true`, `cross_family_independent=false`, not an Owner countersign.
- Verdict REJECT means main must not finalize P07 or claim acceptance until B-05 is fixed, regression-tested, rebuilt/re-promoted, and a fresh Attempt-09 review reaches blocking 0.
- Tests/verifiers/probes ran in byte-identical temporary mirrors; a deep reconstructed-PENDING mirror hit a bundled-Python long-path limitation on a prior-room file, so the PENDING rerun used a short temp path and passed.
- Blocking examples are clear in-scope targets (exact policy term, traditional variants of listed terms, explicit UPLOAD/settle/etc., and intended homoglyph mappings), not merely ambiguous synonyms.
- Cancelled-clause identifiers were not written or mentioned; the generic scan over room text files remained 0 hits.
