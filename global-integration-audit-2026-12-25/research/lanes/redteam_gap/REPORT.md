# Redteam Gap & Source Reverse Audit｜SUNF v3 × E12 v1.0.0-candidate

**Lane**：`lane-redteam-verification`（唯讀研究；唯一寫入目錄為本 `redteam_gap\`）  
**日期**：2026-12-25（Asia/Taipei）  
**Claim ceiling**：`TEST_ENV_ONLY`／`host_authenticity_verified=false`／`formal_qualification=false`／`production_release=false`  
**本檔性質**：adversarial / destructive-gap、來源反向、飄移與過度宣稱、整合回歸、需求覆蓋與紅隊反例之審查報告；不是產品 qualification、Owner ACK、J5、Runtime 驗收或 release。

---

## 0. 執行摘要與最嚴重阻斷

本次以 CANONICAL PLAN v2.0-upgraded（440 行／53,552 bytes／SHA-256 `6a8f309f...b3b69`）為骨架，對《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》v3（123,372 bytes／1,062 行）與《E12-CRE × E12-KAF_工程整合藍圖》v1.0.0-candidate（80,064 bytes／813 行）進行對抗式審查。實跑既有 harness 測試：SUNF `103` tests OK、E12 `86` tests OK；但這兩組綠燈主要是**單一契約物件的正向與負向單元測試**，不是跨文件、跨登錄、跨作用邊界的端到端保證。因此「103/86 tests PASS」不能推出「v3/E12 已完整審查」或「全部 gap 已關閉」。

本 lane 共登錄 **29 個 gap，其中 12 個 BLOCKER、16 個 HIGH、1 個 MEDIUM**。最嚴重的五個 blocker 為：

1. **G-RT-01｜E12 HandoffEnvelope v1 與 SUNF v3 strict Handoff 不相容**：E12 schema 少了 `aes_manifest_ref`、`subject_digest`、`scope_digest`、`contract_versions`、`requested_authority`、`issued_at`/`expires_at`；若把 v3 必要欄位補上，E12 `validate_example` 直接回 `ADDITIONAL_PROPERTY:aes_manifest_ref`。這使「KAF→SUNF strict typed handoff」在 E12 的機檢層無法成立。
2. **G-RT-02｜四軸證據 gate 可被非抵抗／未完成／不一致證據偽裝成 SUPPORTED**：E12 範例本身即有 `challenge_required=true`、`challenge=UNRESOLVED`、`maturity=SUPPORTED`，`validate_example` 仍回 `ok=true`；另以 `provenance=NOT_PERFORMED`、或 `independence=CONFLICTED + semantic_alignment=MISMATCH` 變異，也都通過 `validate_evidence_claim`。這直接違反「四軸不得平均抵銷、任一硬 gate false 即 HOLD/FAIL_CLOSED」。
3. **G-RT-03｜E12 EffectReceipt 可把 NOT_APPLIED 記成 ACCEPTED 且無 reconcile 證據**：`status=NOT_APPLIED, disposition=ACCEPTED, reconcile_ref=null, readback_digest=null, retry_count=0` 經 `validate_example` 仍為 `ok=true`；APPLIED 也可只放任意 digest 與任意 `actual_outcome`，沒有 provider receipt、readback ref/time、idempotency/payload/scope binding。
4. **G-RT-04｜SUNF effect 對帳未綁 actual readback digest，且 idempotency 衝突是 caller-conditional**：`observed_digest=000...`、`readback_digest=111...` 仍回 `APPLIED_VERIFIED`；UNKNOWN 即使缺 `reconcile_evidence_ref` 也直接 SAFE_HOLD；同 key 異 payload 只有呼叫端自願傳入 `prior_applied` 才會 QUARANTINE，無持久 ledger 查核。
5. **G-RT-05｜KAF single registry、append-only、revision monotonic、collision QUARANTINE、stale propagation 未被 registry-level harness 強制**：`validate_kaf_record` 只驗單筆欄位。同 `record_id + revision=1` 但不同 `content_digest` 的兩筆都各別通過；revision 3 搭配任意 parent digest 也通過；STALE 只要任意非空 reason 就通過。無 ledger、無 typed-edge 端點/版本/digest 驗證、無撤回事件、無下游 stale closure 的 KAF 實作。

> 其餘 blocker：grant/scope_class 可繞過（G-RT-06）、Gate/Qualification/Release AND 不完整且接受 legacy issuer（G-RT-07）、LKG digest/ref 未綁（G-RT-08）、HY 狀態與 HQMCF namespace 對 KAF schema 不相容（G-RT-09）、toolchain live binding 未被 v3 verifier 檢查且 E12 只讀靜態收據（G-RT-10）、34/34 acceptance refs 全部斷鏈（G-RT-11）、source manifest 刪除核心來源不會被抓（G-RT-12）。

---

## 1. 審查方法、邊界與可重現命令

- 只讀來源、前 RUN、兩份目標藍圖、CANONICAL PLAN、相關討論與 harness；未執行來源礦／資料庫／HY-LTK_Workspace 程式，未讀取私有憑證，未上網，未寫入本 lane 以外檔案。
- 實跑（`python -B`，避免寫入 `__pycache__`）：
  - `python -B -X utf8 -m unittest -v test_sunf_gate` → **Ran 103 tests ... OK**
  - `python -B -X utf8 -m unittest -v test_e12_gate` → **Ran 86 tests ... OK**
  - 以 in-memory Python import 呼叫 `sunf_gate.py`／`e12_gate.py` 的 pure functions，對下列反例做觀測；未呼叫會寫出 `assurance/*-verify.json` 的 verifier main。
- 明確限制：
  - 沒有重跑 `sunf_verify.py`／`e12_verify.py` 的 main，因其會寫入本 lane 以外的 assurance 檔；只做原始碼與現有收據的靜態/重算比對。
  - 沒有執行實際 SUNF Runtime、AES grant/effect 實機、Hy-LTK／HQMCF 測試、A0–A4、Owner ACK 或任何外部 qualification。
  - 所有「通過」只指本 lane 的本地結構探針，仍是 `TEST_ENV_ONLY`。

---

## 2. 破壞性缺漏（destructive omission）總表

| # | 核心不變量／gate | 文件宣告 | 現有 schema / verifier / harness 實際抓取 | 判定 |
|---|---|---|---|---|
| 1 | 上位六層反轉 | CANONICAL 04、E12/HIERARCHY | E12 `validate_hierarchy` 抓反轉；SUNF `validate_authority_stack` 抓 rank/doc 反轉；但 `precedence_scope`、缺 schema_version/kind 的直接呼叫可漏 | 部分覆蓋；G-RT-13（direct semantic） |
| 2 | 第二 authority／legacy ECP/TQAEP／AES 功能承接 | v3 §4、§7.6；E12 §0.1/§04 | `validate_legacy_alias` 抓 primary/parallel/owner；但 GateReceipt 的 `issuer_authority='TQAEP'` 通過，E12 Handoff `from_domain='ONE_ECP'` 通過，反錨定只查 3 個標題字串 | **G-RT-07／G-RT-22** |
| 3 | Handoff `authority_granted=false` | v3 §5.2/5.5；E12 §5.2 | 兩邊的 semantic validator 都抓 true；schema const 也抓 int 0/1；但 E12 schema 缺 v3 必要 binding 欄位，fake `aes_manifest_ref` 在無 known list 時通過 | **G-RT-01／G-RT-13** |
| 4 | unknown grants 拒收 | v3 §6.2；E12 §5.2 | 無 Grant schema；`admit_effect` 不拒 extra fields；grant 夾 `parallel_authority=true`、`scope_class=ENGINEERING_BUILD` 仍 ALLOW；grant 可省略 optional `lease_ref` 而 ALLOW | **G-RT-06** |
| 5 | Effect UNKNOWN／APPLIED 無 readback／NOT_APPLIED retry／同鍵異 payload | v3 §6.4；E12 §5.2 | SUNF：APPLIED 缺 readback 會 SAFE_HOLD、UNKNOWN 不重試、NOT_APPLIED attempt=2 SAFE_HOLD；但 digest 不相等仍 APPLIED_VERIFIED、UNKNOWN 不要求 evidence、idempotency 要 caller 給 prior。E12：NOT_APPLIED 可 disposition=ACCEPTED/reconcile=null，APPLIED 可只有任意 digest/outcome | **G-RT-03／G-RT-04** |
| 6 | self-issued gate／reviewer≠maker | v3 §7.2/7.4；E12 §5.2 | SUNF `validate_gate_receipt`／`validate_qualification` 抓 issuer==author、reviewer context==maker、缺 exact cases；E12 無 GateReceipt/QualificationReceipt definitions；`issuer_authority` 可 TQAEP、fake `aes_verify_accept_ref`/`pa_assure_ref` 通過、`issued_at` 缺直接呼叫可漏 | **G-RT-07** |
| 7 | 四軸不平均抵銷 | v3 §7.3；CANONICAL §04；E12 REQ-KAF-021 | E12 只拒 `semantic_alignment=VERIFIED` 無 quote 與 SUPPORTED+provenance=MISSING；challenge_required=true+UNRESOLVED、provenance=NOT_PERFORMED、independence=CONFLICTED+semantic=MISMATCH 搭配 SUPPORTED 全通過 | **G-RT-02** |
| 8 | Release AND＋Owner ACK | v3 §7.5；CANONICAL §03；E12 §5.5 | SUNF `evaluate_release` 抓 6 個 gate missing/duplicate/unknown、bool/int、Owner ACK false/subject/scope/mismatch、local marker；但不檢查 NoBlockingCR/NoStale、receipt_ref 真偽、缺 release_scope/decided_at；E12 無 ReleaseDecision schema | **G-RT-07** |
| 9 | LKG／Revoke／STALE | v3 §8；E12 §5.2/§6.5 | SUNF `validate_lkg` 只驗欄位存在/格式；範例本身 `manifest_digest=000...` 與 `restore_readback_digest=111...` 不相等仍回 `ok=[]`，refs 全不存在仍通過；`stale_closure` 僅純圖 helper，未接 KAF／receipt；E12 無 revoke_ref、INVALIDATION_EVENT 或 stale propagation 機檢 | **G-RT-05／G-RT-08** |
| 10 | D0–D7／IR0–IR4／IR4 bridge | E12 §6.6；SUNF §10.2 | E12 抓 D8、ir_level bool/5、candidate_only false、IR4 缺任一 ref；但 D0+IR4+dummy refs 可過，橋接是否 approved、CP/TP/TNI、獨立審查身分均不驗 | **G-RT-19** |
| 11 | AFC 三元組 | E12 §6.8 | Schema 有 algorithm_ref/function_refs/code_refs，但無 semantic validator；dummy refs 通過；schema 強迫 function/code 非空、無 `asset_key`/stable_id/profile/revision/digest 綁定 | **G-RT-20** |
| 12 | Navigator 六決策 | E12 §6.7 | enum 與 4 個基本負例有測；但 EXTEND 可無 selected_assets/negative evidence、REUSE 可選 `NOT_QUALIFIED` 假資產，無 adapter scope/version 或 qualification 檢查 | **G-RT-18** |
| 13 | KAF single registry／append-only／parent_digest／revision monotonic／quarantine／stale | CANONICAL §03；v3 §9.4；E12 §6.2–6.5 | 僅單筆 shape：rev1 parent null、rev>1 parent nonempty、狀態必填 ref；無 registry ledger、parent 對前版 digest、revision 單調、同鍵異 digest QUARANTINE、typed edge、stale closure | **G-RT-05** |
| 14 | HY workspace 隔離 | E12 §07 | `hy-ltk-absorb-map.json` 只驗狀態/ facet 數/ 5796/770325182/ public commit；KAF schema 無 `rights_ref`、`access_scope`、`revoke_ref`，不能機檢「private 0 入庫」；HY facet 使用非法 KAF 狀態 | **G-RT-09／G-RT-15** |
| 15 | HQMCF FAIL-CLOSED | CANONICAL U-ADR-08；v3 §10.3；E12 §11 | 只在文件/文字 token 與 CR register；無 profile-status schema、無 gate boolean、無 verifier 檢 `HQMCF FAIL-CLOSED` | **G-RT-16** |
| 16 | A0–A4 NOT_RUN | CANONICAL §04；v3 §13.1；E12 §10 | `evaluation-arms.json` 的 status 與 claim_ceiling 被兩 verifier 檢查；但 prose/claims 可寫改善率且不被掃描，report-audit/JIT 仍由 JSON 自證 | **G-RT-17** |
| 17 | 無降級／無過度宣稱 | 兩藍圖 claim ceiling | 文件頭與 CR/HOLD 大多誠實；但機器可讀 MaturityClaim 可把 LOCAL_CANDIDATE_CLOSURE 的 allowed_claim 寫成 `FORMALLY QUALIFIED PRODUCTION RELEASE` 仍通過；E12 verify receipt 的藍圖 bytes 落後現檔 | **G-RT-21／G-RT-29** |
| 18 | toolchain live binding | v3 標題列；E12 §12.1 | v3 `sunf_verify.py` 完全沒有 toolchain check；E12 `e12_verify.py` 只比對靜態 receipt JSON，未重跑 doctor/版本/樹 digest | **G-RT-10** |
| 19 | 16 契約／24 不變量覆蓋 | v3 §9、§14；E12 §5.3 | 條文/數字引用存在；v3 schema 僅 13 defs，多數 16 契約無 schema；24 不變量無 machine mapping/AND 陣列；blueprint token 檢查不能證覆蓋 | **G-RT-28** |
| 20 | source manifest／來源刪除 | v3 §1.2、§15；E12 §2.2 | v3 verifier 只重算 manifest 內列出的檔案，不要求必要來源存在；刪核心來源與 manifest 列可讓其仍 `ok=true`；E12 inventory 重算另有檔案集合比對 | **G-RT-12** |

### 2.1 正向結果（避免把已抓住的錯誤誤報成全然沒測）

- SUNF `validate_authority_stack` 會拒 rank 交換、bool rank、少於 6 筆。
- `validate_legacy_alias` 會拒 ECP primary true／parallel true／owner 非 AES／bad location。
- `validate_handoff` 會拒 `authority_granted=true`、內嵌 grant/lease、缺 `aes_manifest_ref`（schema 結合時）、缺 records、legacy ontology、過期、同域、未知 mapped type、extra field。
- `admit_effect` 會拒 grant 缺 mission/scope/payload/idempotency、revoked/expired、self-issued、scope expansion、未授權 attempt 2、bool attempt；`reconcile_effect` 會拒 APPLIED 無 readback/provider/digest/time（但上述 digest 不相等缺口仍在）。
- `validate_gate_receipt` 會拒 self-review context、issuer==author、reviewer authority 非唯讀、case mismatch、skipped、blocking、expired、local-only status。
- `evaluate_release` 會拒 gate missing/duplicate/unknown、非 bool true、owner_ack false、ack digest mismatch、local marker true。
- `validate_lkg` 會拒 status 非 LKG、restore_tested false、空必要 ref、壞 scope digest。
- E12 `validate_kaf_record` 會拒非法 state/asset、authority_granted true、QUALIFIED 缺 qualification_ref、STALE 缺 reason、REJECTED 缺 ref、SUPERSEDED 缺 successor、rev1 有 parent、rev>1 無 parent。
- E12 `validate_compile_record` 會拒 D8、ir5、bool ir_level、candidate_only false、IR4 缺任一 ref。
- E12 `validate_navigator` 會拒非法決策、REUSE 無 asset、REJECT 無理由、RESEARCH 選 asset。
- 兩 verifier 都檢查 A0–A4 五臂 `NOT_RUN`；E12 檢查 11 個 require 欄位/13 definitions/103/86 等 token 與 bundle hash；SUNF 檢查 bundle、DAG 無環、JIT O1b/O3b/O6、schema v3 與 clean-room 標題字串。

---

## 3. 來源反向檢查（source reverse）

### 3.1 檢查方法與覆蓋

- 以兩藍圖 Appendix A 的 52 列（SUNF v3 27 列＋E12 v1 25 列）為主要清冊，逐列抽取 `file:line`／`§` locator、解析至 workspace 實際檔案，檢查：
  1. 檔案是否存在；
  2. 行號是否在檔案行數內；
  3. 引文/命題是否由所指原文支持；
  4. 章節 shorthand（`同 CANONICAL :201`、`同 v3 :685-691`）是否指向正確父文件；
  5. 重要數字是否與現況重算一致。
- 另抽樣檢查正文中的 `SUNF...:`、`CANONICAL...:`、`E12-CRE...:`、HY closeout/handoff/rights、AES Python 行號引用。

### 3.2 發現：broken / stale / ambiguous

| ID | 類型 | 位置 | 實際狀況 | 判定 |
|---|---|---|---|---|
| SR-01 | broken（行號超出檔案） | E12 藍圖 L446、L454、L781 與 `examples/maturity-claim.json` L14 引 `E12-CRE_Workspace/HY-LTK_Workspace/CLOSEOUT.md:1-12` | 該檔只有 **11 行**；L11 是未完成清單，L12 不存在。L1-L11 實質支持「LOCAL_CANDIDATE...／未完成」，但 `:1-12` 為越界 stale locator。 | broken（藍圖 3 次、example 1 次；unique locator 1） |
| SR-02 | stale / misaligned | E12 藍圖 L446 以 `docs/final-v1.1.2-r3/CLOSEOUT_v1.1.2-r3.md:11-12` 支持「v1.1.2-r3 / v114（2026-12-14）」 | L11-L12 實際是「正式 HC、L3–L5、CKRS runtime、SWOF scope 仍未宣稱完成」；版本/日期在 L1-L5（v114、2026-12-14、v1.1.2 r3）。行號存在但不支持該命題。 | stale（1 次） |
| SR-03 | ambiguous | E12 藍圖 L94 以 `CLOSEOUT_v1.1.2-r3.md:§2` 支持「HY-LTK 私有語料與可執行供應鏈風險」 | §2 是「已升格為主用的項目」，列 public CLI/ledger 等；真正支持 private/credentials 不外流的是 `control/rights_policy.md:5-9`（同列已引）。§2 對供應鏈風險最多是間接，且未明示 rights/secret 禁令。 | ambiguous（1 次） |
| SR-04 | numeric drift | E12 藍圖 L147 寫 `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/` **83 檔／723,040 bytes** | 現況重算為 **82 檔／723,040 bytes**；SUNF v3 L97 也寫 82；bytes 相同、檔數差 1。 | stale numeric（1 次） |
| SR-05 | baseline drift | CANONICAL L19/L66 寫 `source/` **64 檔／35,128,846 bytes** | 現況磁碟重算為 **65 檔／36,542,820 bytes（64 unique SHA）**；v3 L96、E12 L146 已更新為 65/36,542,820；CANONICAL 是較早期快照，未改 bytes，但若引用為「現況」會 stale。 | stale baseline（2 次；非目標藍圖新錯誤） |
| SR-06 | receipt drift | E12 `assurance/e12-verify.json` 的 `blueprint_complete_required_tokens.detail.bytes=79251`，生成時間 2026-12-25T05:20:50Z；現行藍圖為 **80,064 bytes**（813 行，bundle 也記 80,064），v3 `sunf-verify.json` 則與現檔一致 | 同一個 `ok=true` receipt 不能由目前檔案與目前 `e12_verify.py` 重出（若讀現檔應記 80064）；顯示 receipt 可能來自其他 revision/worktree 或被複製。 | stale receipt（1 次，非 citation） |

**broken/stale citation 數量（結案）**：

- 唯一 locator：**2 個 broken/stale**（`CLOSEOUT.md:1-12` 越界；`CLOSEOUT_v1.1.2-r3.md:11-12` 對版本命題 misaligned），另 **1 個 ambiguous**（`CLOSEOUT_v1.1.2-r3.md:§2`）。
- 藍圖中發生次數：**4 次 broken/stale**（L446、L454、L781 的 `CLOSEOUT.md:1-12` 共 3 次；L446 的 `:11-12` 1 次），另 example 1 次。
- 另有 **1 個 numeric drift**（E12 83 vs 82）與 **1 個 baseline drift**（CANONICAL 64 vs 65）。

### 3.3 已核實的關鍵數字與引用

| 項目 | 藍圖說法 | 本 lane 重算／判讀 |
|---|---|---|
| SUNF v3 藍圖 | 123,372 bytes／1,062 行 | 實際 123,372 bytes／1,062 行，SHA `4e5cd76c...c312` |
| E12 藍圖 | 80,064 bytes／813 行（bundle） | 實際 80,064 bytes／813 行，SHA `daff5a31...96115` |
| CANONICAL | 53,552 bytes／440 行／SHA `6a8f...b3b69` | 實際一致 |
| SUNF 16 契約 | `SUNF...:14429-14446` | 原文 L14429-14446 為表頭＋16 列契約，支持 |
| SUNF 24 不變量 | `SUNF...:14527-14550` | 原文 L14527-14550 為 INV-01..INV-24，支持 |
| SUNF 7 項 Permit AND | L14552-L14567 | 原文 L14556-L14567 七項硬 AND，支持 |
| 四軸驗收 | L14754-L14763 | 原文 L14758-L14763 四軸＋「不得以平均分數互相抵銷」，支持 |
| Release 公式 | L14804-L14815 | 原文 L14808-L14818 六項 AND＋MISSING/BLOCKED/NOT_RUN HOLD，支持 |
| SUNF 103 tests | 藍圖 L53、L939 | 本次 `python -B -m unittest -v test_sunf_gate` 實跑 103/103 OK |
| E12 86 tests | 藍圖 L55、L705、L738 | 本次 `python -B -m unittest -v test_e12_gate` 實跑 86/86 OK |
| HY workspace | 5,796 檔／770,325,182 bytes | 以 extended-length walk 重算一致（0 errors） |
| 資料庫 | 2,953 檔／407,955,505 bytes | 以 extended-length walk 重算一致（0 errors） |
| source | 65 檔／36,542,820 bytes／64 unique SHA | 檔案系統與 E12 source-inventory 一致；CANONICAL 的 64 是舊快照 |
| v2 run | 354 檔／1,804,837 bytes | 實際 v2 run 一致；v3 run 407 檔／2,214,219 bytes（係新增 v3 產物，非藍圖矛盾） |

- 附錄 A 的 52 列中，除上述 SR-01..03 與 numeric drift 外，檔案與行號皆存在；對高風險引用（SUNF 討論 14420-14572、E12 討論 418-447/1167-1181/1368-1374/1917/2774/2985/3030-3032/3157-3190、AES orchestrator/round_guard/stages_v1/v1_audit/assure 行號）逐段讀取，主命題均有原文支持。
- 但既有 CKRS `report-audit.json` 本身仍列 unresolved locators：SUNF 版 9 個、E12 版 10 個（如 `CLOSEOUT.md:1-12`、`rights_policy.md:5-9`、`CANONICAL_PLAN...:201` 等）。`sunf_verify`/`e12_verify` 只檢查 `invalid=[]` 或 `valid>=1`，**沒有把 unresolved 當阻斷**；因此「report-audit ok=true」不等於所有引文完成反向核對（G-RT-17／G-RT-26）。

---

## 4. 飄移、過度宣稱與狀態詞

### 4.1 觀測結果

- 兩份藍圖的**標題列與主要狀態宣告大致誠實**：均明示 `CANDIDATE`／`RECOMMENDED`、`TEST_ENV_ONLY`、`Owner ACK MISSING`、production `HOLD`／`FAIL-CLOSED`；v3 與 E12 都把 `AAT-01..10` 行為未跑、A0–A4 未跑、SUNF Runtime 未建列為 HOLD/CR，未見把 `TEST_ENV_ONLY` 直接寫成 `RELEASED` 或 `QUALIFIED` 的主張。
- 但以下位置構成**狀態詞或成熟度風險**：
  1. **G-RT-21**：`MaturityClaim` 只有 `maturity` enum + `allowed_claim` 自由文字；把 `allowed_claim` 寫成 `FORMALLY QUALIFIED PRODUCTION RELEASE` 仍通過 `validate_example`。這使「無降級／無過度宣稱」不是機器可檢不變量，只是文件自律。
  2. **G-RT-09**：HY-LTK 吸收表與 `hy-ltk-absorb-map.json` 使用 `SUPPORT_ONLY`（L58,L74）與 `QUARANTINED_CANDIDATE`（L66）作為 KAF facet state，但 KAF schema/gate 只允許 8 個 state（RAW/CANDIDATE/SUPPORTED/QUALIFIED/CONFLICTED/STALE/REJECTED/SUPERSEDED）；這是把 disposition 詞與 record state 詞未經治理 mapping 就混用，會使 HY 五 facet 無法按藍圖落成合法 KAF record。
  3. **G-RT-25／SR-04**：E12 L147 的 83 檔與現況 82 不符；CANONICAL 的 64 檔／35,128,846 與現況 65／36,542,820 不符（後者為 baseline 快照漂移）。
  4. **SR-06**：E12 `assurance/e12-verify.json` 的 blueprint bytes=79251 與現行 80064 不一致，`ok=true` 收據的 subject 已 stale。
  5. **未被驗證的 toolchain live claim**：v3 L12、E12 L700 都宣稱 doctor/CKRS live binding；v3 `sunf_verify` 無 toolchain check，E12 verifier 只讀取靜態 receipt，沒有在 verifier 當下重算 plugin tree 或重跑 doctor（G-RT-10）。
- 尚未看到 Owner ACK、K0、Frozen Oracle、名冊、rights、版本 freeze 被填成已核可；但兩藍圖與 E12 JSON 均正確保持 `OPEN_HOLD_DO_NOT_PROMOTE` 或 `HOLD`。這些缺口不是本 lane 可解除的，必須保留為 residual HOLD。

### 4.2 兩份藍圖彼此／CANONICAL 的衝突

1. **AES vs legacy ECP/TQAEP 的權威表述**：CANONICAL L22 仍把 `SUNF-VNMCE、ONE ECP／Native PEP、TQAEP` 列為「唯一 Runtime、作用、讀回、獨立驗收、LKG 與 Owner 升格權威」，並列 U-ADR-02（L32）不建第二 ECP/TQAEP；v3 §4–§7 則將 ECP/TQAEP 降為 alias，明定 AES 1.0.0 orchestrator/RoundGuard/stages_v1/v1_audit＋PA 為唯一功能承接（v3 L232-238, L294-296, L483-490）。E12 §0.2 宣稱「直接承接 CANONICAL §03」，但未明確標示此處以 v3 功能承接覆寫 CANONICAL 舊 authority 列法。這是**文件法位與權威映射的衝突**，需 Main 在 remediated edition 明確加註「v3 上位契約對 CANONICAL §1/§2 的 authority 修正」與 crosswalk，否則後續 AI 會同時讀到兩套矛盾 authority。
2. **Handoff schema 版本衝突**：v3 `HandoffEnvelope` v3 有 22 個必要欄位（L331-352）含 `aes_manifest_ref`、subject/scope digests、contract_versions、requested_authority、issued/expires；E12 `HandoffEnvelope` schema_version=1 只有 12 個欄位且把 lack 這些 v3 欄位；E12 藍圖 L303 卻要求 `aes_manifest_ref` 等（G-RT-01）。這是升級回歸：上位 v3 已補的契約，在下位 E12 schema 被降回舊 shape。
3. **KAF state 名冊衝突**：E12 §6.2/§7.3 的 facet mapping 與 `hy-ltk-absorb-map.json` 用 `SUPPORT_ONLY`／`QUARANTINED_CANDIDATE`，與 schema/gate 8-state enum 衝突；`HQMCF-QFC`（E12 schema）與 `hqmcf-qfc-mcf`（CANONICAL L271、v3 L43/L718）命名亦不一致（G-RT-09）。
4. **16 契約 vs 13 definitions**：v3 §9.1 明列 16 契約，但 schema 只有 13 definitions，且與 16 契約直接對應者僅 `EffectIntent`/`EffectReceipt`/`QualificationReceipt`（其餘大多以泛用 envelope 或 prose 表示），v3 §14.2 CR-BP-09 與 E12 CR-KAF-06 自承未凍結；harness 只檢查 `len(defs)>=13` 與 tokens 16/24，不檢查 16→schema映射（G-RT-28）。
5. **Release 公式 vs ReleaseDecision schema**：v3 L538-549 的 ReleaseCandidate 含 `NoBlockingCR ∧ NoStale`，但 v3 `ReleaseDecision` schema/`evaluate_release` 只有 6 個 gate 與 owner_ack/local marker，無 NoBlockingCR/NoStale 欄位（G-RT-07）。

---

## 5. 整合／升級回歸與需求→桌面→harness→test→evidence 斷鏈

### 5.1 新名詞而無治理映射

- `SUPPORT_ONLY`（原 SourceDisposition 的處置 enum）被拿去當 KAF facet `state`；`QUARANTINED_CANDIDATE` 是新造的施作狀態，未進 `RECORD_STATES`、未映射 disposition→state、也未進 `validate_kaf_record`。
- `HQMCF-QFC`（E12 schema） vs `hqmcf-qfc-mcf`（CANONICAL/v3 namespace）未建 alias/governance mapping。
- `EffectAttemptRecord`（v3 有）、`EffectReceipt`（E12 另一套 11 欄簡化版）、`HandoffEnvelope`（v1/v3 同名異義）共用相同 `kind` 名卻 required fields 不同；沒有任何版本協商或 canonical adapter 定義，讀取者只看 `kind` 會混淆兩套 schema。
- `AAT-01..10` 只有文件 ID 與 3 個 legacy heading 靜態檢查；`sunf_verify` 不執行 AAT 行為，v3 L875 也誠實承認 `AAT-01..10` 全部未跑（G-RT-22）。這不是隱藏缺口，但必須避免把「定義存在」寫成「AAT 已通過」。

### 5.2 舊決策被靜默降級／丟棄

- CANONICAL §03 的「四軸不得平均／硬 AND」「NoBlockingCR ∧ NoStale」「KAF append-only/revision monotonic/QUARANTINE/stale closure」在兩 verifier 沒有完整的 machine gate：SUNF 只保留部分 effect/OR 6 gates；E12 只保留 shape-level KAF/claim/effect 規則。
- CANONICAL §03-§04 的 16 contracts/24 invariants 仍只以 prose 與 token 存在，未成 schema/gate matrix。
- `RUNTIME_EFFECT` vs `ENGINEERING_BUILD` scope_class 分帳在 v3 L296 被寫為硬規則，但沒有 `scope_class` 欄位、grant schema 或任何 verifier 檢查；這是升級後最容易被降級的治理決策（G-RT-06）。

### 5.3 需求鏈斷鏈

- **需求→驗收（硬斷）**：`requirements.json` 34 條全部以 `acceptance_refs: ["AC--KAF-00N"]`（兩個 hyphen）記錄（首例 L19），`intent-traceability.json` 則全為 `AC-KAF-00N`（首例 L17）；34/34 不相等。`e12_verify.py:54-55` 只檢查 goals/requirements/work_packages 數量與 DAG，不檢查 acceptance_refs 對齊，故 receipt 仍 `ok=true`（G-RT-11／G-RT-23）。
- **需求→WP→evidence**：`intent-traceability.json` 每列有 goal_ids/work_packages/acceptance_ref，但沒有 harness 驗證 WP 是否存在、goal 是否存在、acceptance 是否有對應 receipt 或 test；只是 JSON 自述。
- **Harness→evidence**：`e12_verify.py` 依賴多個 `assurance/*.json`（secret scan、e12-verify、toolchain、JIT、report-audit）不是重算結果；`sunf_verify.py` 的 JIT/O6/report-audit/blueprint tokens 也是讀 JSON / token 存在，不是重建流程收據。故「test PASS→verifier PASS→evidence ledger」在結構上可被 stale receipt 或文字 token 滿足（G-RT-14／G-RT-17／G-RT-29）。

---

## 6. 工具、技術、選型、工作流與開源項目覆蓋（lane 相關）

本次 lane 的任務聚焦破壞性缺漏與來源反向，不重做完整 TRC/工具選型研究；就兩藍圖與 harness 的可驗證性，仍發現：

- v3/E12 對工具選型有高度文件覆蓋（E12 §1.6 L122-136：Git/Markdown/JSON、SQLite+FTS5、QMD candidate、Tree-sitter/ctags/SCIP、Parquet+DuckDB、Docling/GROBID/TEI、NetworkX/GraphRAG、Python unittest；SUNF §11.2 L795-797 列演算法選型原則並要求 pin/license/TRC/rollback）。但**選型覆蓋不是機檢覆蓋**：沒有 schema/verifier 驗證「工具具名、版本 pin、license、TRC 狀態、替代方案、回退」；`e12-verify` 只檢查 toolchain 版本 JSON 與 secret scan，不檢查 QMD/Tree-sitter/SCIP/DuckDB/GraphRAG 等選型的實際安裝或資格。
- **防降級**：E12 明文「GraphRAG 不預設」「QMD 本次未啟用」「候選不得升格」（L128-136, L68-82, L720），屬於誠實邊界；但 harness 無法阻止未來把 `Candidate` 工具/模型寫成 `QUALIFIED`，除非新增 TRC/工具狀態 schema 與 negative tests。
- **開源項目具名**：在兩藍圖中可見 Git、SQLite/FTS5、QMD、Tree-sitter、ctags、SCIP、Parquet、DuckDB、Docling、GROBID、TEI、NetworkX、GraphRAG、Python unittest；未見任何 agent/harness 宣稱它們已安裝、已授權或已 qualification。本次只能判定為「文件具名、候選狀態」，不能判定為「已覆蓋、已採用、已 qualification」。
- **工作流**：JIT O0–O8、O1b/O3b/O6、KAF-W00–W19、M0–M6、SUNF WP00–15 均在文件/JSON 中；但 `sunf_verify` 只檢查 JIT 節點字串 DONE 和 `triggered`，不驗證節點產物引用存在或 O4 gap 的原始證據；`e12_verify` 檢查 JIT status COMPLETE 與 lane 檔存在，不驗證每份 lane 內容/quote 真實。因此 work flow 覆蓋是「欄位/檔案存在」，不是「端到端已執行」。
- **本 lane 未越權做的事**：未執行/import 來源礦、資料庫、HY-LTK_Workspace 的程式；未檢查 `.pem` 內容；未上網查新工具版本；未修改任何 canonical 檔。

---

## 7. 紅隊反例集（摘要；完整見 `negative_cases.json`）

已製作並以 in-memory harness 探針覆核至少 20 個 mutation（實際檔登錄 36 個以上），分佈如下：

- **Authority/legacy/ontology**：authority rank swap（被抓）、bool rank（被抓）、`precedence_scope=REVERSED`（漏）、缺 schema_version/kind 直接 validator（漏）、legacy alias primary true（被抓）、Gate `issuer_authority=TQAEP`（漏）、legacy `from_domain=ONE_ECP`（漏）。
- **Handoff**：`authority_granted=true`（被抓）、fake `aes_manifest_ref` 無 known list（漏）、non-object contract_versions（語意漏／schema會抓）、impossible date（漏）、duplicate mapped types（語意漏／schema會抓）、E12 add v3 field（被 E12 schema 拒，證明版本衝突）。
- **Execution/effect**：may_effect=false（ALLOW，漏）、grant extra parallel_authority/scope_class（ALLOW，漏）、grant 省略 lease_ref（ALLOW，漏）、APPLIED digest mismatch（APPLIED_VERIFIED，漏）、UNKNOWN 無 evidence（仍 SAFE_HOLD，漏 evidence gate）、NOT_APPLIED attempt=0（RETRY_ALLOWED_ONCE，direct 漏）、E12 NOT_APPLIED+ACCEPTED（ok=true，漏）、E12 APPLIED minimal（ok=true，漏）。
- **Gate/qualification/release/LKG**：self-review context（被抓）、issuer==author（被抓）、issuer_authority=TQAEP（漏）、missing issued_at direct（漏）、qual fake refs（漏）、release missing required gate（被抓）、owner_ack false（被抓）、release missing release_scope/decided_at（eligible，漏）、LKG manifest vs readback mismatch + fake refs（ok，漏）、restore_tested false（被抓）。
- **KAF/CTFE/Navigator/AFC/evidence**：same id+rev diff digest（各自通過，漏 registry collision）、rev3 arbitrary parent（漏）、stale arbitrary reason（漏）、HY `SUPPORT_ONLY` record（KAF_STATE_INVALID，證明藍圖 mapping 壞）、claim challenge unresolved+required+SUPPORTED（ok，漏）、claim provenance NOT_PERFORMED+SUPPORTED（漏）、claim conflict+mismatch+SUPPORTED（漏）、IR4 missing bridge（被抓）、D0+IR4 dummy refs（ok，漏）、Navigator invalid AUTO_BUILD（被抓）、EXTEND empty evidence（ok，漏）、REUSE dummy asset（ok，漏）、AFC dummy refs（ok，漏）、maturity allowed_claim overclaim（ok，漏）、work package overlapping write scopes（ok，漏）、schema `allOf` unsupported 被忽略（漏）。

所有 mutation 的期望處置、oracle、受影響需求、實際觀測均列於 `negative_cases.json`；探針只證明目前 harness 行為，不構成正式驗收。

---

## 8. Gap ledger（29 個；詳細欄位見 `gaps.json`）

### BLOCKER（12）
- G-RT-01 E12 HandoffEnvelope v1 與 SUNF v3 strict Handoff 不相容
- G-RT-02 四軸證據 SUPPORTED gate 可被 UNRESOLVED/NOT_PERFORMED/MISMATCH 證據繞過
- G-RT-03 E12 EffectReceipt NOT_APPLIED/APPLIED 安全欄位不完整
- G-RT-04 SUNF effect reconcile digest/UNKNOWN evidence/idempotency ledger 缺口
- G-RT-05 KAF append-only/revision/collision/stale registry-level 驗證缺失
- G-RT-06 Execution admission grant/scope_class/may_effect/unknown-field 繞過
- G-RT-07 Gate/Qualification/Release 的 legacy issuer、fake refs、NoBlockingCR/NoStale 與 E12 型別缺失
- G-RT-08 LKG digest/ref 未綁、revoke/stale 未接 KAF
- G-RT-09 HY facet 狀態與 HQMCF profile namespace 對 KAF schema 不相容
- G-RT-10 toolchain live binding 未被 v3 verifier 檢查、E12 僅靜態 receipt
- G-RT-11 34/34 acceptance refs 斷鏈且未被 verifier 檢查
- G-RT-12 source manifest 核心來源刪除無法被 `sunf_verify` 抓取

### HIGH（16）
- G-RT-13 Handoff semantic 驗證 caller-conditional（fake manifest、日期 regex、legacy domain）
- G-RT-14 `sunf_verify` 只 schema 驗 examples、未整合 semantic gate
- G-RT-15 HY 隔離不可由 KAF schema 表示（無 rights_ref/access_scope/revoke_ref）
- G-RT-16 HQMCF FAIL-CLOSED/HY 候選狀態只存在文件 prose
- G-RT-17 A0–A4/報告過度宣稱與 report-audit unresolved 未被阻斷
- G-RT-18 Navigator 六決策的 EXTEND/REUSE 語意不完整
- G-RT-19 CTFE D0–D7/IR0–IR4 stage coherence 與 IR4 approved bridge/CP-TP-TNI/review 不詳
- G-RT-20 AFC 三元組/asset_key 與 semantic validator 缺失
- G-RT-21 MaturityClaim allowed_claim 可過度宣稱
- G-RT-22 Anti-anchoring/AAT 仍以靜態 token/3 headings 為主
- G-RT-23 requirements→goals→WP→acceptance→evidence 鏈未被 verifier 檢查
- G-RT-24 WorkPackage write_scope 可重疊，無互斥檢查
- G-RT-25 文件數字漂移（E12 83 vs 82、CANONICAL 64 vs 65）無一致性檢查
- G-RT-26 stale/broken citations 與 report-audit unresolved 未進入 verifier fail-closed
- G-RT-28 16 契約/24 不變量→schema/gate 覆蓋僅 13 defs 且無映射檢查
- G-RT-29 E12 `e12-verify.json` 藍圖 bytes 79,251 vs 現檔 80,064，receipt 與現況不同步

### MEDIUM（1）
- G-RT-27 `validate_json_schema_subset` 忽略 `allOf`/`anyOf`/`not` 等未實作關鍵字（未來 fail-open）

---

## 9. 修補優先序（Main canonical writer 下一步）

1. **先修 contract 封包與版本（P0）**：E12 直接採用或 wrap v3 `HandoffEnvelope`（不要同名異義），把 `aes_manifest_ref`、subject/scope digest、contract_versions、requested_authority、issued_at/expires_at 列入 required；若 E12 需要縮減，建 explicit canonical adapter 與版本命名。
2. **把文件不變量變成 machine gate（P0）**：四軸硬 AND（challenge_required、mismatch/conflicted、NOT_PERFORMED→不得 SUPPORTED）；EffectReceipt（APPLIED readback triple + digest equality + provider/ref/time；NOT_APPLIED→SAFE_HOLD/ONE_RETRY 且 reconcile_ref 非空）；LKG digest/ref 綁定；Release 加 NoBlockingCR/NoStale。
3. **建立 registry-level KAF verifier（P0）**：以 append-only event log + typed edges 驗證 revision 單調、parent 對前版 digest、同 id+rev 異 digest→QUARANTINE、stale/revoke closure；同時修正 HY state mapping（不要用 disposition 當 state）。
4. **修 scope/grant 與 toolchain（P0）**：新增 `ExecutionGrant` strict schema（含 scope_class/issuer/subject/lease/fencing/expiry/unknown-field deny）；`admit_effect` 檢 may_effect、lease_ref 必填或明定 nullable、subject/goal/oracle；`sunf_verify` 加 toolchain receipt 重算/必要版本檢查；E12 verifier 不信任靜態 receipt，改為重算或綁 digest。
5. **修 acceptance refs 與來源完整性（P0/P1）**：全量修正 `AC--KAF-*`→`AC-KAF-*`，新增需求-AC-WP-evidence 對齊 gate；v3 `source_manifest` 改 required source paths 白名單並重算存在性；把 broken/stale citations 修正、`CLOSEOUT.md:1-11`、`CLOSEOUT_v1.1.2-r3.md:1-5`，並將 unresolved locator 改成 HOLD。
6. **P1**：Navigator EXTEND/REUSE、IR4 approved bridge/CP-TP-TNI/獨立 reviewer、AFC identity、MaturityClaim allowed_claim、write_scope disjointness、schema subset validator unsupported keywords、E12 verify receipt 重新生成。
7. **驗收回歸**：加入 `negative_cases.json` 的每個 mutation 為 `unittest` 或 main verifier checks；只有新增測試確實抓錯、且每份 remediated blueprint/receipt 重算後，才可把相關 gap 從 OPEN 改為 CLOSED；formal qualification、Owner ACK、K0/Oracle/rights/名冊 freeze 仍保持 HOLD。

---

## 10. 最終誠實判決與殘餘 HOLD

本 lane 的結論是：**SUNF v3 與 E12 v1.0.0-candidate 在研究/規劃誠實度與正向負例覆蓋上有可觀基礎（103/86 tests 皆實跑通過、主要來源計數與多數引用可核、文件多處如實標 HOLD/NOT_RUN）；但以目前 schema/verifier/harness，尚不足以把兩份藍圖的關鍵不變量視為已強制、可拒絕破壞性缺漏的端到端契約。** 尤其 Handoff 版本衝突、四軸證據可被 SUPPORTED 繞過、Effect NOT_APPLIED/APPLIED 安全欄位缺漏、KAF registry-level 治理缺失與 34/34 acceptance refs 斷鏈，都是 Main 在進入任何 M3 垂直切片前必須先修的 BLOCKER。

本檔不宣稱：formal qualification、Owner ACK、K0/Oracle 凍結、名冊/rights freeze、SUNF Runtime 實作、actual provider readback、J5、host attestation、production L3/L5、production release、A0–A4 改善率或任何 AAT 全通過。所有本地結果皆為 **TEST_ENV_ONLY / STRUCTURAL_PASS_ONLY**；正式產品與 release 維持 **HOLD／FAIL-CLOSED**。
