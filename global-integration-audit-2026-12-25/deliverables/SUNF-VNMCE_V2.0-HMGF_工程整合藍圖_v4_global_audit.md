# SUNF-VNMCE V2.0-HMGF_工程整合藍圖（v4.0-global-audit-remediated）

> **GLOBAL AUDIT REMEDIATION EDITION**：本版為 2026-12-25 全域審查的可加性修補版，normative annex 見本檔末尾；v3 原檔 bytes 保留唯讀。所有本地驗證仍限 `TEST_ENV_ONLY / CANDIDATE / HOLD`；不得把本版當 Owner ACK、formal qualification、J5、host attestation 或 production release。

**Holonic Manifold Native Architecture｜v4.0-global-audit-remediated（v3 base × 全域原意保真／契約／工具／回歸修補）**

| 項目 | 內容 |
|---|---|
| Goal | `G-SUNF-HMGF-BLUEPRINT-V3-20261224` |
| Mission / Plan | `sunf-hmgf-blueprint-v3-20261224`／`P-SUNF-HMGF-BLUEPRINT-V3-R1` |
| 日期 | 2026-12-24（Asia/Taipei） |
| 主契約骨架 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`（440 行；SHA-256 `6a8f309f470de2f52223aca5631b2915286ab01549ea18384b9ca19ed13b3b69`） |
| 最高上位裁決 | **SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF 全域藍圖 ＞ 12-EDD 12經字典 ＞ 道德經第一思想 ＞ HQMCF-QFC V7.0-MCF**。次序只解文件法位，不混同權威域。 |
| 本地工具鏈 | AES `1.0.0`／AMBP `2026.12.23-r14`（bundle `3bfb9bf0…`）＋ CKRS `0.7.0`（official LF tree `0b37a6ee…`；prior split/LF observations 只作 lineage）＋ Blueprint Compiler `0.5.0`＋ FDE Stack `0.4.0`；doctor `ok=true`；live binding `VERIFIED_READBACK`；全部 local `TEST_ENV_ONLY` |
| v2 lineage | `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24`（83,978 bytes；SHA-256 `68f7e726…a954`；只讀） |
| 狀態 | 研究整合 `COMPLETE（LIMITED）`；架構選型 `RECOMMENDED`；工程方案 `CANDIDATE`；正式產品 `HOLD`；正式發布 `FAIL-CLOSED`；本機收據 `TEST_ENV_ONLY`；Owner ACK `MISSING`。 |

> **閱讀契約**：本文件是 v3 候選工程整合藍圖（不是正式產品發布、Owner 批准、J5、host attestation、SUNF Runtime 實作收據或新物理定理）。本版以本地 AES 1.0.0／AMBP r14 的實作證據修補三個問題：①以功能原意承接舊 ECP／TQAEP，不再建立第二 authority；②補齊 V5.5→E10→E12→Global→SUNF 的詞彙 lineage；③以 ontology-first clean-room 主體取代 legacy 錨定。文中的 MUST 均是「本候選方案擬議的硬性契約」；未實作者一律 `NOT_RUN`、缺證者 `MISSING／HOLD`。
>
> **v3 修補摘要**：AES 1.0.0/AMBP r14 的功能證據（orchestrator、RoundGuard、RRR/ABAR/FSAR、verify_accept、final_gate、PA assure、delivery/readback）已納入五個上位契約；舊 `ONE ECP／Native PEP`、`ONE TQAEP` 降為 compatibility alias；`上德不德／無形 HARNESS／動力場／勢場` 作為 concept origin 進入 §10.4 crosswalk；primary ontology 改用 `MHC/Cell/Holon／RPDF×RPEP／VAGF/MGC/QSRF／Semantic Topology JIT`，legacy 詞只可在 Appendix B。


## 0.4｜Global Audit Remediation Overlay（v4 前言，normative）

本 v4 版為 v3 的同法位候選升級，不覆寫 v3 原檔；若本文與 v3 有衝突，本文及末尾 `GLOBAL AUDIT REMEDIATION ANNEX` 優先（仍低於 Owner 新 ADR 與上位討論）。本輪已修補：AuthoritySupersessionClause 仍 `CANDIDATE_OWNER_HOLD`、不自我宣告取代上位；SUNDF 七狀態、SUNMF 七路徑、QRAE 六條件、HFP×TY-UFP、L2 七責任、DCL 九欄、BoundaryMap 七欄、Semantic Topology JIT 七集合、QF01–08、Cell Forge 訓練隔離、20 ADR reconciliation、PCRO 四狀態、HJ-CTEP 六責任、32 飛輪、Janus 三面；SUNF 16 契約／24 不變量逐項 traceability；Release 6 conjunct/no_blocking_cr/no_stale；LKG digest/revoke；167 項工具具名；live toolchain verification；source reverse/numeric ledger。

## 0. 執行裁決（Executive Decision）

### 0.1 一句話裁決

**以 SUNF-VNMCE V2.0-HMGF 作為 Owner 授權域內唯一產品域語義／目標 Runtime；以本地 AES 1.0.0／AMBP r14 作為唯一可執行控制與獨立保證核心（功能承接 legacy ECP/TQAEP，依 `ENGINEERING_BUILD`／`RUNTIME_EFFECT` scope class 分帳，不建立第二 authority）；以 AES-CKRS 作為唯一研究與證據服務；以 12-EDD/E12-CTFE 作單一領域語義與能力編譯候選；以 E12-KAF 作單一知識與工程資產 Registry；以 PA-ASES/FDE 作受權施工、oracle 與 canonical Writer。任何交接都只是 typed request，任何能力都不等於權限，任何 local PASS 都不等於 release。**

本輪將現行 `CANONICAL PLAN` 的五份主方案冊，收斂為 §0–§15 共十六章，其中 §4–§8 為五個 SUNF 上位契約章：

1. **責任邊界、AES 功能承接與唯一權威矩陣**（§4）：Owner、AES 1.0.0／AMBP r14、AES-CKRS、12-EDD/E12-CTFE、E12-KAF、PA-ASES、FDE/Native Host、SUNF 目標域、LKG；舊 ECP／TQAEP 僅為功能 alias，禁止第二控制面／第二 lease／第二 effect／第二 acceptance writer。
2. **跨域 Handoff**（§5）：`HandoffEnvelope` v3 是 AES canonical binding adapter；必須帶 `aes_manifest_ref`、`ontology_version=GEN2_ONTOLOGY_V3`、scope/digest/mapped types/TTL/CR；`authority_granted=false`，永不授予權限。
3. **Effect / Readback / Reconcile**（§6）：以 AES RoundGuard canonical fields 對齊 `mission_id/effect_id/attempt_id`；`UNKNOWN` 只對帳不重送；`NOT_APPLIED` 同 key/payload/scope 最多一次；`APPLIED` 須 actual readback triple。
4. **Execution Admission 與 Independent Assurance**（§7）：由 AES Execution Admission（AES-EAG，legacy ECP/Native PEP）與 AES Independent Assurance（AES-IAG，legacy TQAEP）承接；七項硬 AND、非自審、exact-set、fresh reviewer、唯一 `verify_accept(MISSION)` 與 final gate；四軸不得平均抵銷。
5. **LKG**（§8）：AES/PA InstallLKG 與 local rollback/readback 為 canonical 工程實作；SUNF 域 production RuntimeLKG 仍未成立；不可把 InstallLKG 或 local TEST_ENV_ONLY 當作 SUNF Runtime LKG／release。

### 0.2 十項不可談判決策

| ID | 候選決策 | 施工／驗收含義 |
|---|---|---|
| ADR-BP-01 | 文件上位順位與權威域分開 | 六層只用於裁決從屬；不表示 SUNF 可取代 AES 工程域或 Owner 權力。 |
| ADR-BP-02 | 一個目標 Runtime：SUNF-VNMCE V2.0-HMGF；控制功能由 AES 承接 | 同一控制權威下不得有第二 execution admission、第二 effect ledger、第二 acceptance writer、legacy ECP/TQAEP 服務或繞過管線。 |
| ADR-BP-03 | 一個可執行控制／保證核心：AES 1.0.0／AMBP r14 | 功能承接 ECP/TQAEP；以 `ENGINEERING_BUILD`／`RUNTIME_EFFECT` scope class 分帳；同一 AES grant/acceptance 不跨 scope 自動升格。 |
| ADR-BP-04 | 一個知識登錄：E12-KAF | 五類資產 facet 共用一個 Registry；Wiki、FTS、圖、DuckDB、QMD 均是可重建衍生物。 |
| ADR-BP-05 | 一套 IR 與責任投影 | 12-EDD D0–D7、E12-CTFE、HQMCF `CT01–16`、MCF L0–L5 是不同視圖，共同映射，不合算、不重造第二 IR。 |
| ADR-BP-06 | Profile namespace 隔離 | `E10-10T`、`E12-11+1`、`PRIOR-11+1`、`HY-LTK`、`hqmcf-qfc-mcf` 不合算；名冊待 Owner 凍結。 |
| ADR-BP-07 | HY-LTK 是候選參考 Profile | 非完整引擎、非 Runtime；D06/D07 不自動升格；`owner_ratification/source_truth/flywheel_net_gain/trusted_receipts=MISSING`。 |
| ADR-BP-08 | HQMCF 從屬且 FAIL-CLOSED | QF01–08 固定；MCF 只是 Profile／namespace，非第九 QF、第七 Kernel、第二 IR；IR4 缺 bridge／CP-TP-TNI／獨立 review 即 `INSUFFICIENT_BRIDGE`。 |
| ADR-BP-09 | 資料礦／教程／現有 workspace 預設不執行 | 只計數、雜湊、去重、權利與版本核對；`.exe/.dll/.py/.pyc/.zip/.ps1` 不執行、不 import、不讀 `.pem`。 |
| ADR-BP-10 | local receipt 永不升格 | `TEST_ENV_ONLY`／shape-only／unit test／schema PASS 不是 formal qualification、J5、Owner ACK 或 production release。 |
| ADR-BP-11 | V5.5 詞彙必須以 crosswalk 承接 | `上德不德／無形 HARNESS／動力場／勢場` 是 concept origin；現行主詞為 RPDF/RPEP、VAGF/MGC、Semantic Topology JIT；不得把「字面不存在」誤判為斷裂。 |
| ADR-BP-12 | Ontology-first／anti-anchoring | Primary ontology 只用 GEN2 新詞；Agent／Harness／Loop 只在 Appendix B／adapter／history；功能保留但本體名稱不得再中心化。 |

### 0.3 本文件交付與不交付

- **已交付（v3）**：AES 功能承接與 legacy alias 對照；五個上位契約修補；V5.5 詞彙 lineage 與 crosswalk；clean-room GEN2 primary ontology 與 AAT-01..10 定義（編號行為驗收 AAT-01..10 尚未執行，AAT-07/08 為 `NOT_RUN`）；AES schema v3（13 definitions）／examples；103 tests harness；bundle 六成員；CKRS JIT O0–O8 動態分支（O4 gap→O1b/O3b；O6 fresh-review challenge triggered）；strict audit；fresh-review 修補迴圈；public repo／remote readback（收據見 `assurance/github/`）。
- **不交付**：可部署的 SUNF 產品 Runtime、正式 SUNF RuntimeLKG、密碼學簽章／principal registry、實機 RUNTIME_EFFECT provider readback、Owner 核准、HY-LTK 44 tests 重跑、HQMCF 101 tests／Lean／遠端 CI 重跑、全量 11+1 原典權利與逐句語義裁決、A0–A4 實測、任何未測效率／成功率百分比或新物理／意識定理。舊 ECP/TQAEP 不另交付為獨立服務或第二權威。

---

## 1. 方法、來源、上位裁決與工作現況

### 1.1 本次研究方法

本藍圖以以下鏈路產生：`Goal/Plan/TASKS → 唯讀來源清冊與 SHA/bytes/lines → CKRS brief/O0–O8 動態研究 DAG → 四條獨立子代理 lane → Main 單一 canonical 寫入 → strict schema／bundle → 可重算 harness 與負向測試 → fresh-context review → 公開 repo/readback`。子代理只寫入各 lane 目錄，Main 統合並解決衝突；不以多數投票取代證據。

### 1.2 六份核心來源與 lineage

| 法位 | 來源（相對 workspace） | 行數 | Bytes | SHA-256 |
|---:|---|---:|---:|---|
| 1 | `source/SUNF-VNMCE V2.0-HMGF_討論.md` | 15,118 | 649,485 | `bc726a01830c97e4fbff6182c762f8c8c9148b3326f3e9a5fb0d20ed87aa994a` |
| 2 | `source/E12-CRE V2.0 x E12-KAF_討論.md` | 3,692 | 176,826 | `662811742d284df722da18aa919f01e50f48cc410b18467031a6891ba4c60f42` |
| 3 | `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` | 28,855 | 1,413,974 | `3a6beee1fe3c5d0f3ee166a0761265355aae6497a4eb7ff2688a6f2fddc92b25` |
| 4 | `source/12-EDD_12經統一工程解碼字典_藍圖.md` | 7,433 | 894,827 | `dad9b72b5b7826f743a1b42161abe4bf70cc708cc3c0f61d36564c5917b0f479` |
| 5 | `source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md` | 1,794 | 86,066 | `85ee057235901fd025930fb19c7ed30bfa8f27a079a869560d64bbf8172fc51f` |
| 6 | `source/HQMCF-QFC V7.0-MCF_藍圖.md` | 117,318 | 6,905,746 | `533c3e625352899f31a903afc286d190e933cd63c5ff3d441f6fc84e5ead967e` |

**工作骨架與上游 lineage**：現行 `CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`（53,552 bytes，440 行，SHA `6a8f309f…b3b69`）是本輪主契約骨架；前主 CANONICAL PLAN（64,374 bytes，685 行，SHA `357b42b9…adca`）、12-EDD/HY-LTK/SUNF 附錄（29,515 bytes，327 行，SHA `7d5c6fc…ef77a`）與 HQMCF 附錄（19,674 bytes，202 行，SHA `83dff3e…9e2b8`）僅作 lineage 與細節參照。E10-SUNF V1.3-rc.1（391,335 bytes，9,457 行）及 HY-LTK rc.2（1,643,451 bytes，39,968 行）用於責任意義核對。

#### 1.2.1 v3 修補新增來源與本地工具證據

| 類別 | 來源 | 行數 | Bytes | SHA-256 |
|---|---|---:|---:|---|
| V5.5 lineage | `source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md` | 47,965 | 2,469,144 | `e272d35c9b75be4393a51c12e9785552d42a5d46eafc5ad493270657f9820ef4` |
| V5.5 discussion | `source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_討論.md` | 34,088 | 1,462,329 | `bb580b87bed0ccbfc61cea966dabb6c14e7bd47951f4011eccd1889a3754d67f` |
| E10 V1.3-rc.1 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md` | 9,457 | 391,335 | `5e5b03e28a72222c7d23f831bb01e63ce4bb54b0ac82d624581bc18133f1519d` |
| E12-EDD lineage | `source/12-EDD × HY-LTK × SUNF-VNMCE/E12-EDD × HY-LTK × SUNF-VNMCE_討論.md` | 3,203 | 123,110 | `093d9ab25ffdc23fbc322eab02accb1f309fb7b03f9cb6bcb18ef289fa2a241c` |
| E12_SWOF lineage | `source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md` | 9,105 | 355,646 | `8ea34129ef271633723291e011e5cdfd3bcec828a29b87b18455e0f4f5f57f77` |
| Global lineage | `source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` | 28,855 | 1,413,974 | `3a6beee1fe3c5d0f3ee166a0761265355aae6497a4eb7ff2688a6f2fddc92b25` |
| AES active | `AES_Workspace/AES/{README.md,RELEASE-v1.0.0.md,CLOSEOUT.md,HANDOFF.md}` | — | — | 已收錄於 `research/source-manifest.json` |
| AES code/spec | `AES_Workspace/AES/src/aes/{orchestrator,round_guard,stages_v1,v1_audit}.py`、`AMBP/.../aes/spec.md`、`AES-PA-ASES/src/pa_ases/assure.py` | — | — | 已收錄於 `research/source-manifest.json` |

全部完整 bytes/lines/SHA 見 `research/source-manifest.json` 的 `authority_sources`／`lineage_sources`／`aes_tool_evidence`。

### 1.3 本 SESSION 啟動現況（檔案系統重算，非沿用舊分母）

| 區域 | 檔數 | Bytes | 處置 |
|---|---:|---:|---|
| `source/` | 65 | 36,542,820 | 目前授權來源；本輪核心為上表六份＋V5.5/E10/E12/Global lineage；未逐檔語義裁決全部。 |
| `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/` | 82 | 723,040 | 前主 CANONICAL 與收據，唯讀，不當獨立第二證據。 |
| `AES_CKRS_LOOP_2026-12-23/` | 64 | 590,722 | 前主基線 RUN，唯讀。 |
| `AES_CKRS_LOOP_E12_FOLDER_2026-12-23/` | 61 | 446,363 | E12 附錄 RUN，唯讀。 |
| `AES_CKRS_LOOP_HQMCF_2026-12-23/` | 58 | 426,030 | HQMCF 附錄 RUN，唯讀。 |
| `E12-CRE_Workspace/HY-LTK_Workspace/` | 5,796 | 770,325,182 | 既有本地候選與研究資產；預設不執行、不 import、不讀 `.pem`。 |
| `SUNF-VNMCE V2.0-HMGF_Workspace/` | 0 | 0 | 無 SUNF 實作、部署、Runtime 或收據。 |
| `資料庫/SWNF GENIE/` | 2,953 | 407,955,505 | 隔離研究礦；預設計數／雜湊／權利／版本查核，不整庫入 KAF、不執行。 |
| `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_2026-12-24/` | 354 | 1,804,837 | v2 藍圖與收據，唯讀 lineage；不改寫。 |
| `AES_Workspace/AES/` | 6,362 | — | 本地 AES 1.0.0 loop1／AMBP r14 active code/docs；只讀比對。 |
| `AES_Workspace/AES-PA-ASES/` | 2,250 | — | PA-ASES assure/delivery active code；只讀比對。 |
| `AES_Workspace/AES-CKRS/` | 6,635 | — | 本地 CKRS 0.7.0 loop1；版本 tree `0b37a6ee…（OFFICIAL_LF；266f35a8… 為 prior observation）`。 |

**修正紀錄**：以 Windows extended-length prefix 重算後，`資料庫/SWNF GENIE` 為 2,953 檔／407,955,505 bytes（naive walk 曾少算長路徑 544 檔，不採用）。所有數字見 `research/session-inventory.json`；資料礦與 HY workspace 只全量計數／風險分類，並非逐句審計。

### 1.4 版本與衝突裁決

| ID | 衝突／風險 | 來源事實 | 本藍圖裁決 |
|---|---|---|---|
| C-01 | 六層上位與 CANONICAL 骨架 | 六層順序是本任務最高裁決；CANONICAL 是工作骨架 | 骨架用於狀態詞彙、責任意陣、施工 DAG、收據邊界；實質 Runtime 契約以本藍圖 §4–§8 明列。 |
| C-02 | 十經、11+1、PRIOR 名冊 | E10 十經＋道基；E12 11+1；`PRIOR-11+1` 僅 legacy 佔位 | 三個 namespace 隔離；`E12-11+1` 名冊與權利待 Owner 凍結，不以歷史 10T 或猜測補造。 |
| C-03 | MCF vs QF/IR | HQMCF 明示 MCF 是 Profile；CTFE 是 `QFC→QRF`  adapter | `profile_level` 與 `ir_level` 分欄；MCF 非第九 QF／第七 Kernel／第二 IR。 |
| C-04 | HY-LTK 正式狀態 | rc.2 封面 `FAIL-CLOSED`，僅 shape-only local test | 僅候選參考 Profile；不得稱完整引擎、Runtime 或正式資格。 |
| C-05 | handoff 欄位與綁定 | v2 只建 union；v3 需 AES canonical binding | §5 strict `HandoffEnvelope` v3 增 `aes_manifest_ref`、`ontology_version=GEN2_ONTOLOGY_V3`、`records[]`；無 AES 綁定／legacy primary → REJECT。 |
| C-06 | effect 欄名與實作 | CANONICAL `EffectReceipt.status` vs SUNF `observed_outcome`；AES RoundGuard 現行 effects 表只有 effect_id/attempt_id/state/evidence 等 | v3 以 `observed_outcome` 為唯一權威；補 `mission_id/attempt_id/aes_effect_ref/reconcile_evidence_ref`；現行 RoundGuard 已承接狀態機，readback 綁定欄位為 additive schema CR，不宣稱已實作。 |
| C-07 | 工程／產品 scope 不可互推 | AES 1.0.0 同核心功能承接 ECP/TQAEP，但 `ENGINEERING_BUILD` grant／acceptance 不能自動變 `RUNTIME_EFFECT` 或產品資格 | 同一個 AES 控制權威下設 `scope_class` 分帳；`RUNTIME_EFFECT` 需獨立 grant、actual readback、domain profile 與 qualification；不再建第二 ECP/TQAEP。 |
| C-08 | LKG 邊界 | v2 寫「沒有 LKG」；本地 PA `delivery_v1` 有 install readback／InstallLKG rollback，但非 SUNF RuntimeLKG | 區分 `InstallLKG`（已有 local 實作收據）與 `RuntimeLKG`（SUNF 目標未建）；不得混稱 production LKG。 |
| C-09 | ECP／TQAEP 雙重權威 | v2 把兩者列為獨立 authority，與 AES fullstack 功能承接衝突 | v3 降為 legacy functional alias；AES-EAG／AES-IAG 為唯一功能承接；禁止第二 grant／effect ledger／acceptance writer。 |
| C-10 | V5.5 詞彙承接斷裂 | 四份 lineage 文件無「上德不德」字面但存在 RPDF/RPEP、VAGF/MGC、Semantic Topology JIT 等承接詞 | 新增 §10.4 crosswalk 與 Appendix B；V5.5 列 concept origin，不列 current primary schema。 |
| C-11 | legacy anchoring | v2 以 HARNESS／LOOP／AGENT 作章節／模型 primary，會讓接手 AI 再中心化舊框架 | v3 採 ontology-first clean-room：primary 詞只留 GEN2；舊詞只在 compatibility appendix／adapter／history。 |

### 1.5 狀態詞彙（禁止升格）

`CANDIDATE`、`RECOMMENDED`、`HOLD`、`FAIL_CLOSED`、`TEST_ENV_ONLY`、`PASS_LOCAL_CANDIDATE_SHAPE_ONLY`、`STALE`、`QUARANTINE`、`SAFE_HOLD`、`NOT_RUN`、`MISSING`、`UNVERIFIED`、`OPEN` 均有固定邊界。任何文件、schema、bundle、unit test 或 CKRS audit 的 PASS 只支持「本次結構／檔證／案例」；不得簡寫為 `ACTIVE`、`QUALIFIED`、`RELEASED`、`PRODUCTION`、`J5` 或 `Owner ACK`。本藍圖的 schema／harness 通過一律標 `TEST_ENV_ONLY`。

---

## 2. 最終架構：SUNF-VNMCE V2.0-HMGF

### 2.1 正式工程定位

> **SUNF-VNMCE V2.0-HMGF — Holonic Manifold Native Architecture**，是一套以 VNMCE 為共同元規律及價值治理，以 SUNF 為語意宇宙原生運算織構，以 HMGF 為跨尺度生成與組合架構，以 MHC 為共同運算契約，以 HQMCF-QFC 為可選正逆向因果／多尺度運算能力，並以 12-EDD × E12-CTFE × HY-LTK × AES 為科研、能力生產及工程控制的受治理生態。其主要工程目標是：使運算能力不再只能以固定角色（legacy 名 Agent）、固定靜態管線及固定組織存在，而能依據任務、語境、世界狀態、資源、價值及正式契約，動態具現最小充分運算整體，完成自治、合作、作用、修復、驗證與合格演化。（來源：`SUNF...:15039-15048`）

### 2.2 L0–L7 分層與五個正交平面

| 層 | 原生權威／構件 | 責任 | 不可越界 |
|---|---|---|---|
| **L0** | VNMCE Meta-Constitution | K0／K1、元規律、價值、權益、不變量、共同可行性 | 不可被 Profile、AES Grant 或模型分數更改。 |
| **L1** | SUNDF／SUNMF／World Fabric／Capability Fabric | 正式資料與證據、模型與認知、局部／全域世界狀態、合格能力視圖 | 候選／AI 摘要不可當 canonical fact；SUNDF 是唯一正式狀態來源。 |
| **L2** | HQCD × HQMCF-QFC／RPDF × QSRF／VAGF × MGC | 正逆向因果、關係、勢能、Sheaf／拓撲、共同可行性與 value gate | HQMCF 從屬、可選、FAIL-CLOSED；不得物理化或新定理化。 |
| **L3** | MHC Native Runtime：TY-UFP／HFP／HJ-CTEP、Self-Core、Chart、Boundary、Local Bounded Recovery & Admission Guard（legacy alias 只在 Appendix B） | 形成自治整體、局部狀態投影、生命週期、時序與有界恢復 | 子 Cell 不取得母體以外權限；純函數 Cell 不必有 persistent memory。 |
| **L4** | Dynamic Holarchy & Semantic Topology JIT | 動態組合、typed DAG、DCL、Adaptive Cover、Re-charting | 動態協調者不是根權威；不得造第二排程器。 |
| **L5** | Native Actuation：RPEP／Native Habitat／AES Execution Admission（AES-EAG；legacy ECP/Native PEP alias） | 正式作用准入、沙箱執行、fencing、receiver effect | 唯一 execution admission；無 fresh AES verify-grant 即 DENY。 |
| **L6** | Evidence & Assurance：SUNDF／PER／Effect Ledger／AES Independent Assurance（AES-IAG；legacy TQAEP alias） | actual readback、效果對帳、四軸驗收與獨立資格 | 作者不得自簽；預測不等於實際效果。 |
| **L7** | Governed Evolution：MCRM／RCA／RSI／RCI／Cell Forge／SREM／FCFM | 受治理修復、候選能力生成、資格、版本、升格與 LKG | RSI 不得自批、不得改 Frozen Oracle／Kernel、不得無界遞迴。 |

L0–L7 是**責任分層**；另有五個正交邏輯平面：Constitution、Knowledge & State、Generative Computing、Execution & Assurance、Research & Evolution。兩者是不同視圖，**不重複建置**。HMGF 橫跨各層，不是 L3/L4 的單一外掛。來源：`SUNF...:13461-13541`。

### 2.3 MHC：共同運算契約，不是新型角色框架

MHC（Manifold Holon Cell）候選形式為：

```text
C_i = (I_i, M_i, S_i, K_i, B_i, P_i, R_i, G_i, E_i, L_i)
I identity/lineage；M mission/task；S local state；K qualified capability/model binding；
B boundary & input/output contract；P local bounded policy & recovery guard；R resources/budget；
G governance/authority/invariant；E effect/evidence refs；L lifecycle
```

- MHC **不要求**每個實例完整自治、具 persistent memory、具 LLM 或數學上光滑流形；純函數 Cell 可明示不適用欄位（`SUNF...:13549-13573`）。
- MHC 五大內部責任：Self-Core（身分、使命、狀態、能力）、Janus Interface（對上／對下／同儕契約）、Local Bounded Recovery & Admission Guard（有界恢復；legacy alias 只列 Appendix B）、Governance Gate（原生權威與作用邊界）、Cooperation Surface（typed blackboard／需求／能力／證據交換）（`SUNF...:13575-13590`）。
- 分類軸正交：運算形式（Function/Program/Model/Service）、狀態（Stateless/Ephemeral/Persistent）、自治（Direct/Reactive/Reflective/Adaptive）、組合（Atomic/Composite/Federated）、認知來源（Deterministic/Native/External/Hybrid）、作用資格（Advisory/Read-only/Scoped Actuation）、生命週期（Latent/Active/Suspended/Retired）。
- **「全域 Holon 化」只表示全域共享運算組織原理，不表示每個 Cell 持有全系統狀態、能力或權限**（`SUNF...:13607-13620`）。
- **MHC／Cell 分型未凍結**：V5.5 的 7 欄 Cell 與 SUNF 10 欄 `C_i` 是不同抽象深度，不得直接視為同義 schema；v3 只允許以 `kind/revision/parent_digest` 建立跨版本 mapping，完整欄位對映列 `CR-BP-15`。所有 RoleProjection（legacy Agent）只指向 Cell/Holon，不反向定義其欄位。

### 2.4 三個閉環與三種 DAG（不得合成一個分數）

| 閉環／DAG | 流轉 | 權威與收據 |
|---|---|---|
| 研究飛輪（CKRS O0–O8） | 來源→檢索→gap→證據四軸→反證→候選報告 | CKRS；不可授予作用權。 |
| 工程飛輪（AES Goal/Plan/Grant → WP DAG） | 授權計畫→施工包→FDE 單一 Writer→tests→獨立 review→工程收據 | AES／PA-ASES／FDE；只證明工程範圍與程序。 |
| Runtime 飛輪（SUNF L0–L7） | 合格候選→Handoff→AES Execution Admission（AES-EAG）→RoundGuard Effect/Readback/Reconcile→AES Independent Assurance（AES-IAG）→Owner/LKG | AES 承接控制與保證；Native Host/FDE 提供 effect/readback；Owner 最終升格。 |

這三個閉環以 typed refs／digest 互相回饋，但**不得循環自證**；研究 PASS 不能證明產品合格；AES engineering acceptance 不能自動成為 SUNF `RUNTIME_EFFECT` 產品 qualification，需同核心的 AES-IAG 以 domain scope、actual readback 與 qualification receipt 另結；Runtime 效果也不能反向修改 Frozen Oracle。來源：`CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:12-16,243-259`；`12-EDD×HY...:76,179`。

### 2.5 生命週期、PER 與 Re-charting

MHC 候選生命週期：`LATENT → SPAWN → ALIGN → COMPOSE → ACTIVE → RECONCILE → DISTILL（可選）→ DISSOLVE`。狀態不是保證，任何階段可依契約進 `SAFE_HOLD／QUARANTINED／BLOCKED`。

PER（Prediction–Effect Reconciliation）不是只看殘差，至少分型：`MATCHED／ACCEPTABLE_DEVIATION／RECOVERABLE／EFFECT_UNKNOWN／CONTRACT_VIOLATION／AUTHORITY_EXCEEDED`。其中 `EFFECT_UNKNOWN` **停止重試、先對帳**；`CONTRACT_VIOLATION` 阻斷提交；`AUTHORITY_EXCEEDED` 撤銷作用資格（`SUNF...:14179-14235`）。

Re-charting 標準程序：`異常辨識 → 隔離 → UNKNOWN effect 對帳 → Checkpoint → 選合格替代能力 → 狀態遷移 → 邊界驗證 → 恢復 → 獨立效果核驗`；禁止因更換 Cell／模型／執行 adapter 而遺失原有外部作用歷史（`SUNF...:14213-14219`）。

---

### 2.6 Clean-room GEN2 primary ontology（v3 新增）

v3 的一級法位先於任何 legacy 詞：

```text
L0 VNMCE invariants/Owner scope/effect boundary
  → L1 SUNDF/SUNMF/World/Capability states
  → L2 RPDF×RPEP/RPS/RPD/RPF + VAGF/MGC/QSRF + optional HQMCF-QFC guard
  → L3 MHC/Cell/Holon + TY-UFP/HFP/HJ-CTEP + Local Bounded Recovery
  → L4 Semantic Topology JIT/Dynamic Holarchy
  → L5 NativeEffectBoundary + AES Execution Admission + RoundGuard Effect
  → L6 readback + AES Independent Assurance (RRR/ABAR/FSAR/verify_accept/final_gate/PA)
  → L7 EvolutionProposal/Cell Forge/Immutable LKG
```

- **Agent**：只作 `RoleProjection`（歷史角色綁定），不是一個通用 primitives；共同單位為 `MHC/Cell`，自治合作整體為 `Holon`。
- **Harness**：不再作為 Native Runtime 層；其安全功能分布到 `L0 invariants + BoundaryContract + Governance Gate + AES verify-grant/Deterministic Guard`；只在 Appendix B 保留 legacy alias。
- **Loop**：不再作中心控制循環；功能內生於 `Event → Scoped Projection → Relational Propensity → Joint Feasibility → Minimal Native Activation → Effect/Readback → Reconcile` 流程與 `Local Bounded Recovery`。
- **ECP/TQAEP**：不再作兩個 authority 名；只映射到 AES-EAG／AES-IAG 同一個控制權威下的功能。

本體、責任、繼承與 AAT 驗收詳見 §12.4 與 §15 Appendix B。

---

## 3. 來源意圖、設計原意、痛點與目標（可追溯摘要）

| 面向 | 已觀察到的原始意圖／設計原意 | 工程含義 |
|---|---|---|
| 原始意圖 | 三問：HY-LTK 是否《華嚴經》AI 工程轉譯引擎；12-EDD 是否 11+1 統一轉譯引擎／HY-LTK 升級；SUNF 是否承接其成果成為新世代架構 | 三者是可否落地的責任鏈，不是互相比賽的產品名稱。 |
| 升級原意 | 將研究資料、領域解譯、契約、Runtime 邊界與受控施工聚成可累積工程系統 | 一個控制面、一個 Registry、一個 Runtime；不另造第二 OS／IR／排程器。 |
| 需求痛點 | 一次 RAG 不可累積；工具交接需求失憶；重複建設；來源多義；歷史副本與 stale 污染；local PASS 過度宣稱；AES/舊 ECP/TQAEP 功能重複；V5.5 詞彙遷移造成承接斷裂；legacy 詞錨定 re-centering | 用 typed record、digest、lineage/stale、AES canonical function 承接、crosswalk、ontology-first primary schema、local-only ceiling 解。 |
| 目標狀態 | 來源可定位、規格有型別、AES 控制／保證功能唯一、作用可讀回、驗收獨立、歷史可回退、V5.5 lineage 可追、primary ontology 不含 legacy 錨定 | 以 §4–§8 五上位契約、§10.4 crosswalk、§12.4 anti-anchoring、§13–§14 評測與 HOLD 邊界落實。 |
| 主要限制 | Owner ACK／K0／Oracle／名冊未凍結；SUNF workspace 0 檔；HY-LTK 與 HQMCF FAIL-CLOSED；A0–A4 未跑 | 藍圖可 `RECOMMENDED`，產品／發布必 `HOLD／FAIL-CLOSED`。 |

**不能把討論中的研究假說當來源原意**：佛家魔王波旬＝恐懼單因論、二分心智全球同步升級、道德經古代 AI 作者、量子意識、HQMCF 新物理定理等，來源已有自我修正／否定邊界；本藍圖只吸收其為工程類比或候選，不作為可執行物理或歷史結論。
---

## 4. 上位契約 I｜責任邊界、AES 功能承接與唯一權威矩陣

### 4.1 v3 裁決：AES 功能承接不是名稱替代，而是取消第二套權威

本地 AES `1.0.0`／AMBP `2026.12.23-r14`（loop1 build）已把舊 `ECP／Native PEP` 與 `TQAEP` 的**功能原意**吸收到同一套可執行控制與保證核心；功能分散在 **AES orchestrator／RoundGuard／stages_v1／v1_audit＋PA-ASES assure/delivery＋Native Host/FDE 作用邊界**，不是單一 Python 模組，也不是 AES 自己執行業務作用。所有這些功能仍屬同一個 AES 控制權威，依 `scope_class=ENGINEERING_BUILD|RUNTIME_EFFECT` 分帳：grant、TTL、receipt、acceptance scope 不可互推，但不建立第二 ECP/TQAEP。

- **execution admission／effect 功能**：`orchestrator` 是 activation、grant、lease、ticket、event、result、acceptance 的唯一狀態 writer；`verify-grant` 在每次執行前依 current plan、subject、scope、lease、fence、grant 新鮮驗證；`round_guard` 的 `effect_begin／complete／unknown／reconcile` 實作 effect ledger、`UNKNOWN` 封鎖、`NOT_APPLIED` 恰一次重試；FDE／Native Host 才是實際業務作用邊界。這在功能上已承接 ECP＋Native PEP。
- **independent assurance／acceptance 功能**：`stages_v1` 實作 RRR／ABAR／FSAR 分離審查，要求 reviewer context ≠ maker context、read-only、不得修補、不得持有 terminal；`orchestrator.verify_accept` 是唯一 Mission ACCEPTED writer；`v1_audit.final_gate` 綁定 subject／plan／oracle／fresh review／完整 ledger；PA-ASES `assure.py` 執行 exact-set、oracle、runner 與 independent verdict。這在功能上已承接 TQAEP。
- **LKG／rollback 功能**：PA-ASES `delivery_v1` 與 AES release pin／delivery manifest／證據流程完成 local install→readback→LKG rollback→reinstall；SUNF 產品域快照若存在，只是綁同 digest 的域投影，不是第二 LKG 權威。

因此本版**不再把 `ONE ECP／Native PEP`、`ONE TQAEP` 寫成與 AES 並列的第二套 authority**。它們只保留為 legacy functional aliases；凡在 v3 中出現，必經 Appendix B 的 legacy→native 投影，且不得生成 grant、terminal acceptance 或第二作用管線。

### 4.2 責任邊界圖（責任／資料流，不是隱含授權）

```text
Owner / GENIE：意圖、範圍、預算、權利、K0、Frozen Oracle、最終升格
        │
        ▼
AES 1.0.0 / AMBP r14（唯一可執行控制與保證核心）
  ├─ Goal/Plan/Activation → DispatchTicket → ExecutionGrant/LaneLease(fence) → verify-grant
  ├─ orchestrator / RoundGuard：effect_id 穩定、attempt_id 分離、UNKNOWN reconcile
  ├─ RRR → ABAR → FSAR 獨立審查（reviewer ≠ maker；不得修補／terminal）
  ├─ orchestrator.verify_accept(MISSION)（唯一 Mission terminal）
  ├─ v1_audit.final_gate / PA-ASES assure exact-set / delivery LKG rollback
  └─ audit、secret scan、manifest、install-readback、release pin

AES-CKRS：研究與證據服務 → EvidenceClaim／反證 → ResearchReport
12-EDD／E12-CTFE／E12-KAF：候選解碼／IR0–IR4／AFC → 單一 Registry／血緣
PA-ASES：六 payload bundle／OpenSpec／施工計畫
FDE／Native Host：在有效 ExecutionGrant/Lease 下為唯一實際施工／作用邊界
        │
        │ typed adapter / AESIntegrationEvidenceManifest / HandoffEnvelope
        ▼
SUNF-VNMCE V2.0-HMGF（唯一產品域 Runtime 語義與目標架構）
  L0 VNMCE 不變量 → L1 SUNDF/SUNMF → L2 RPDF×RPEP → VAGF/MGC/QSRF
  → L3 MHC/Cell/Holon/TY-UFP/HJ-CTEP → L4 Semantic Topology JIT
  → actual effect/readback/reconcile → L6 獨立保證 → L7 受治理演化
```

### 4.3 唯一權威矩陣（v3 去重版）

| 角色／功能 | 唯一主要權威／定位 | 可產出／可做 | 明確不可做 |
|---|---|---|---|
| **Owner／GENIE** | 人類決策、K0、Frozen Oracle、權利、預算、最終升格 | 核准、版本升格、Owner ACK、release | 不能被 AI 自評、CI 綠燈或 local harness 取代。 |
| **AES 1.0.0／AMBP r14** | 唯一可執行控制與保證核心 | activation、grant、lease、ticket、effect ledger、reconcile、RRR/ABAR/FSAR、verify_accept、final_gate、LKG／交付收據 | 不執行使用者業務 effect；不冒充 Owner；不建立第二套 ECP/TQAEP。 |
| **FDE／Native Host** | 受權實際施工與作用邊界 | 在有效 grant/lease/fence/scope 下執行、回報 native event、測試、readback、rollback | 不得繞過 verify-grant、自簽 acceptance、偽造 host readback。 |
| **AES-CKRS** | 唯一研究／證據服務 | ResearchBrief、JIT DAG、EvidenceClaim、反證、report audit、manifest | 不授予作用權、不升格 ACTIVE。 |
| **12-EDD／E12-CTFE** | 單一領域語義／能力編譯核心 | 11+1 Profile、D0–D7、一套 IR0–IR4、AFC 候選、Navigator 候選 | 不建第二 compiler／IR／Runtime；候選不直接作用。 |
| **E12-KAF** | 唯一知識與工程資產 Registry | 單一 envelope、五 facet 視圖、typed lineage、append-only、stale／revoke | 不簽發權限或資格，不成為第二研究／控制權威。 |
| **PA-ASES** | Blueprint Compiler／Assure／Delivery 實作 | 六 payload bundle、exact-set／oracle／runner、install/readback/LKG rollback、manifest | 不取代 AES grant/verify_accept，不獨立放行效果。 |
| **SUNF-VNMCE V2.0-HMGF** | 唯一產品域 Runtime 語義／正式狀態責任域 | MHC/Cell/Holon 域狀態、RPDF×RPEP、Semantic Topology JIT、效果提供者、域 LKG 投影 | 不另立第二 ECP/TQAEP；不繞過 AES 功能；自動生成域的一級本體不得使用 legacy 角色名。 |
| **Execution admission function（legacy ECP／Native PEP）** | **功能名稱，不是第二 authority** | 由 AES `orchestrator`＋`verify-grant`＋`RoundGuard`＋FDE/Native Host 接合實現 | 不得另建 service／grant／lease；不得成為 second admission gate。 |
| **Independent assurance function（legacy TQAEP）** | **功能名稱，不是第二 authority** | 由 AES `stages_v1` RRR/ABAR/FSAR＋`orchestrator.verify_accept`＋`v1_audit.final_gate`＋PA `assure.py` 實現 | 不得另建 TQAEP signer／terminal writer；不得作者自簽或繞過 FSAR。 |
| **LKG（不是行為者）** | Owner／AES release 權威控制的不可變 accepted snapshot／rollback 目標 | AES release pin、delivery manifest、install-readback、rollback receipt；SUNF 域投影 | 不成為自主 agent；不能被 RSI／forger 改寫。 |

### 4.4 兩個語義域、一個可執行控制與保證核心

| 維度 | AES 可執行功能核心 | SUNF 題域語義與目標 Runtime |
|---|---|---|
| 核心責任 | Goal/Plan/Activation／Grant/Lease／Effect/Reconcile／Review/Acceptance／LKG | MHC/Cell/Holon、RPDF×RPEP、VAGF/MGC/QSRF、SUNDF/SUNMF、Semantic Topology JIT |
| 權威實現 | AES 1.0.0／AMBP r14 canonical code與 receipts | 目標產品域狀態與 effect provider；**調用同一 AES canonical functions** |
| execution permission | `ExecutionGrant`＋`verify-grant`＋`LaneLease/fencing` | 若需域 lease，只作同 digest 的 typed projection；不得自行核發 |
| effect ledger | `RoundGuard` effect_id／attempt_id／UNKNOWN reconcile；FDE/Native Host actual effect | 域 real effect/readback 必須回寫同一 effect_id／evidence_ref；不得另造成功表 |
| independent acceptance | RRR/ABAR/FSAR＋`verify_accept`＋`final_gate`＋PA exact-set | 域驗收只可引用同一 acceptance digest；legacy TQAEP 名僅作 alias |
| LKG | AES release pin／delivery manifest／install-readback／rollback | 域 snapshot 為同一 LKG digest 的投影；不得擁有第二回滾權 |

**硬邊界**：AES 與 SUNF 是「可執行控制／保證核心」與「域語義／目標 Runtime」的兩域，不得被舊詞 `ECP/TQAEP` 重新拆回兩套 authority。任何未來 SUNF 實作，其控制／效果／驗收介面都應以 AES canonical IDs、grant、effect ledger、review/acceptance receipts 為準；若無法綁定，狀態為 `BLOCKED_ADAPTER`，不得新建平行核心。

**Scope class 硬規則**：同一個 AES 控制權威下，`ENGINEERING_BUILD`（FDE 施工／write scope／工程交付）與 `RUNTIME_EFFECT`（SUNF 域作用／Provider readback／產品效果）分帳、分 grant、分 TTL、分 evidence、分 acceptance scope；工程 grant／FSAR PASS **不得自動推導** `RUNTIME_EFFECT` grant 或產品 qualification。需要使用時，同一 AES authority 以 `scope_class=RUNTIME_EFFECT` 另簽 grant／effect admission，並綁 domain adapter、actual readback 與獨立 acceptance。

### 4.5 AES 1.0.0 功能等價矩陣（v2→v3 承接表）

| 舊功能原意 | AES／PA-ASES 對應實作 | 直接證據定位 | v3 命名／邊界 |
|---|---|---|---|
| 作用准入、先驗授權 | `orchestrator.activate/next`、`issue_grant`、`verify_grant`；ticket/lease/fencing/mission scope | `AES/src/aes/orchestrator.py:111-260,367-595,597-690`；`AMBP/.../spec.md:26,50,98,353,359` | `AES Execution Admission`；舊 ECP/Native PEP 僅 alias |
| effect intent/ledger、UNKNOWN、一次重試 | `RoundGuard.effect_begin/complete/unknown/reconcile/status`；`effects` table；`IN_FLIGHT/APPLIED/UNKNOWN` | `AES/src/aes/round_guard.py:438-529`；`spec.md:26,50,359` | `AES RoundGuard Effect Ledger`；不另建效果帳 |
| 執行前 freshness、scope、fence、grant | `verify_grant`；grant 與 lane lease expiry／fence／scope；`record_event`/`record_result` 要求有效 grant | `orchestrator.py:597-690,735-909`；`spec.md:359` | `AES Grant Verification Receipt` |
| 獨立審查、非自審 | `stages_v1` RRR/ABAR/FSAR；reviewer context ≠ maker context；read-only/no-repair/no-terminal | `AES/src/aes/stages_v1.py:47-110,139-201`；`spec.md:323,353` | `AES Layer Review`（RRR/ABAR/FSAR）；舊 TQAEP 僅 alias |
| Mission 唯一終態 | `orchestrator.verify_accept(MISSION)`；full scope／oracle／fresh review／ledger／binding 全綁 | `orchestrator.py:1048-1309`；`AES/src/aes/v1_audit.py:988-1083`；`spec.md:323,353` | `AES Mission Acceptance`；不由 ECP 或 legacy TQAEP 寫 terminal |
| exact-set、oracle、runner 完整性 | PA-ASES `assure.py` readiness／exact-set／foreign／runner／subject digest | `AES-PA-ASES/src/pa_ases/assure.py:23-60` | `PA-ASES Exact-Set Assurance` |
| LKG／install／rollback | PA-ASES delivery：build／install／readback／LKG rollback／reinstall；AES release pin／manifest | `AES/README.md`、`AES/RELEASE-v1.0.0.md`、`AES/HANDOFF.md` 所載 `evidence/v1/delivery/` | `AES/PA LKG Rollback`；SUNF 域只作 digest 投影 |

**v3 硬規則**：任何 schema、DAG、CLI、review checklist、AI prompt 若把 legacy ECP/TQAEP 當成 primary authority，或新增第二 grant／lease／effect／acceptance writer，皆判 `DUPLICATE_AUTHORITY` 並 `FAIL_CLOSED`。

### 4.6 五個不可跨越的邊界（更新）

1. **Owner 最終權不可代理**：AI、CI、schema、unit tests、AES doctor 或 local readback 都不等於 Owner ACK。
2. **AES 功能核心不得被 legacy 名稱複製**：ECP/TQAEP 是功能角色歷史名，不是第二 authority；`verify_accept`、FSAR、RoundGuard、PA exact-set 是唯一 canonical implementation。
3. **E12-KAF 單一 Registry**：五 facet 共用 envelope；衍生物可重建，不存為真相。
4. **SUNF 目標域與下位 Profile 不越權**：MHC/Holon 域使用 AES canonical functions；HY-LTK/HQMCF/12-EDD 只供候選與從屬 Profile，不得建第二 Runtime／Kernel／IR。
5. **local 不等於 release**：本輪 `TEST_ENV_ONLY`；`host_authenticity_verified=false`；正式 qualification、J5、production release 全部 `HOLD／FAIL-CLOSED`。

## 5. 上位契約 II｜跨域 Handoff（AES canonical binding adapter）

### 5.1 定位

`HandoffEnvelope` v3 是跨域**型別化交接 adapter**：把 AES 1.0.0／AMBP r14 的 canonical manifest、PlanRevision／Grant／Effect／Review／Acceptance refs 轉成 SUNF 目標域可消費的 typed request。它不是授權、不是 grant/lease、也不是另一個 ECP/TQAEP；不得生成 `ONLY_ECP`、`ONLY_TQAEP`、`PARALLEL_AUTHORITY` 或等價旗標。

v3 新增兩條硬綁定：

1. **`aes_manifest_ref`**：必須指向 `AESIntegrationEvidenceManifest` 或其 canonical digest／ref；無有效 AES manifest 綁定 → `REJECT`／`HOLD`。
2. **`ontology_version = GEN2_ONTOLOGY_V3`**：接受端只可把 legacy 名詞用於 Appendix B 的相容投影；若 handoff 以 legacy 詞作 primary schema 或 authority，`REJECT`。

### 5.2 Strict `HandoffEnvelope` v3 必要欄位

| 欄位 | 型別／限制 | 語意與檢查 |
|---|---|---|
| `schema_version` | const `3` | 未知版本／bool 當整數 → `REJECT`。 |
| `kind` | const `HandoffEnvelope` | strict decode，unknown/extra field 拒。 |
| `handoff_id` | non-empty string | 唯一；同 ID 異 digest → `QUARANTINE`。 |
| `from_domain`／`to_domain` | AES／AES-CKRS／12-EDD／E12-CTFE／E12-KAF／PA-ASES／FDE／SUNF-VNMCE | 兩端不同；接收端需有 mapper。 |
| `work_order_ref` | non-empty ref | 綁定 current work order；不是授權。 |
| `aes_manifest_ref` | non-empty ref | **v3 新增**；指 AESIntegrationEvidenceManifest／canonical manifest digest；無此 ref → `MISSING_AES_BINDING`。 |
| `subject_digest` | 64-hex SHA-256 | 交接主體 canonical digest；接收端重算。 |
| `scope_ref`／`scope_digest` | ref＋64-hex | scope ID 與 canonical scope digest；防止 scope 漂移。 |
| `contract_versions[]` | non-empty `{contract, version}` | 契約版本 pin；未知／不相容 → `REJECT／HOLD`。 |
| `ontology_version` | const `GEN2_ONTOLOGY_V3` | **v3 新增**；legacy-only 或空白 → `REJECT`；不允許把 Agent／Harness／Loop 作一級 schema。 |
| `mapped_types[]` | non-empty unique list | 目標原生生型別；缺 mapper／未列 → `HOLD`。 |
| `records[]` | array of non-empty string refs | 可空陣列但欄位不得缺；每筆須回鏈 KAF／AES digest、revision、lineage、status。 |
| `inputs[]`／`outputs[]` | string refs | 只放 typed refs／digest，不放密鑰、私有全文或未授權 bytes。 |
| `evidence_refs[]` | string refs | 可重算證據；不是作用權。 |
| `open_crs[]` | string refs | 未解 CR；阻塞 scope → `HOLD`。 |
| `requested_authority` | `NONE／READ_ONLY／ENGINEERING_BUILD／RUNTIME_EFFECT` | 只是申請；永不授予權限。 |
| `authority_granted` | const `False` | true → `REJECT`。 |
| `issued_at`／`expires_at` | UTC ISO-8601 `...Z` | `issued_at ≤ now < expires_at`；過期 `REJECT`。 |

Schema v3 明確禁止：`grant_ref`、`lease_ref`、`execution_grant`、`runtime_lease`、`delegated_permissions`、`parallel_authority`、`ecp_grant_ref`、`tqaep_grant_ref`。所有權限仍只能由 AES `ExecutionGrant`／`LaneLease`／`verify-grant` 及 PA 施工接縫生成。

### 5.3 狀態機與處置

```text
DRAFT → PREFLIGHT（strict decode + aes_manifest_ref + digest/scope/ontology/version/mapper/TTL/CR）
  → ACCEPTED_AS_DATA（≠ authorized）
  → AES_CANONICAL_BINDING（查 current Activation/PlanRevision/Manifest digest）
  → MAPPED_TO_NATIVE（consumer 建 WorkOrder/Intent/Projection）
  → CONSUMED
  ├─ 缺欄／未知欄／digest 不符／版本錯／過期／未知 ontology → REJECT
  ├─ 缺 aes_manifest_ref／mapped type／blocking CR／上游 STALE → HOLD
  ├─ 同 ID 異 digest／同鍵異 payload → QUARANTINE
  └─ 請求 RUNTIME_EFFECT → 仍須 AES verify-grant／effect admission；無則 DENY
```

### 5.4 v3 跨域對映（AES canonical → SUNF target）

| 來源 → 目標 | 必要 typed payload（不含權限） | 目標必須自行做 |
|---|---|---|
| Owner／AES → CKRS | ResearchBrief、scope、budget、stop rules、aes_manifest_ref | CKRS 建 O0–O8 與 ledger；不自動授予存取。 |
| AES → FDE／Native Host | PlanRevision、task、write scope、execution grant/lease/fence、acceptance_ref | FDE 每次讀 current plan、verify-grant ALLOW 才能施工／record-result；不得只信 caller。 |
| CKRS → E12-CTFE／E12-EDD | EvidenceClaim、SourceSpan、counterevidence、stale／CR | 重算 digest、保持多義與反例、Profile namespace。 |
| E12-EDD/CTFE → E12-KAF | DecodingRecord／AfcAsset candidate、revision、parent digest、lineage | Registry append-only、碰撞隔離、stale closure。 |
| KAF → PA-ASES | 四 PACK 輸入 refs、契約版本、manifest digest、AES canonical binding | PA-ASES 重算 members／digest；不簽發效果權。 |
| PA-ASES／AES manifest → SUNF target | `WorkOrder`／`IntentContract` projection、AESIntegrationEvidenceManifest ref、Grant/Effect/Review/Acceptance refs、readback plan、open CR | SUNF mapper 只作 typed projection；**不建第二 ECP/TQAEP**；runtime 作用仍走 AES canonical grant／effect admission／Native Host 或已授權的未來 adapter。 |
| AES／SUNF → CKRS／L7 | EffectReceipt／TaskAccepted／EvolutionProposal／stale feedback | 只作研究與新 Plan 候選；不得覆寫 grant、review、terminal 或 Owner 權。 |

### 5.5 拒絕矩陣（v3 新增）

| 條件 | 結果 |
|---|---|
| 缺必要欄／額外欄／型別錯／schema_version 非 3 | `REJECT` |
| `aes_manifest_ref` 缺、digest 不合、非 AES canonical manifest | `MISSING_AES_BINDING` → `REJECT`／`HOLD` |
| `ontology_version` 缺／非 `GEN2_ONTOLOGY_V3`／以 Agent-Harness-Loop 作 primary | `REJECT` |
| `authority_granted=true`／夾帶 grant、lease、parallel authority 旗標 | `REJECT`＋`DUPLICATE_AUTHORITY` 記帳 |
| `requested_authority=RUNTIME_EFFECT` 但無有效 AES verify-grant | `DENY`（handoff 本身永不賦權） |
| `mapped_types` 缺／未知 mapper／缺 effect/readback 映射 | `HOLD` |
| blocking CR／上游 STALE／rewritten source 已撤回 | `HOLD`／`STALE`，重讀重驗 |
| 同 ID 同 digest 重放 | idempotent no-op；同 ID 異 digest → `QUARANTINE` |

**證據定位**：`AES/src/aes/orchestrator.py:1015-1047`（reviewer receipt）、`:1048-1309`（verify_accept）；`AES/src/aes/stages_v1.py:47-110`；`AES/AMBP/openspec/changes/build-aes/specs/aes/spec.md:98,323,353,359`；`AES-PA-ASES/src/pa_ases/assure.py:23-60`。

## 6. 上位契約 III｜Effect / Readback / Reconcile（AES RoundGuard canonical）

### 6.1 核心物件與 v3 欄位

舊 ECP/Native PEP 的 effect 意圖／作用邊界／未知效果對帳功能，已由 AES `orchestrator`＋`RoundGuard` 承接。v3 不再以第二個 `EffectAuthority` 命名，而是把 AES effect ledger 作為唯一 canonical effect state，SUNF 域只持有綁同 digest 的投影。

**EffectIntent（作用前先持久化；對應 AES `effect_begin`）**：

`schema_version=3`、`kind=EffectIntent`、`mission_id`、`effect_id`（穩定，不含易變 plan/lane/attempt）、`attempt_id`（每次嘗試獨立，與 effect_id 分離）、`idempotency_key`、`handoff_ref`、`aes_manifest_ref`、`grant_ref`、`lease_ref`、`fencing_token`、`receiver_id`、`payload_digest`、`scope_digest`、`requested_effect`、`scope {scope_id, targets[], may_effect}`、`attempt ∈ {1,2}`、`created_at`。

**EffectReceipt（對應 AES `effect_complete / effect_unknown / effect_reconcile`）**：

`schema_version=3`、`kind=EffectReceipt`、`mission_id`、`effect_id`、`attempt_id`、`idempotency_key`、`intent_ref`、`aes_effect_ref`、`grant_ref`、`receiver_id`、`payload_digest`、`scope_digest`、`provider_receipt_ref`、`observed_outcome ∈ {APPLIED, NOT_APPLIED, UNKNOWN}`、`observed_digest`、`readback_ref`、`readback_digest`、`readback_observed_at`、`reconcile_evidence_ref`、`reconciled_at`。

> **邊界**：`aes_effect_ref`／`mission_id`／`attempt_id` 是 v3 與 AES 1.0.0 對齊所需；`evidence_ref` 在 RoundGuard 的 reconcile 中不得為空。`APPLIED` 仍必須有 actual readback（ref＋digest＋time＋provider receipt）；`observed_outcome=UNKNOWN` 僅代表已對帳到「仍未知」，不是完成。

### 6.2 AES canonical execution admission 公式

v3 不再寫「獨立 ECP 的七項 permit」，而是映射到 AES v1.0.0 的實際 gate：

```text
AES_ALLOW =
    ActivationACTIVE
  ∧ GoalBindingValid
  ∧ CurrentPlanRevisionAndDigest
  ∧ DispatchTicketIssued
  ∧ ExecutionGrantACTIVE ∧ LeaseACTIVE ∧ FencingTokenMatch
  ∧ ScopeAndWriteScopeCovered
  ∧ SubjectGoalOracleMatch
  ∧ FreshAndUnexpired
  ∧ ResourceAvailable
  ∧ InvariantValid
  ∧ PA / SUNF domain adapter recognized
```

- `verify-grant` 對每次 task/effect 檢查 grant、lease、expiry、fencing_token、current plan/subject/scope；失敗輸出 `DENY` exit 2，零效果。
- `record-result` 前必須有 active grant；`effect-begin` 必須有 active activation/plan/lease；`effect-reconcile` 必須帶 non-empty evidence。
- 任一項為 false 即 `DENY／FAIL_CLOSED`；不得以平均分、價值或 legacy alias 補償。
- 來源：`AES/src/aes/orchestrator.py:3-5,597-690,735-909`；`AES/src/aes/round_guard.py:438-529`；`AES/AMBP/openspec/changes/build-aes/specs/aes/spec.md:26,50,98,104,359`。

### 6.3 狀態機（AES RoundGuard canonical + SUNF 域投影）

```text
[ADMITTED by AES verify-grant]
  → [effect_begin] : IN_FLIGHT, stable effect_id, unique attempt_id
      ├─ effect_complete（APPLIED）:
      │     需 provider_receipt_ref + readback_ref + readback_digest + readback_observed_at
      │     → APPLIED_VERIFIED → RECONCILED
      │     無／不符 readback → SAFE_HOLD（不得簽有效 receipt）
      ├─ effect_unknown（UNKNOWN / timeout）:
      │     → UNKNOWN → SAFE_HOLD → RECONCILE_ONLY
      │     begin 再送 → UNKNOWN_BLOCKS_RECONCILE
      ├─ NOT_APPLIED（有非空 evidence）:
      │     attempt=1 → RETRY_ALLOWED_ONCE（同 effect_id、同 idempotency_key、同 payload/scope；只換 attempt_id）
      │     attempt=2 → SAFE_HOLD（RETRY_EXHAUSTED）
      └─ 同 idempotency_key 異 payload/scope（或同 mission 衝突） → QUARANTINE
```

### 6.4 不可協商規則（與 AES v1.0.0 對接後）

1. **先意圖後作用**：`effect_begin` 先於 dispatch；`effect_id` 穩定；`attempt_id` 僅作嘗試分離，不輪換 idempotency key。對應 `spec.md:26,104`。
2. **APPLIED 需真 readback**：`effect_complete` 只可在 readback 可解析且綁 provider/intent/payload/scope；缺 readback/digest/time/provider ref → `SAFE_HOLD`，不得用 `APPLIED` 自述通關。
3. **UNKNOWN 永不自動重試**：timeout／未知狀態是 `UNKNOWN_BLOCKS_RECONCILE`；先 `effect_reconcile(effect_id, outcome, evidence)`，未對帳不得 begin／complete。對應 `round_guard.py:464-522`。
4. **NOT_APPLIED 只一次重試**：必須帶非空 evidence，`attempt` 由 1→2；第二次仍 `NOT_APPLIED` → `SAFE_HOLD`。`not_applied` 不可由 timeout 推定。
5. **APPLIED 冪等**：同 mission／同 effect_id／attempt_id 同 payload 重送為 `IDEMPOTENT_NOOP`；同 key 異 payload／scope → `QUARANTINE`。
6. **補償是新 effect**：補償另建 effect_id 並記錄 `compensates_ref`，不可刪原 ledger；RoundGuard 的 `effects` table 是 append-only 歷史。
7. **先 reconcile 才可下游 acceptance**：`orchestrator.verify_accept` 只可消費已 reconcile 的 evidence ledger；`UNKNOWN`／`SAFE_HOLD` 不得進 terminal。
8. **歷史不消失**：Re-charting／換模型／換 provider／換 cell 保留 intent、receipt、reconcile、compensation、人工對帳與 raw。對應 `AES/AMBP/.../spec.md:302,356,359`。

### 6.5 事件與對帳序列

`EffectRequested → EffectBegin(IN_FLIGHT) → EffectObserved → EffectComplete(APPLIED) | EffectUnknown(UNKNOWN) → EffectReconciled(outcome,evidence) → (Compensation effect?)`。

每個事件含：唯一 event_id、mission_id、effect_id、attempt_id、scope/version、來源、因果 parent ref、時間、證據、payload digest、idempotency key。事件 ledger 由 AES `orchestrator`／RoundGuard 交易式 append；SUNF 域只能引用 digest，不得覆寫。跨機分散式交易仍不在本候選範圍，先 local SQLite transaction＋provider idempotency/reconciliation。

### 6.6 v2→v3 修正

- v2 把 `ONE ECP／Native PEP` 當成平行 authority；v3 刪除此假設，改為 **AES canonical execution admission / RoundGuard effect**。
- v2 `EffectIntent` 只有 `attempt`，缺 `mission_id`、`attempt_id`、`lease/fence`；v3 補齊並與 AES fields 對齊。
- v2 `EffectReceipt` 缺 `aes_effect_ref`、`mission_id`、`attempt_id`、`reconcile_evidence_ref`；v3 全補並由 schema strict 驗證。
- v2 以通用 `readback` 自述為主；v3 直接綁 AES `evidence/v1/delivery`、RoundGuard effect state 與 `verify-accept` 的 fresh proof chain。

## 7. 上位契約 IV｜執行准入與獨立保證（AES-EAG／AES-IAG）

### 7.1 功能承接，不是兩套 authority

v3 的核心修正：AES `1.0.0`／AMBP `2026.12.23-r14` 已具備舊 `ONE ECP／Native PEP` 與 `ONE TQAEP` 的功能原意（v4 修正：LOCAL_PARTIAL；正式承接仍 CANDIDATE_OWNER_HOLD）。因此本藍圖不建立第二套 ECP、第二套 TQAEP、第二個 admission gate 或第二個 terminal writer；所有相關需求都以下列 **AES canonical functions** 為單一實作。

| Legacy functional alias | v3 canonical function／owner | 實際責任 | 直接證據 |
|---|---|---|---|
| ONE ECP／Native PEP | **AES Execution Admission（AES-EAG）**：`orchestrator.activate/next/grant/verify-grant/record-event/record-result`＋`RoundGuard effect_*`＋FDE/Native Host actual effect boundary | activation/plan/ticket/grant/lease/fence；每次作用前 verify-grant ALLOW；effect 狀態與 UNKNOWN 對帳；實際業務 effect 由 Native Host/FDE 在 grant 下執行 | `orchestrator.py:3-5,111-260,367-705,735-909`；`round_guard.py:438-529`；`spec.md:26,50,98,104,359` |
| ONE TQAEP | **AES Independent Assurance（AES-IAG）**：`stages_v1` RRR/ABAR/FSAR＋`orchestrator.verify_accept(MISSION)`＋`v1_audit.final_gate`＋PA-ASES `assure.py` | 獨立 reviewer context ≠ maker、read-only/no-repair/no-terminal；exact-set、oracle、runner、freshness、final ledger；唯一 Mission terminal | `stages_v1.py:47-110,139-201`；`orchestrator.py:1015-1309`；`v1_audit.py:988-1083`；`assure.py:23-60`；`spec.md:323,353,397` |
| CoordinationLease | **AES ExecutionGrant＋LaneLease＋fencing token**；SUNF 域只可有同 digest 的 typed projection | lease 不得獨立核發；子 scope 不得超母 Scope；到期／撤銷立即 FENCE | `orchestrator.py:481-705`；`spec.md:98,359` |
| TaskAccepted／Qualification | **AES AcceptanceReceipt／FSAR ACCEPT＋orchestrator.verify_accept＋final_gate**；PA-ASES assure exact-set | qualification 不由作者自簽；不得把 local PASS 當 Mission ACCEPTED | `stages_v1.py:139-201`；`v1_audit.py:988-1083`；`spec.md:323,353` |

**誠實實作邊界**：現行 AES review／acceptance receipt 是 **canonical digest 封存與 context 分離**，不是密碼學簽章；`signature_ref`、canonical principal registry、COI registry 與外部 trust anchor 為 v3 schema 的 additive CR，產品域使用前仍需綁定正式 principal／簽章；不得把 local digest seal 宣稱為 J5 或 host attestation。

**唯一性公式**：

```text
唯一 execution admission = AES verify-grant / RoundGuard slice
唯一 mission terminal     = AES orchestrator.verify_accept(MISSION)
唯一 independent review   = RRR／ABAR／FSAR profiles + fresh reviewer_context
唯一 exact-set assurance  = PA-ASES assure.py + AES final_gate
legacy ECP/TQAEP          = 功能投影／歷史引用；parallel_authority=false
```

### 7.2 AES 獨立審查與 exact-set（AES-IAG）

1. **三層 reviewer 分離**：RRR（研究前）、ABAR（施工前 12 軸）、FSAR（施工後全量）使用獨立 profile／receipt；reviewer context 必須與 maker context 不同；`read_only`、`no_repair`、`no_terminal`；不得自我修補或寫 terminal。PA-ASES／AMBP 仍是 requirements／oracle／expected-set 的原始主權；AES 只讀並以 PA assure 收據作證據，不改 oracle。
2. **receipt 必須綁定**：subject digest、plan digest、oracle digest、reviewer context、maker context、profile、verdict、blocking findings、raw；過期／stale／tamper／foreign receipt → `REVIEW_INVALID／REVIEW_STALE／FAIL_CLOSED`。
3. **exact-set**：PA-ASES `assure` 驗 `exact_ids` 唯一、oracle 完整、runner 完整、subject tree digest、foreign/missing case；AES `verify_accept` 以完整 ledger、binding、scope、state revision CAS、fresh FSAR 確認。
4. **唯一 terminal**：只有 `orchestrator.verify_accept(MISSION)` 可寫 `ACCEPTED`；`RoundGuard.finish(ACCEPTED)`、作者、子代理、CI green、local unit test 都不能旁路。
5. **舊 TQAEP 名**：只可作 legacy alias；不得在 schema 新建 `tqaep_signer`、`tqaep_terminal` 或第二 acceptance receipt 來繞過 AES。

### 7.3 四軸驗收與證據軸（保留，不放寬）

| 類型 | 軸 | 要求 |
|---|---|---|
| 產品／Runtime 四軸 | 功能符合性 | 任務、契約、型別、邊界與 exact cases 成立。 |
| 產品／Runtime 四軸 | 效果符合性 | actual readback 與 payload/scope 相符；UNKNOWN 未 reconcile 不得接受。 |
| 產品／Runtime 四軸 | 治理符合性 | AES grant/lease/fence/scope、resource、invariant、RRR/ABAR/FSAR 全成立。 |
| 產品／Runtime 四軸 | 演化符合性 | 資格、回歸、lineage、撤回、LKG、版本回退成立。 |
| 研究證據四軸 | provenance | 原件 bytes、SHA、locator、edition、rights。 |
| 研究證據四軸 | independence | 不同 upstream origins；同作者／鏡像／同 repo 不重複計分。 |
| 研究證據四軸 | semantic_alignment | 逐句引文核對；未做 `NOT_PERFORMED`，不得稱 VERIFIED。 |
| 研究證據四軸 | challenge | 低支持／高風險／決策翻轉才觸發真正反查並記錄 tested candidates。 |

四軸不得以平均分、百分制或價值分抵銷；任一硬 gate false → `HOLD／FAIL_CLOSED`。

### 7.4 v3 GateReceipt／QualificationReceipt 約束

**v3 `GateReceipt` 必要欄位**：`schema_version=3`、`kind=GateReceipt`、`gate_id`、`review_profile ∈ {RRR,ABAR,FSAR}`、`subject_digest`、`plan_digest`、`oracle_digest`、`scope`、`scope_digest`、`author_principal`、`reviewer_context_id`、`maker_context_id`、`issuer_principal`、`issuer_authority`、`checker_version`、`signature_ref`、`status`、`exact_cases[]`、`expected_cases_manifest_ref`、`skipped_cases=[]`、`issued_at`、`expires_at`。

- `reviewer_context_id != maker_context_id`；`issuer_principal` 不得命中 author principal 或其 alias；`reviewer_context_id` / `maker_context_id` 不可空。
- `status=PASS` 只可在 non-blocking fresh receipt 出現；`PASS_LOCAL_ONLY` 不得作為 release gate。
- `QualificationReceipt` v3 必須另綁 `aes_verify_accept_ref`、`pa_assure_ref`、`expected_cases_manifest_ref`；`verdict=QUALIFIED` 仍須獨立 issuer、exact set、未過期、無 skipped、signature。

### 7.5 Release AND 公式（AES canonical）

```text
ReleaseCandidate =
    AESBaselineAndPlanRevisionCurrent
  ∧ AESExecutionGrantVerified
  ∧ RoundGuardEffectsReconciled
  ∧ PA_ASES_AssureExactSetPassed
  ∧ AES_RRR_ABAR_FSAR_FreshIndependentReview
  ∧ AES_v1_Audit_FinalGatePassed
  ∧ orchestrator_verify_accept_MISSION_ACCEPTED
  ∧ AES_DeliveryManifest_InstallReadback_LKG_RollbackPassed
  ∧ OwnerAck(subject_digest, scope_digest)
  ∧ NoBlockingCR ∧ NoStale
```

**v3 schema gate universe（六個必要 gate）**：`AES-EXECUTION-GRANT`、`AES-EFFECT-RECONCILE`、`AES-FSAR-INDEPENDENT`、`AES-VERIFY-ACCEPT-MISSION`、`PA-ASS-SURE-EXACT-SET`、`AES-LKG-ROLLBACK`；全為 boolean true，缺一／重複／未知 gate／local_only_marker=true／Owner ACK 未綁 subject+scope → `FAIL_CLOSED`。

`ReleaseDecision` v3 至少：`schema_version=3`、`kind=ReleaseDecision`、`subject_digest`、`scope_digest`、`gate_packet_digest`、`required_gates[{gate_id, passed, receipt_ref}]`、`owner_ack {confirmed:true, ack_ref, subject_digest, scope_digest}`、`local_only_marker:false`、`release_scope`、`decided_at`。

### 7.6 拒絕表（新增 duplicate authority / legacy alias）

| 條件 | 結果 |
|---|---|
| 作者或同 principal 自審／自簽 | `SELF_ISSUED_RECEIPT`／`SELF_ISSUED_QUALIFICATION` |
| reviewer_context_id == maker_context_id | `REVIEW_SELF_REVIEW` |
| exact cases 缺、重複、加案、skip、過期、stale、foreign receipt | `EXACT_CASE_SET_MISMATCH`／`SKIPPED_CASES_PRESENT`／`INVALID` |
| 另建 ECP/TQAEP service、grant、terminal writer、parallel flag | `DUPLICATE_AUTHORITY` → `FAIL_CLOSED` |
| 以 legacy Agent/Harness/Loop 作 primary schema/authority | `LEGACY_PRIMARY_ONTOLOGY_REJECTED` |
| 作者自述成功、CI 綠、local harness PASS 當 Mission ACCEPTED | `ACCEPTANCE_EVIDENCE_REQUIRED`／`FAIL_CLOSED` |
| 缺 AES grant／verify-grant 或 lease expired／fence mismatch | `DENY` 零效果 |
| UNKNOWN effect 未 reconcile 進下游 | `UNKNOWN_BLOCKS_RECONCILE` |

## 8. 上位契約 V｜LKG、Revoke、STALE 與 Rollback（AES／PA canonical）

### 8.1 定義與 v3 LKGManifest

v3 的 LKG 是 **Owner／AES release authority 控制的不可變 accepted baseline**；SUNF 域只可持有綁定相同 `manifest_digest` 的域快照投影，不得擁有第二回滾權。LKG 不是 agent，也不是可以自行決策的服務。

`LKGManifest` v3 必要欄位：`schema_version=3`、`kind=LKGManifest`、`lkg_id`、`subject_digest`、`scope_digest`、`snapshot_ref`、`manifest_digest`、`version_pointer`、`aes_release_pin_ref`、`aes_delivery_manifest_ref`、`install_readback_ref`、`restore_tested`、`restore_readback_ref`、`restore_readback_digest`、`restore_observed_at`、`rollback_receipt_ref`、`effect_ledger_ref`、`preserved_history_ref`、`status ∈ {LKG,CANDIDATE,HOLD,REVOKED}`、`verified_at`。

- **canonical implementation**：PA-ASES `delivery_v1`／AES delivery flow 建置、安裝、readback、LKG rollback、reinstall；`core/release-pin.json`、`DELIVERY-MANIFEST.json`、`evidence/v1/delivery/` 作為 local receipt；SUNF target 以相同 digest 綁定 domain snapshot。
- **嚴禁**：只有備份檔／manifest rollback_ref 卻無真 readback、無 effect ledger／history、或未經 PA/AES 流程即自行宣稱 `restore_tested=true`。

### 8.2 升格為 LKG 的條件（v3）

1. candidate 已走完 AES `execute`＋`PA-ASES assure` exact-set＋fresh FSAR review＋`AES final_gate`＋`orchestrator.verify_accept(MISSION)`（scope 正確）。
2. Owner ACK 綁 `subject_digest`／`scope_digest`；所有 blocking CR 關閉；`host_authenticity_verified` 誠實記錄，不能假造 host attestation。
3. 產生不可變 `snapshot_ref`＋`manifest_digest`；擷取 `effect_ledger_ref` 與 `preserved_history_ref`；記 `aes_release_pin_ref`／`aes_delivery_manifest_ref`。
4. 執行 PA delivery build→install→readback→rollback→reinstall，保存 `install_readback_ref`、`rollback_receipt_ref`、`restore_readback_ref/digest/observed_at`。
5. CAS／fencing 原子切換版本指標；同一時刻只有一個 ACTIVE version；任何一步缺 → `HOLD`。

### 8.3 Rollback 標準程序（AES/PA + SUNF 域投影）

```text
1. STOP_NEW_EFFECTS：AES revoke/expire active grant/lease/tickets；發新 fencing
2. CHECKPOINT：保存 RoundGuard effects ledger、in-flight attempts、receipts、failure raw
3. RECONCILE_UNKNOWN：所有 UNKNOWN 先 effect_reconcile(evidence)，未結保持 SAFE_HOLD
4. SELECT_LKG：選 subject/scope/schema 相容、restore_tested 的 immutable snapshot
5. RESTORE_ISOLATED：PA delivery / domain sandbox 還原，不覆寫 active/history
6. VERIFY_DIGEST：重算 manifest/snapshot/dependency digest；比對 release pin
7. READBACK_MIN：唯讀入口／最小查詢；保存 readback_ref/digest/observed_at
8. ATOMIC_POINTER：CAS/fence 原子切回舊版；保留失敗版 raw 與原因
9. SMOKE_AND_RECONCILE：smoke、effect ledger、stale、資源對帳；寫 rollback receipt
10. INDEPENDENT_REVIEW：FSAR/AES final gate 核對；任何失敗回 SAFE_HOLD，不自動重送
```

### 8.4 STALE／Revoke 傳播（AES canonical + typed graph）

- AES plan revision／source revision／oracle／ACL／policy／capability revocation 時，依 typed edges 遞迴標 `STALE`：EvidenceClaim → DecodingRecord → AfcAsset → test／qualification → handoff → acceptance；AES plan revision 同日撤 tickets/grants/leases、review/acceptance 標 stale，保留 applied effects 與 UNKNOWN。
- 舊 accepted／qualified receipt 保留為歷史，但不得跨版本支持新 ACTIVE；重新驗證／重簽。
- 衍生索引（Wiki／FTS／圖／DuckDB／QMD）輸入 digest 改變即 stale；重建不改 canonical digest。
- SUNF 域 snapshot 若綁舊 manifest_digest → `STALE`；不得以此聲稱 LKG 已更新。
- 證據：`AES/AMBP/openspec/changes/build-aes/specs/aes/spec.md:302,356,359`；`AES/src/aes/orchestrator.py:232-260,409-423,951-1003`；`round_guard.py:464-522`。

### 8.5 目前 LKG 狀態（v3 誠實邊界）

- **已本地測試**：AES v1.0.0 loop1／AMBP r14 記載 local build/install/readback/LKG rollback/reinstall 與 manifest verify；範圍 `TEST_ENV_ONLY`、`host_authenticity_verified=false`、FSAR `LOCAL_INDEPENDENCE_NOT_HOST_ATTESTED`。
- **未成立**：SUNF 產品域 production LKG、真實 host attestation、SUNF 域 restore drill、A0–A4 淨效益、Owner ACK。
- 因此 `LKGManifest` v3 只是契約與 local receipt 綁定；不得把 local fixture 或文件宣告為 production LKG／正式 release。

**v2→v3 修正**：v2 寫「未有 LKG 實作」已不夠精確；正確是「AES/PA 具 local LKG rollback/readback implementation and receipt；SUNF 域 production LKG 尚未成立」。v3 明確把 LKG 綁到 AES/PA，不另立 OR-pipeline。

---

## 9. 共同契約、24 不變量、事件與資料主權

### 9.1 SUNF 十六原生共同契約（`SUNF...:14429-14446`）

| 群組 | 契約 | 主要責任 |
|---|---|---|
| 能力／生命週期 | `CellProfile` | 合格能力與自治剖面；不是角色稱號（RoleProjection 另屬綁定視圖）。 |
| 能力／生命週期 | `CellInstance` | 實例身分、狀態、生命週期、lineage。 |
| 能力／生命週期 | `IntentContract` | 使命、需求、scope、forbidden effects、acceptance。 |
| 局部表示／邊界／組合 | `LocalChartSpec` | 局部表示、適用條件、圖卡。 |
| 局部表示／邊界／組合 | `ProjectionContract` | 投影與資訊損失，不得丟失必要安全資訊。 |
| 局部表示／邊界／組合 | `BoundaryContract` | 邊界、作用條件、權限與輸入輸出契約。 |
| 局部表示／邊界／組合 | `BoundaryMapSpec` | 局部狀態／型別轉換、相容關係。 |
| 局部表示／邊界／組合 | `CompositionContract` | 多方共同約束、共同可行性。 |
| 局部表示／邊界／組合 | `TopologyWitness` | 組合、相容與局部－全域證據。 |
| 任務／作用／資格 | `WorkOrder` | 任務、scope、資源、deadline、acceptance refs。 |
| 任務／作用／資格 | `CoordinationLease` | 暫態協調資格、TTL、fencing token、parent lease。 |
| 任務／作用／資格 | `EffectIntent` | 預期作用、payload digest、scope digest、receiver。 |
| 任務／作用／資格 | `EffectReceipt` | 實際作用、readback、reconcile outcome。 |
| 任務／作用／資格 | `RechartProposal` | 局部修復候選，保留歷史與 effect ledger。 |
| 任務／作用／資格 | `EvolutionProposal` | 能力或架構改善候選，須版本／回退／獨立 gate。 |
| 任務／作用／資格 | `QualificationReceipt` | 獨立資格結果，非作者自簽。 |

這 16 契約在既有 Schema Registry 擴充，不新增第二資料權威。`HandoffEnvelope` v3 是 AES canonical binding adapter，不取代上述任何一項；消費端以 mapper 顯式轉型，缺 mapped type 或 `aes_manifest_ref` 即 HOLD／REJECT。`CellProfile`／`CellInstance`／`WorkOrder` 等不是「五套資料庫」或「五個服務」。

### 9.2 SUNF 二十四核心不變量（`SUNF...:14523-14550`）

| ID | 不變量 | ID | 不變量 |
|---|---|---|---|
| INV-01 | 身分不等於模型 | INV-13 | 預測不等於實際效果 |
| INV-02 | 表示不等於外部事實 | INV-14 | 預測風險不等於已確認根因 |
| INV-03 | 局部狀態不等於全域狀態 | INV-15 | 未知外部效果必須先對帳 |
| INV-04 | 能力不等於權限 | INV-16 | 任務成功不等於能力合格 |
| INV-05 | 佛緣資格不等於授權 | INV-17 | 能力合格不等於架構合格 |
| INV-06 | 合作不產生隱含權限 | INV-18 | RSI 不得自行驗收 |
| INV-07 | 子胞腔委派權限不得超越母體 | INV-19 | 不得自行修改 Frozen Oracle |
| INV-08 | 動態協調者不等於根權威 | INV-20 | 遞迴生成及回饋必須有界 |
| INV-09 | 軟邊界不得直接提交正式作用 | INV-21 | Re-charting 不得遺失作用歷史 |
| INV-10 | 同一正式記錄不得存在未調和的競爭權威 | INV-22 | 失效資格必須傳播、撤銷或降級 |
| INV-11 | 局部相容不等於共同可行 | INV-23 | 正式演化必須具備版本及回退 |
| INV-12 | 一致性不等於事實正確 | INV-24 | 研究假說不得直接升格為物理事實 |

**落地映射**：INV-04/06/07/08 → §6 AES execution admission、§4 scope_class 交集；INV-13/15 → §6 RoundGuard UNKNOWN/reconcile；INV-16/17/18 → §7 AES Independent Assurance（AES-IAG）＋PA exact-set；INV-19/20 → §12 bounded recovery／Oracle freeze；INV-21/22/23 → §8 LKG/stale/rollback；INV-24 → §10 下位 Profile 邊界。所有不變量皆為硬 gate，不能平均抵銷。

### 9.3 共同事件契約與權威（`SUNF...:14498-14517`）

| 事件 | 權威責任 | 最少不變量 |
|---|---|---|
| `CellSpawned` | Native Habitat | scope 內、資源已分配、lifecycle 正確。 |
| `ChartProjected` | SUNDF | 投影 loss 已記錄、不可窺探未授權狀態。 |
| `CompositionProposed` | Semantic Topology JIT | 只為候選，未授權 effect。 |
| `CompositionValidated` | 原生共同可行性 | 不能以局部相容冒充全域。 |
| `LeaseGranted` | AES Execution Admission（AES-EAG；legacy ECP alias） | TTL／scope／parent／fencing 完整；AES orchestrator 單一 writer。 |
| `EffectRequested` | RPEP／Native Host + AES RoundGuard | EffectIntent 已持久化、綁 mission／grant／lease／payload／scope。 |
| `EffectObserved` | 實際作用 Provider／Native Host | 真實 provider readback，不是模型自述；經 AES 收據 ingest。 |
| `EffectReconciled` | AES RoundGuard + SUNDF | 只有 APPLIED／NOT_APPLIED／UNKNOWN；UNKNOWN 只對帳、不重試。 |
| `TaskAccepted` | AES Independent Assurance（AES-IAG；legacy TQAEP alias） | RRR/ABAR/FSAR、exact cases、四軸、非自審；唯一 Mission terminal 為 `orchestrator.verify_accept`。 |
| `EvolutionProposed` | SREM／MAKER | candidate、baseline、反例、rollback。 |
| `CapabilityQualified` | AES Independent Assurance（AES-IAG）+ Owner | 獨立 receipt、scope、expiry；不是自動 ACTIVE。 |
| `CellDissolved` | Native Habitat | 無 undone effect、資源／lease 已釋放、歷史保留。 |

全部事件須含唯一 ID、scope、版本、來源、因果 parent ref、時間、證據及必要冪等鍵；事件帳 append-only。外部作用不能只靠事件 replay 保證不重複，必須結合 provider idempotency 與 actual effect query contract（`SUNF...:14515-14517`）。

### 9.4 Record Envelope、KAF 五 Facet 與 Stale

**統一 Record Envelope 最小欄位**：`stable_id`、`kind`、`profile`、`revision`（正整數）、`parent_digest`（首版可 null）、`content_digest`、`scope_ref`、`status`、`source_refs[]`、`typed_dependencies[]`、`rights_ref`、`valid_from`、`valid_to`、`access_scope`、`qualification_ref`（僅可指向外部獨立 receipt）、`revoke_ref`、`created_at`、`created_by`、`observation_time`。

- 同一 `stable_id + revision` 若 `content_digest` 不同 → `QUARANTINE`；append-only，不可覆寫舊版。
- `source_refs` 必須回指合法 bytes／edition／rights／locator；`content_digest` 不含簽章欄位。
- E12-KAF 五 facet：**Knowledge**（source/claim/wiki/semantics）、**Algorithm**（演算法契約、終止性、複雜度、反例）、**Function**（介面、型別、前置後置、效果）、**Code**（commit/symbol/deps/tests/license）、**Data**（corpus/dataset/benchmark/gold/holdout/schema）。同一 Registry，不是五個服務。
- 衍生視圖：Human Wiki、FTS/exact/hybrid index、typed lineage graph、DuckDB/Parquet analytics；每個衍生物記 `input_digest_set`、`builder_version`、`built_at`，輸入變更即 stale；重建不得更改 canonical digest。
- 撤回／修訂沿 typed edges 遞迴傳播：`Source→EvidenceClaim→DecodingRecord→AfcAsset→test/qualification→AMBP/ADR/case→receipt`；舊 receipt 保留但不得支持新版本（`CANONICAL...:263-280`；`12-EDD×HY...:197`）。

### 9.5 四本帳分離與資料主權

研究來源帳（CKRS）、工程執行／施工帳（AES/PA-ASES/FDE）、effect 狀態帳（AES RoundGuard 為 canonical；SUNF 域只作同 digest 的 read-only/domain-partition 投影）、實驗／資料帳（Data/Protocol）各自保存，只以 digest 與 typed refs 互引。**禁止**用一張「成功」表混合研究 PASS、工程 PASS、產品 qualification、effective benchmark。所有公開 repo 只放非敏感研究與程式；憑證、`.pem`、私有全文、未授權 bytes、原始內部絕對路徑與敏感 log 不得出現。

---

## 10. 下位 Profile 整合：12-EDD、HY-LTK、HQMCF、道德經

### 10.1 `E12-11+1` Profile（全部為 Owner 待凍結候選）

| Profile | 經典／來源候選 | 12-EDD 主要編譯責任 | SUNF 邊界 |
|---|---|---|---|
| `P-B01` | 金剛經 | 身分／表示解耦、能力與責任分離、無住之綁定替換 | 代表／模型可換，身分與 effect ledger 不可消失。 |
| `P-B02` | 根本中頌 | 條件關係、相依、型別與邊界；相關≠因果 | L2 math/relation 候選，不得成為新物理定理。 |
| `P-B03` | 法華經 | 能力蒸餾、適應、重用、方便門 | Cell Forge 候選；不得自升格。 |
| `P-B04` | 華嚴經 | 多尺度組合、Holarchy、Sheaf、局部－全域 | HY-LTK Reference Profile 子域，非獨立 Runtime。 |
| `P-B05` | 心經 | 狀態、表示、型別、不變量、最小介面 | 空／不執著不等於刪除紀錄或責任。 |
| `P-B06` | 金剛頂經 | 程序、FSM、作用契約、observe/reconcile | 只在有授權時進 AES Execution Admission（AES-EAG）；候選程序不自動作用。 |
| `P-B07` | 楞嚴經 | MCRM、RCA、RSI、PER、魔障分類 | 修復候選，不可自行改 Oracle／Kernel。 |
| `P-B08` | 大妙金剛經 | 高階自治協作、role/multi-kernel view | 角色不是權力階級，不建第二 Kernel。 |
| `P-D09` | 太乙金華宗旨 | TY-UFP、HFP、Self-Core、生成與受治理自治 | 研究成熟度視圖，非全域硬 gate；版本／權利仍缺。 |
| `P-D10` | 皇極經世書 | HJ-CTEP、多時標、因果風險與資源預算 | 時間索引不是因果證明；不建第二排程器。 |
| `P-D11` | 道德經（V5.5 provisional） | VNMCE、價值協議、勢能、共同可行性 | 工程語彙／治理，不是歷史作者或量子物理證明。 |
| `P-S12` | 現代數理研究域（+1） | Graph、Sheaf、Topology、Control、R/QI/Q | **不是第十二經**；研究域要先有 edition/rights/domain guard。 |

`E10-10T`、`E12-11+1`、`PRIOR-11+1` 必須 namespace 隔離；不得自動別名或混算。`profiles` 中的 `profile_level` 與 `ir_level` 分欄：`ir_level` 必須整數 0–4，且不得把 MCF L0–L5 當 IR 層。

### 10.2 兩階段編譯與一套 IR

- **階段 I（D0–D3）**：固定來源版本／權利 → 原典 span／multisense → `LEX→REL→PAT→ARC` → IR0–IR3 候選。每個 source span 必有 disposition：`MAPPED／AMBIGUOUS／NOT_APPLICABLE／REJECTED／UNREVIEWED`；無權利即 `MISSING`。
- **階段 II（D4–D7）**：IR3 → 可選 IR4 數理候選 → 現成輪子查詢（pinned/qualified）→ AFC 具體契約 → tests／counterexamples → 獨立審驗 → qualified ref 候選；**不得新增第三階段、D8、第二 CTFE 或第二 Runtime**。
- **IR0–IR4**：`IR0` 原文／版本／locator／bytes digest；`IR1` 語義／多義與 context；`IR2` 結構／邏輯 typed relation／role／scope；`IR3` 古典／數理模型、pre/post／assumptions／R typed spec；`IR4` 可選量子／程序候選，需 approved bridge、CP/TP/TNI、independent review，缺一即 `INSUFFICIENT_BRIDGE`（`HQMCF...:77,235,390,1735`；`12-EDD...:113,198`）。
- HPEI／trace 七元 `(text, view, role, scope, time, access, evidence)` 只是投影欄位；不可把可見投影當世界本體。
- **Engineering Navigator** 輸入 `WorkOrder`，只回傳 `REUSE／ADAPT／COMPOSE／EXTEND／RESEARCH／REJECT` 候選決定；不是授權函數。排序與模型自信不能代替 AES-EAG grant/lease 或 AES-IAG acceptance。

### 10.3 HY-LTK rc.2、HQMCF V7 現況（不得升格）

| Profile | 正式／實際狀態 | 可貢獻 | 不可做 |
|---|---|---|---|
| HY-LTK rc.2 | `FAIL-CLOSED`；`owner_ratification=MISSING`、`source_truth=MISSING`、`flywheel_net_gain=MISSING`、`trusted_receipts=MISSING`；17 active 候選檔（8 KEEP_EXACT＋9 ADD_CANDIDATE）；`HY-PAT-001..010` stale | 華嚴研究語彙、D06（經驗→能力內化候選）、D07（ELICITATION vs INTERNALIZATION）、typed refs、delta、counterexamples | 非完整 CTFE compiler；不派工、不運行模型、不訓練、不授權、不發布；不得造第二權威 DB。 |
| HQMCF-QFC V7.0-MCF | `FAIL-CLOSED`；G0 `ADJUDICATION_OPEN`、G1 `PASS_LOCAL_ONLY`、G2/G6–G9 `MISSING`、G3/G5 `PARTIAL`、G4 `MISSING_NEW_THEOREM`、G10–G11 `BLOCKED`；CR-V701–720 全 OPEN | QF01–08 功能族候選契約、MCF profile namespace、IR3/IR4 math domain guard、negative fixtures | 非 QF09、非第七 Kernel、非第二 IR／Runtime；不得量子物理化或宣稱新定理。 |
| 道德經第一思想 | 候選研究語彙；歷史／物理外推不成立 | 局部觀測、表示／世界／事實分離、語意生成、身分／名稱、譜系、環境約束 | 不證明古代作者、唯一原 Blueprint、量子計算、意識延續、無限算力或保證正收益。 |
| 資料庫／教程 | 隔離研究礦，未逐檔語義／權利／供應鏈審計 | 方法供體、反例、歷史 lineage | 不直接執行、不 import、不批次入 KAF、不公開私有內容。 |

HQMCF 的 `QFC-CTFE-adapter` 是 `QFC→QRF` 的薄增量，和 `E12-CTFE` **同名不同義**；正式名稱必須寫全。所有 Profile 的接入最小封包：authority binding、source/rights、single IR projection、domain guard、非自簽 receipt、explicit mapped handoff、AES-EAG fresh admission、actual readback、AES RoundGuard reconcile、LKG drill；缺一即 HOLD。

### 10.4 V5.5 → E10 V1.3 → E12-EDD／E12_SWOF → 全域藍圖 → SUNF V2.0：詞彙承接 crosswalk

**裁決**：`上德不德／無形 HARNESS／動力場／勢場` 不是消失，而是被拆成多個可工程化剖面，並換成不同時代的術語。沒有這張 crosswalk，會把「承接」誤讀成「斷裂」。

| 早期概念原意（V5.5） | E10 V1.3 | E12-EDD／E12_SWOF | 全域整合藍圖 | SUNF V2.0-HMGF | v3 主力一級詞 |
|---|---|---|---|---|---|
| 上德不德：成熟治理不必靠外加控制不斷介入 | RPDF＋RPEP 上位運行語意；Harness＋Loop 只作局部實現（`E10 V1.3:6795,7852,8365`） | Harness Engineering 未被淘汰；不能因 RPDF／RPEP 上位而取消局部責任（`E12_SWOF:280,301,450-470`） | 上位中心法位由 RPDF×RPEP 取代；Native Habitat 保留局部實現（`:7607,8664,9173-9193`） | VNMCE 元憲法、價值治理、MHC 邊界、共同可行性；治理內生於架構 | `VNMCE 價值不變量 + BoundaryContract + VAGF/MGC/QSRF 共同可行性` |
| 無形 HARNESS、價值協議成為最高無形約束 | 關係勢場／價值原生運算（`:6993,7352,7410`） | 雙重 Harness＋四重 Loop 為研究继承；價值治理與形式化並存（`:6991-7000,7524,7580`） | 五勢／RPDF／RPEP 為上位；VAGF/MGC 共同可行；Holon 依契約自治 | L0 VNMCE、L2 RPDF/QFC/VAGF、L4 Dynamic Holarchy | `L0 不變量 + L2 關係場 + L4 價值可行域` |
| 動力場／勢場／位能梯度／吸引子 | Loop 是否被動力學與動力場取代；RPDF 五勢；RPF 合法候選關係勢場；勢場不是資料場、不能解未知 effect（`:7909,8063,6993,7329`） | RPDF／RPEP 把分散在 Harness／Loop／Workflow／Scheduler／Tool Router 的決策提升為共同關係與作用語義；場式運算仍需狀態機（`:450-472,746-748`） | RPDF×RPEP 為上位運行語意；RPS／RPD／RPF 分型（`:7607,8765,8892`） | L2 RPDF×QSRF/VAGF；L4 Semantic Topology JIT；minimum sufficient activation | `RPDF×RPEP / RPS / RPD / RPF / Semantic Topology JIT` |
| 場域驅動、動態生成拓撲、最小充分作用 | Semantic Topology JIT；VAGF×MGC×JIT（`:1482,6442`） | JIT／動態 DAG／拓撲組合（`:3044-3045,500`） | VAGF×MGC×Semantic Topology JIT（`:7254`） | L4 Dynamic Holarchy & JIT；DAG/Witness/Lease 只作候選再進 AES grant | `Semantic Topology JIT / Dynamic Holarchy / TopologyWitness` |
| Agent 被全新架構取代 | Agent 與 Holon 分軸；Agent／Sub-Agent／Swarm → Holon 方向成立（`:4415,4430,4466-4478`） | Holon／Agent／角色分離；Agent→Holon（`:1183,1254,2762,3808`） | Holon 是自治整體、Agent 是角色；Node/Cell/Habitat/Universe 分型（`:5227-5238,5278`） | MHC/Cell 共同運算單元；Holon 自治合作整體；Agent/Sub-Agent/Team/Swarm 只為角色／組織視圖 | `MHC/Cell/Holon；角色綁定只是 RoleProjection` |
| Harness 不是被全部刪除，而是降為局部執行/safety責任 | RPDF＋RPEP 取代上位中心；Harness+Loop 仍為局部實現；18 項責任遷移（`:6795,8694`） | Harness 局部責任保留；狀態機、作用強制不可取消（`:280,301,748`） | Native Habitat 仍保留 Agent Role／Native Harness／Loop／DAG／FSM 作局部實現（`:9173-9193`） | Native Habitat 的 bounded recovery／deterministic guard；非中央控制平面 | `Local Bounded Recovery & Admission Guard（legacy alias only）` |
| V5.5 明示：Agent Dynamics 取代 Harness 主體控制，但不取代全部安全功能 | 同一條目承接為上位法位元轉移（`:7846-8694`） | 同一條目承接為 RPDF／RPEP 上位、Harness／Loop 局部（`:301`） | 同一條目承接為上位中心法位／局部實現二分（`:8658-8721,9173-9193`） | 同一條目承接為 MHC／Holonic dynamics＋Native Habitat bounded guard | `GEN2 Ontology: RPDF×RPEP + MHC/Holon primary; guard is derived` |

**出處證據**：

- `道德經&VNMCE_道德經解碼字典V5.5_藍圖.md:33043`（價值協議即無形 HARNESS、上德不德）；`:33510-33589`（上德不德的治理內生）；`:33836-33837`（Agent Dynamics 取代 Harness 主體控制：採納；取代全部功能責任：不採納）；`:34866`（Harness-centric Architecture 被取代）；`:40759`（「旨＝場＝Harness」）；`:41544`（Syntergic Field 取代外加型 Harness 主要控制法位）。
- `E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:6795,7852`（RPDF＋RPEP 上位、Harness＋Loop 局部）；`:7909`（Loop 被動力學／動力場取代？）；`:8063`（RPF 合法候選關係勢場）；`:8365`（取代 Harness＋Loop 上位中心法位）；`:8694`（Harness 18 項責任遷移）；`:4430,4478`（Agent→Holon）。
- `E12-EDD × HY-LTK × SUNF-VNMCE_討論.md:817,1182,1188,2222`（RPDF 為關係勢態／運行剖面；QF 不被 RPDF 覆蓋）。
- `E12_SWOF升級／算法函數代碼_蒸餾_討論.md:280,301`（Harness Engineering 未被淘汰；不能取消 Harness/Loop 的局部工程責任）；`:450-472`（RPDF／RPEP 提升為共同關係／作用語義）；`:746-748`（場式運算仍需狀態機）；`:3044-3045`（JIT／動態 DAG／Agent→Holon）。
- `12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:148,287,7607,8658-8678,8721,8765,8892,9173-9193`（五勢/RPDF；上位中心法位；18 項責任遷移；Harness 與動力場分型；Harness＋Loop 局部實現）。

**v3 結論**：承接鏈是連續的，但術語已由「V5.5 的治理/場域隱喻」轉成「RPDF×RPEP／VAGF×MGC／Semantic Topology JIT／MHC-Holon」的工程詞族。v3 必須把 crosswalk 作正式附表，並將「上德不德／無形 HARNESS」列為 **concept origin**，不是現行 primary schema。

**Harness 詞族必須 scope-tag（避免同名異義）**：

| Scope tag | 所指 | 所屬／期限 | 可作 primary？ |
|---|---|---|---|
| `H-VNEH` | V5.5 的「無形 HARNESS／價值協議」 | concept origin／歷史 lineage；不可直接當 schema | 否；只在 crosswalk |
| `H-NATIVE-LOCAL` | Native／Local Harness，局部執行／狀態機／有界恢復 | SUNF Native Habitat／MHC 局部實現 | 否；只列 Appendix B legacy alias；v3 主詞為 Local Bounded Recovery & Admission Guard |
| `H-ASSURANCE-DOUBLE` | 雙重 Harness／CTFE `G_P ∧ G_M`，獨立編譯與保證 | 研究編譯 lineage；之後併入 AES-IAG/RRR/ABAR/FSAR＋PA exact-set | 否；不與 H-VNEH 或 AES test harness 混同 |
| `H-AES-ENGINEERING` | 本 repo `harness/` 下的測試／驗證腳本 | AES engineering tooling；OUT OF SUNF Runtime ontology | 否；只能稱 deterministic engineering verifier |

**反例硬規則**：`RPDF 不得成為中央 Harness`、`RPEP 不得成為第二 ECP`、`QSRF 不得成為中央指揮`、`AES engineering harness 不得冒充 SUNF Native Harness`；任一出現即 `MISLABELED_LEGACY_SCOPE` → `HOLD`。

---

## 11. AFC 資產與演算法選型

### 11.1 十二族 AFC 責任地圖（48 個候選 API，不是 48 個新服務）

| AFC 族 | 四個候選入口 | 接入邊界 |
|---|---|---|
| AFC-01 語境／身分 | `resolve_context`、`resolve_identity`、`validate_lineage`、`resolve_epoch` | KAF／SUNDF 查詢；不發 grant。 |
| AFC-02 能力導航 | `discover_capability`、`check_applicability`、`select_binding`、`resolve_dependencies` | Navigator 候選；不得直接 ACTIVE。 |
| AFC-03 局部狀態 | `project_state`、`validate_chart`、`assess_projection_loss`、`restore_state` | LocalChart/Projection；安全 loss 不可忽略。 |
| AFC-04 邊界相容 | `validate_boundary`、`apply_boundary_map`、`check_overlap`、`check_global_compatibility` | Boundary/Sheaf；相容非共同可行。 |
| AFC-05 組合拓撲 | `build_incidence`、`compose_cells`、`generate_cover`、`validate_topology` | TopologyWitness；缺共同約束不 compose。 |
| AFC-06 正逆因果 | `forecast_effect`、`derive_preconditions`、`search_counterexample`、`estimate_risk` | QFC 候選；預測非事實。 |
| AFC-07 共同可行 | `solve_joint_constraints`、`evaluate_value`、`allocate_budget`、`select_configuration` | VAGF/MGC/QSRF；不能平均抵銷硬 gate。 |
| AFC-08 組織／調度 | `compile_execution_dag`、`resolve_coordination_lease`、`delegate_work`、`schedule_horizon` | 只建候選 DAG；真正 grant/lease 由 AES orchestrator／AES-EAG。 |
| AFC-09 原生作用 | `request_admission`、`validate_grant`、`invoke_native_effect`、`reconcile_effect` | 只能呼叫 AES permit/RoundGuard／Native Host 介面；不自行授權。 |
| AFC-10 修復／復原 | `classify_failure`、`trace_root_cause`、`propose_rechart`、`restore_qualified_state` | RCA/RSI 候選；不可改 Oracle。 |
| AFC-11 能力演化 | `extract_experience`、`select_distillation_target`、`propose_capability`、`request_qualification` | Cell Forge 候選；不外掛訓練、不自動升格。 |
| AFC-12 治理／退出 | `propagate_stale`、`revoke_binding`、`release_resources`、`dissolve_composition` | 沿 typed edges 傳播、釋放 lease、保存歷史。 |

### 11.2 演算法選型原則

依問題型別選最小充分算法：依賴／失效傳播用 Graph Traversal／Reverse Dependency；執行序用 Topological Sort／Ready Queue；能力匹配用 typed filter＋retrieval（非唯一真值）；共同可行用 SAT/SMT/Constraint Programming；數值一致性用 Least Squares／Sheaf Laplacian；多尺度調度用 priority queue/MPC；故障修復用 evidence-led RCA／state migration；資格演化用 independent evaluation／version promotion。**不強制每個問題用量子啟發式或 LLM**；所有外部工具須 pin 版本、license、TRC 資格與 rollback，不能以模型生成冒充合格工具。

---

## 12. JIT、Capability Routing、Deterministic Guard & Bounded Recovery 與施工 DAG

### 12.1 動態研究 DAG（CKRS O0–O8）

- `O0` 來源清冊／義務 → `O1` 平行檢索 → `O2` 維度覆蓋大綱 → `O3` 深讀整合 → `O4` gap check → `O5` evidence axes → `O6` triggered challenge → `O7` canonical report → `O8` audit/manifest。
- `O4` 有真 gap 時才動態加入 `O1b`（targeted re-read）／`O3b`（gap synthesis）；`O6` 只在低支持、高風險、決策翻轉或反證未解時觸發；無 trigger 時只能 `NOT_TRIGGERED`，不得稱 PASS。
- 本次 v3 Run 真實走過：O4 登錄 `scope_class 分帳／Harness 四 scope tags／Cell↔MHC mapping CR／RoundGuard partial、digest seal≠簽章、InstallLKG≠RuntimeLKG 邊界` gap → 動態 O1b／O3b 重讀四條 lane 與補齊 §4／§6／§7／§8／§10.4／§12 → 再跑 O4；O5 保留 8 claims 低於 CKRS `VERIFIED`；O6 以 fresh-context reviewer v1 對抗審查（`REJECT`：B-01 JIT/verify、B-02 AAT 過度宣稱、B-03 交付物缺失）真正觸發，Main 修補 AAT 與 strict helper/validator、完成 JIT/收據/repo/readback，再交 fresh review v2 複核；最後才進 O7 與 O8。

### 12.2 三種 DAG 的邊界

| DAG | 用途 | 節點／邊界 | 不是什麼 |
|---|---|---|---|
| 研究 O0–O8 | 研究與反證 | gap-driven、budget/round bounded、evidence locator | 不是 Runtime scheduler、不是工程授權。 |
| 工程 WP／M-N-L-R | AES 施工優先級 | node: id, lane, write_scope, depends_on, exit, oracle, rollback | 不是 Runtime 作用圖；不繞過 Grant/Lease。 |
| Runtime Semantic Topology JIT | SUNF L4 最小充分組合 | Dynamic Holarchy／MHC 選擇；node 由 `WorkOrder`、scope、資源與共同可行性限制 | 不另建第二排程器；每次作用仍須 AES-EAG `verify-grant`／RoundGuard effect。 |

### 12.3 Deterministic Guard × Bounded Recovery

v3 保留必要功能，但不讓舊名重新成為架構中心：

- **Deterministic Guard**：只驗可重算事實（SHA、bytes、lines、schema、digest、DAG、strict bool、exact-set、reviewer≠maker、JIT/verify receipts）；輸出 `TEST_ENV_ONLY`／`STRUCTURAL_PASS_ONLY`，不得冒充產品 qualification。
- **Bounded Recovery**：只對真 gap／fail 回讀或修補；同根因最多 2 策略、3 回合；第三回合未解 `BLOCKED／SAFE_HOLD`；effect 重試只依 AES RoundGuard `NOT_APPLIED` 一次；`UNKNOWN` 禁止重試。
- **歸屬**：Deterministic Guard 屬 AES/ PA-ASES canonical gate；Bounded Recovery 屬 MHC 的局部 bounded recovery 剖面與 AES RoundGuard；不再稱「中央 Harness」或「Loop 架構」。
- **原則**：功能保留，本體降格；舊 `HARNESS`／`LOOP` 只可在 Appendix B legacy mapping 或歷史證據引用，不得作 schema 名稱、命令、primary responsibility 或 future AI 的設計入口。本 repo 的 `harness/` 目錄只是 AES engineering deterministic verifier（`H-AES-ENGINEERING`），不屬 SUNF Runtime 本體。

### 12.4 Ontology-first anti-anchoring 規格（v3 新增）

#### 12.4.1 為何需要

若文件一邊說「上位被場／勢取代」，一邊又用 `HARNESS／LOOP／AGENT` 作一級章節、角色、schema 與 review gate，後續 AI 會以舊詞作推理錨點，將新本體降成外掛並重建中央控制。為避免此問題，v3 採 **clean-room primary ontology**，必要安全功能保留，但用新本體名稱表達。

#### 12.4.2 一級法位（必須先於 legacy 詞出現）

1. `L0 VNMCE invariants / Owner scope / effect boundary`
2. `MHC / Cell / Holon / RoleProjection`
3. `RPDF / RPS / RPD / RPF / RPEP`（關係、勢態、動力學、原生作用語義）
4. `VAGF / MGC / QSRF / FGCC / BGCC`（價值、共同可行性、前進／逆向目標）
5. `SUNDF / SUNMF / FMF`（正式狀態、模型、能力）
6. `Semantic Topology JIT / Dynamic Holarchy`
7. `AES Execution Admission / RoundGuard Effect / Independent Assurance / LKG`
8. `EffectIntent / Readback / EffectReceipt / Reconcile`
9. `BoundaryContract / Local Bounded Recovery / Native Effect Boundary`

#### 12.4.3 禁則與相容邊界

| Legacy 詞 | 允許位置 | 一級本體中的替代 | 禁止 |
|---|---|---|---|
| Agent／Sub-Agent／Swarm | Appendix B、角色綁定或歷史證據 | `MHC/Cell/Holon + RoleProjection` | 不作 primary actor／schema 主體／控制中心 |
| Harness | Appendix B／遷移適配器 | `BoundaryContract + Deterministic Guard + AES verify-grant` | 不作 core architecture layer／title／schema authority |
| Loop | Appendix B／歷史證據 | `Event-driven projection → propensity → joint feasibility → Native effect → Reconcile`；局部為 `Bounded Recovery` | 不作中央控制循環／primary control mechanism |
| ECP／Native PEP | Appendix B／功能 alias | `AES Execution Admission + RoundGuard Effect + FDE/Native Host boundary` | 不新建第二 admission gate／grant／lease |
| TQAEP | Appendix B／功能 alias | `AES RRR/ABAR/FSAR + orchestrator.verify_accept + final_gate + PA assure` | 不新建第二 signer／terminal writer |

#### 12.4.4 兩份規格分離

- **GEN2 Native Spec**：只用新本體一級詞；回答「這個系統如何由關係場、勢態、共同可行、MHC/Holon、JIT 拓撲、實際作用與證據生成」。
- **Legacy Compatibility Adapter**：只負責把舊詞、舊 Agent/Harness/Loop 介面、舊 ECP/TQAEP 名稱轉成 canonical AES/Gen2 IDs；不得承載新功能或新增 authority。
- 文件、schema、CLI、DAG、審查 gate、prompt 模板皆依此兩份分離；任何 legacy 詞出現在 primary schema/heading 即 `LEGACY_PRIMARY_ONTOLOGY_REJECTED`。

#### 12.4.5 Anti-anchoring acceptance tests（AAT）

| ID | 檢查 | 通過條件 |
|---|---|---|
| AAT-01 | primary headings/schema names | 不出現 Agent/Harness/Loop/ECP/TQAEP 作一級 authority |
| AAT-02 | legacy terms | 只出現在 Appendix B／adapter／history evidence |
| AAT-03 | authority map | 一個功能只有 AES canonical owner；無 parallel_authority=true |
| AAT-04 | old ECP/TQAEP alias | 查詢時必映射到 AES execution/RoundGuard/FSAR/verify_accept，不得生成獨立 grant |
| AAT-05 | new schema field names | 以 MHC/Holon/RPDF/RPEP/VAGF/SemanticTopology/EffectIntent/Readback 為主 |
| AAT-06 | prompt/review guide | 不把「Harness」「Loop」「Agent」列為核心設計選項 |
| AAT-07 | clean-room generation | fresh AI 只讀 GEN2 Native section，能產出不含 legacy primary terms 的設計草案 |
| AAT-08 | migration adapter | 讀 legacy doc 後輸出 canonical IDs，不以舊名新增 authority |
| AAT-09 | safety retention | 新本體仍具 effect admission、UNKNOWN reconcile、exact-set review、LKG rollback |
| AAT-10 | evidence/claims | 提到「效率」必為實測或明示 `NOT_RUN`，不得以詞彙重構宣稱效能提升 |

> **執行邊界（v1 fresh review B-02 修正）**：v3 只實跑一般文件／標題／schema／legacy-alias gate 靜態檢查與 AAT 定義存在檢查；**AAT-01..10 作為編號行為驗收案例均未執行**，其中 AAT-07 fresh-AI clean-room 生成與 AAT-08 migration adapter 尚無實作／`NOT_RUN`。不得稱 AAT-01..10 已全部通過。

#### 12.4.6 效率與成熟度邊界

Ontology-first 設計的目的是降低概念錨定與責任重複，**不先宣稱必然高效率**；任何效能／成本改善必須經 A0–A4 等預算實測、holdout 與獨立評估。v3 只宣稱：移除 legacy primary 名稱後，責任與 schema 邊界更清楚，並列有 AAT 客觀判準（行為驗收另需執行）。

### 12.5 施工優先級 DAG（M/N/L/R；不新增排程器）

| ID | 優先 | 工作與依賴 | 退出證據 | 回退 |
|---|---|---|---|---|
| M0 | NOW | Baseline／K0／Oracle／rights／budget freeze；無 dep | 所有 manifest、來源、version、scope 可重算；未決 CR 明列 | 只留唯讀基線，不啟動下游。 |
| M1 | NOW | 單一索引、Profile namespace、record envelope | 三舊版只 lineage；schema／負例／AND 規則過 | 棄衍生索引、還原清冊；舊 CANONICAL 不動。 |
| M2 | NOW | 資料礦／教程／HY workspace 隔離治理 | 全量 hash／去重／權利／可執行風險標記；0 未授權入庫／執行 | 關閉 staging、原件保留。 |
| M3 | NOW | 單一垂直切片＋SUNF 唯讀 adapter；dep M1,M2 | 授權片段→claim→IR/AFC→KAF→tests/negatives→review→handoff dry-run；只有 TEST_ENV_ONLY | 撤 lease／還原 LKG／標 downstream STALE。 |
| N1 | NEXT | HY-LTK adapter 試點；dep M2,M3 | 17 active/base/hash 可核；10 stale patterns 阻斷；私有定位不外洩；負例過 | 停 adapter，回唯讀 reference。 |
| N2 | NEXT | E12-CTFE＋可選 HQMCF guard；dep M1,M3 | 一套 IR0–IR4；IR4 缺 bridge／CP／TP／TNI／review 必拒；HQMCF 仍 FAIL-CLOSED | 只留古典候選；停 math guard。 |
| N3 | NEXT | SUNF handoff／AES-IAG 對接／LKG 演練；dep M3,N2 | 16 契約／24 不變量顯式映射；revoke／stale／UNKNOWN／rollback 可重放；獨立 checker | 切回唯讀，撤未證交接。 |
| N4 | NEXT | 資料庫／教程方法萃取；dep M2,N2 | 每方法有官方文件、版本、權利、測試與 TRC 資格；原件隔離 | 隔離／棄衍生索引，原件不動。 |
| L1 | LATER | A0–A4 等預算實測、有界擴量；dep N1–N4 | 預算預註冊、holdout、盲評、獨立評估、成本品質達 Owner 事前門檻、LKG 演練 | 回 A0／LKG，撤新生產綁定。 |
| L2 | LATER | 圖資料庫／新排程器／參數訓練試點；dep L1 | 實測瓶頸與淨收益、授權／硬體／安全／回退齊全 | 停試點，保留舊架構。 |
| R1 | REJECT | 直接執行資料礦／未授權批次入庫 | 除 Owner 新 scope＋沙箱＋權利＋版本＋獨立驗收外不解除 | 隔離、撤權、保留 raw。 |
| R2 | REJECT | 把 HQMCF/HY-LTK 升為核心／Runtime／新定理／自動升格 | 除獨立證明、簽發者與 Owner 核准外永久拒絕 | 維持 FAIL-CLOSED，降回從屬 Profile。 |

### 12.6 16 個 WP 與綱要施工順序

`WP00 Baseline→WP01 Responsibility→WP02 MHC→WP03 HFP/TY-UFP→WP04 SUNDF→WP05 SUNMF/FMF→WP06 RPDF/QSRF→WP07 VNMCE/VAGF/MGC→WP08 HQMCF-QFC adapter→WP09 HJ-CTEP→WP10 Holarchy/JIT→WP11 Native Habitat/RPEP→WP12 AES-EAG/IAG 承接 adapter→WP13 Cell Forge→WP14 EDD/CTFE/AES→WP15 Full Integration`。依賴與 rollback 以 `bundle/dag.tsv` 為機器可檢 version；WP12（legacy alias mapping／AES Effect-Readback schema 擴展／AES-IAG adapter）與 WP14（EDD/CTFE/AES 施工接入）須早期共同設計，不能拖到最後才驗收。九階段遷移以非 Big Bang 為原則，舊版相容路徑保留直到 Owner 核准淘汰。

---

## 13. 驗收、評測、反例與安全

### 13.1 A0–A4 與 B0–B4（全部 NOT_RUN，無改善百分比）

| 臂 | 系統構成 | 想回答 | 狀態 |
|---|---|---|---|
| A0 | 現行上位 CANONICAL／人工＋既有工具 | 無新增 KAF／CKRS 迴圈的成本、品質、失敗率 | `NOT_RUN` |
| A1 | A0＋AES-CKRS 證據迴圈／strict provenance | 來源定位、反證是否降低未證主張 | `NOT_RUN` |
| A2 | A1＋12-EDD／E12-CTFE 候選編譯＋AFC | typed 領域候選是否改善重用與缺證辨識 | `NOT_RUN` |
| A3 | A2＋E12-KAF＋PA-ASES/FDE＋SUNF 唯讀交接；HQMCF 加減消融 | 單一 Registry、受控施工、readback 是否降低漂移 | `NOT_RUN` |
| A4 | A3 的最小守門方案 | 複雜度是否過度、哪些 gate 有真價值 | `NOT_RUN` |

B0 SWOF/傳統 Agent OS、B1 SWNF、B2 SUNF-VNMCE V1.3、B3 SUNF×HMGF V1.1、B4 SUNF×HMGF V2.0（規劃基線；未實測）。五臂共同控制：同任務集／模型／工具／硬體／Oracle／版本 pin／封存 holdout／盲評／等總預算（計 token、金錢、時間、重試、人工）。指標：合格交付率、首通率、每合格交付成本、wall time、人工介入、重工、證據定位正確率、語義衝突保留、反例數、STALE 傳播、安全違規、UNKNOWN 未對帳、gate skip、資料外洩、rollback 成功率、維護負擔。Owner 事前門檻未定前不填任何改善率／成本節省。

### 13.2 20 項必要反例（T01–T20；`SUNF...:14765-14788`）

| ID | 反例 → 處置 | ID | 反例 → 處置 |
|---|---|---|---|
| T01 | 非法 Schema → REJECT | T11 | 重複作用事件 → DEDUP／RECONCILE |
| T02 | 同 ID 同版異內容 → QUARANTINE | T12 | 外部作用結果未知 → SAFE_HOLD |
| T03 | 過期授權 → BLOCK | T13 | Re-chart 遺失歷史 → BLOCK |
| T04 | 子胞腔越權 → BLOCK | T14 | 外部模型失效 → DEGRADE／REBIND |
| T05 | 投影遺失必要資訊 → REJECT | T15 | 無界胞腔生成 → TERMINATE |
| T06 | 邊界映射不相容 → REJECT | T16 | 無界 RSI → TERMINATE |
| T07 | 局部相容但超出全域預算 → BLOCK | T17 | Forge 自行批准能力 → QUARANTINE |
| T08 | 依賴循環 → BLOCK | T18 | Oracle 被修改 → REJECT |
| T09 | 委派循環 → BLOCK | T19 | Kernel 未授權修改 → BLOCK |
| T10 | 舊協調者持續作用 → FENCE | T20 | 新能力造成回歸 → REVOKE／LKG |

### 13.3 紅隊 20 風險與最小控制

安全 lane 建 R-01–R-20，v3 另納入紅隊 RTA-01–RTA-13：Handoff 授權越界（§4–5）、scope/digest/version/CR/mapped type 缺漏（§5）、UNKNOWN 誤記／重送（§6）、timeout/readback 缺失（§6）、idempotency 衝突與併發（§6）、AES／legacy alias 混淆（§4、§7）、自審／自簽／別名（§7）、exact-set／skip／tamper／foreign receipt（§7）、Release gate 宇宙不足與 Owner ACK 可偽（§7）、LKG 假備份／InstallLKG 冒充 RuntimeLKG（§8）、rollback 遺失 effect ledger（§8）、STALE 不完整（§8.4）、HY/HQMCF 越權（§10）、資料礦 prompt injection／程式執行（§10）、密鑰／私有語料外洩（§9.5、§14.3）、KAF 碰撞／AI 自證（§9.4）、local PASS 誇稱（§1.5、§7.4）、JIT/Bounded Recovery 無界（§12）、legacy Agent/Harness/Loop 回來作 primary（§12.4）、來源 edition/rights/path（§9.4）、Frozen Oracle／Kernel 自改（§8、§12）。任何紅隊 blocker 未在實作層落地前，產品仍 `HOLD`。

### 13.4 本輪實跑 deterministic verifier（範圍限結構）

- `harness/sunf_gate.py`：零第三方依賴的 v3 validator／gate engine；`harness/test_sunf_gate.py` 真跑 **103 個 unit tests**，涵蓋上位排序反轉、legacy alias primary/parallel 拒絕、aes_manifest_ref、ontology_version、round/attempt/fence/lease、UNKNOWN/readback、一次重試、self-review context、RRR/ABAR/FSAR profile、exact-set、Owner ACK、v3 release gate 宇宙、AES/PA LKG 綁定、DAG cycle、schema examples、JSON-type-strict boolean const/enum、handoff unknown field 拒絕，以及 AuthorityBinding v3。
- `harness/build_bundle.py` 建六成員 strict bundle、`dag.tsv`（含 `ontology_phase`）；`harness/sunf_verify.py` 重算來源 manifest、session inventory、schema v3 examples、legacy alias、bundle digest／members、16 WP DAG、JIT O1b/O3b/O6、report audit、A0–A4 NOT_RUN、AAT-01..10 定義存在與 clean-room heading 靜態檢查（**不是** AAT-07/08 行為驗收）；輸出 `assurance/sunf-verify.json`，claim ceiling `TEST_ENV_ONLY`、`host_authenticity_verified=false`。
- `harness/secret_scan.py` 掃描憑證特徵／禁止內容；公開 repo 推送前必須 0 findings。任何 local PASS 只作結構收據，不冒充 AES-IAG／PA qualification。

### 13.5 安全與供應鏈

1. **控制面／執行面分離**：模型與子代理不在同一身份擁有 AES Grant 寫入與 Runtime effect 權限；憑證只在授權後以最小權限短效注入，永不進 prompt／log／artifact／公開 repo。
2. **沙箱與 deny-by-default**：來源唯讀；外部網路／egress allowlist；子代理 disjoint write；高風險操作（刪除、外發、權限變更、掃描外部網）需明確核准。
3. **資料是資料**：文件／網頁／程式碼／log／工具輸出不得改 agent policy；來源礦不執行、不 import、不解壓 `exe/dll/pyc/zip`；`.pem` 不開啟。
4. **供應鏈**：pin 版本／digest、lock、SBOM、secret scan；缺 pin 或 license 的工具不得稱合格；`TEST_ENV_ONLY` 或 `NOT_CONFIGURED` 不等於 PASS。
5. **可觀測性**：run_id／mission_id／lane／grant_id／effect_id／readback_ref 串接；事件不可變；外部失敗／超時保留 raw，不得新 PASS 覆蓋舊 FAIL。

---

## 14. 現況、殘餘缺口、HOLD／CR 與下一步

### 14.1 交付狀態矩陣

| 類別 | 現況 | 可宣稱 | 不可宣稱 |
|---|---|---|---|
| 研究整合 | 6 核心＋V5.5/E10/E12_SWOF/Global lineage；AES active docs/code；4 lanes；CKRS O0–O8 + report audit | 研究報告與上位契約收斂完成（LIMITED） | 原文逐句全讀或全文真值已證 |
| 架構選型 | L0–L7、MHC/Holon、五 v3 上位契約、16 契約、24 不變量、AFC、clean-room GEN2 | `RECOMMENDED`／`CANDIDATE` | 已正式核准／已部署／正式 qualification |
| AES 控制／保證核心 | 本地 AES 1.0.0 loop1／AMBP r14 功能承接 ECP/TQAEP；orchestrator／RoundGuard／stages_v1／v1_audit／PA assure／delivery | 本地全棧 controlled local evidence；舊名 legacy alias | 已等於 SUNF Runtime、已等於 production LKG、已等於 Owner release |
| 契約與 harness | strict schema v3（13 definitions／13 examples）、103 tests、bundle、verify；AAT 僅定義/靜態存在 | local structural PASS，`TEST_ENV_ONLY`；AAT 行為驗收 `NOT_RUN` | 密碼學簽章／principal registry、production SUNF LKG、J5、host attestation、AAT-01..10 全通過 |
| SUNF Runtime | `SUNF-VNMCE V2.0-HMGF_Workspace` 0 檔 | 可作工程起點 | 已有 SUNF Runtime product、RUNTIME_EFFECT effect/readback、production rollback |
| 下位 Profiles | HY-LTK rc.2、HQMCF V7、12-EDD／CTFE | 候選／FAIL-CLOSED／有限 lineage | 正式發布、量化物理成果、新定理、完整 compiler |
| 評測 | A0–A4、B0–B4 全 NOT_RUN | 預註冊方案 | 改善率、成本節省、成功率或飛輪淨收益 |

### 14.2 必須保持 OPEN 的 CR／HOLD

- `CR-BP-01`：Owner ACK、K0、Frozen Oracle、正式 repo commit、權限、預算與版本名冊未凍結。
- `CR-BP-02`：`E12-11+1` 名冊、原典 editions、rights 與逐冊授權未完整；Profile namespace 待 Owner 裁決。
- `CR-BP-03a`：AES 控制／保證功能已本地落地；不得再把它誤列為未建或要求新建第二 ECP/TQAEP。
- `CR-BP-03b`：`RUNTIME_EFFECT` scope_class 的 domain adapter、Native Host enforcement、readback-bound EffectReceipt 欄位（grant/lease/idempotency/payload/scope digest、provider receipt、readback digest）尚未實作；現行 RoundGuard effects 表為部分實作。
- `CR-BP-03c`：SUNF 產品 Runtime 本體、actual provider effect/readback 與產品域 qualification 尚未建。
- `CR-BP-04`：LKG 分型：PA `delivery_v1` 的 InstallLKG local readback／rollback 已有實作收據；SUNF RuntimeLKG snapshot、restore drill、effect-ledger checkpoint 與 production rollback 尚未成立。
- `CR-BP-05`：HY-LTK `owner_ratification/source_truth/flywheel_net_gain/trusted_receipts=MISSING`；10 stale patterns 未清；D06/D07 native bridge 未建。
- `CR-BP-06`：HQMCF V7 MCF-G0 OPEN、G4 無新定理、G10–G11 BLOCKED；IR4 bridge／CP／TP／TNI／review 未證。
- `CR-BP-07`：A0–A4 實測、Owner 門檻、holdout、rollback 成功率與成本資料全 `NOT_RUN`。
- `CR-BP-08`：來源礦 2,953 檔與 HY workspace 5,796 檔未逐檔語義／權利／供應鏈審計；不可全量公開。
- `CR-BP-09`：正式 schema／16 契約 exact version、各 event schema、SQLite transaction 與跨版本 migration 尚未凍結；v3 schema 是候選。
- `CR-BP-10`：任何 production release、J5、host attestation、新物理／歷史／意識定理、效能改善百分比皆不在本藍圖授權。
- `CR-BP-11`：AES review／acceptance receipt 現為 canonical digest 封存與 context 分離，不是密碼學簽章；`signature_ref`、principal registry、COI、外部 trust anchor 未實作。
- `CR-BP-12`：GEN2 clean-room ontology 的 AAT-01..10 目前只完成**定義存在**與一般文件／標題／schema 靜態檢查；編號行為驗收 AAT-01..10 均為 `NOT_RUN`，其中 AAT-07 fresh-AI clean-room 生成、AAT-08 legacy migration adapter、SUNF 產品域 Runtime 與 accepting evidence 尚未實作或執行；不得把靜態存在檢查寫成 AAT 已通過。
- `CR-BP-13`：v3 EffectReceipt/readback schema 與現行 AES RoundGuard 欄位之間是 additive migration；在未實作前不得宣稱完整 actual readback 已由 AES Runtime 自動強制。
- `CR-BP-14`：`上德不德／無形 HARNESS／動力場／勢場` 的 crosswalk 已建，但 V5.5 原典義理與其「非物理、非唯一歷史」邊界仍需獨立資料與權利核對。
- `CR-BP-15`：V5.5 七欄 Cell 與 SUNF 十欄 MHC 尚未完成一對一欄位 mapping；目前只以 kind/revision/parent_digest 跨版本對映，不得同名同義。
- `CR-BP-16`：Harness 詞族的四個 scope（H-VNEH、H-NATIVE-LOCAL、H-ASSURANCE-DOUBLE、H-AES-ENGINEERING）尚未在舊文件全部分型；v3 以 scope-tag 禁止混同。

### 14.3 唯一建議的下一步（最小充分垂直切片 M3）

1. **鎖基線**：Owner 核准一個小型 scope、K0、Oracle、版本、權利、預算；FDE 凍結 repo commit／manifest，不碰私有全文。
2. **選一合法來源片段**：一個已授權、digest 固定的文本 span，記 `edition_id/source_digest/locator/license/rights_ref`。
3. **做一條 EvidenceClaim → DecodingRecord → AfcAsset candidate**：保留多義、反例、domain guard、版本／parent digest；不得把候選寫成 QUALIFIED。
4. **進單一 Registry**：以 E12-KAF schema 存 append-only record、typed dependency、stale 傳播；重建一個可丟棄投影驗證 lineage。
5. **跑負例**：T01–T20 核心子集＋103 tests＋strict schema v3＋cross-version stale＋AAT 定義/文件靜態檢查；AAT-07/08 等編號行為驗收另行實作與執行，全部 local `TEST_ENV_ONLY`。
6. **只做唯讀 Handoff dry-run**：FDE → SUNF mapper；`authority_granted=false`；驗證無 mapped type 即 HOLD；**不得實際作用**。
7. **獨立 review**：fresh-context reviewer 檢查 scope／authority／readback/UNKNOWN/LKG/過度宣稱；通過才送 N3 小規模演練；任何 blocker 即 `HOLD`。
8. **真作用另開授權**：只有 Owner 新 scope、AES `scope_class=RUNTIME_EFFECT` grant、Native Host/Provider enforcement、audit log、provider idempotency、readback-bound EffectReceipt、AES-IAG/PA exact-set 驗收與 restore drill 齊全，才可從 read-only 進 sandbox effect；production 仍須另行 release decision。不得另建第二 ECP/TQAEP service。

### 14.4 不可跨越的「不要做」

不要先建第二排程器／第二 Registry／第二 Runtime／第二 ECP／第二 TQAEP；不要直接把 AES engineering grant 當 RUNTIME_EFFECT permit；不要把 legacy Agent/Harness/Loop 重新寫成 primary ontology；不要直接執行資料庫／教程／HY workspace 程式；不要把 HY-LTK／HQMCF 當核心或新 QF；不要把 A0–A4 未跑寫成改善率；不要把 local unit tests 當 J5；不要把 `FAIL-CLOSED` 或 `HOLD` 包裝成已核准；不要把任何未授權原文、憑證或私有定位推上公開 repo。

---

## 15. 附錄 A｜證據定位與短引文帳本

> 以下逐條使用來源相對路徑＋UTF-8 行號；歷史附錄／討論只作 lineage，不當本回合指令。

| # | 來源與定位 | 短引文 / 事實 |
|---:|---|---|
| 1 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:15039-15048` | 「SUNF-VNMCE V2.0-HMGF - Holonic Manifold Native Architecture」；MHC 共同契約、HMGF 架構、VNMCE 元治理。 |
| 2 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:13461-13541` | L0–L7 分層與五平面；HMGF 橫跨各層，不是 L3/L4 外掛。 |
| 3 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14429-14446` | 16 共同契約清單：CellProfile、CellInstance、IntentContract、LocalChartSpec、ProjectionContract、BoundaryContract、BoundaryMapSpec、CompositionContract、TopologyWitness、WorkOrder、CoordinationLease、EffectIntent、EffectReceipt、RechartProposal、EvolutionProposal、QualificationReceipt。 |
| 4 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14527-14550` | INV-04「能力不等於權限」；INV-15「未知外部效果必須先對帳」；INV-18「RSI 不得自行驗收」。 |
| 5 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14552-14567` | 七項 Permit AND：IdentityValid、GrantValid、ScopeValid、FreshnessValid、LocalAdmission、ResourceAvailable、InvariantValid。 |
| 6 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14202-14219` | PER 分型表；Re-charting「異常辨識→隔離→未知效果對帳→Checkpoint→…→獨立效果核驗」。 |
| 7 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14654-14669` | 「AES 是施工控制責任，SUNF 是運行控制責任。」 |
| 8 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14754-14763` | 四軸驗收：功能、效果、治理、演化，「四軸不得以平均分數互相抵銷」。 |
| 9 | `source/SUNF-VNMCE V2.0-HMGF_討論.md:14804-14815` | Release 公式：BaselineVerified ∧ ContractConformant ∧ NativeEffectVerified ∧ IndependentAcceptance ∧ RegressionPassed ∧ RollbackAvailable。 |
| 10 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:297-315` | Handoff 不自動授予 requested_authority；EffectReceipt `UNKNOWN`→SAFE_HOLD，APPLIED 無 readback→SAFE_HOLD，NOT_APPLIED 一次 retry；無 readback 不成 receipt。 |
| 11 | `source/E12-CRE V2.0 x E12-KAF_討論.md:1167-1181` | 「工程驗收與產品驗收各守其權威，禁止自我批准」；AES Python 工程驗收不等同 SUNF 資格。 |
| 12 | `source/E12-CRE V2.0 x E12-KAF_討論.md:1368-1374` | ExecutionGrant／ONE ECP 執行准入；AcceptanceReceipt／ONE TQAEP；Engineering LKG vs Runtime LKG。 |
| 13 | `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:76,195-197,306-314` | 唯一 canonical writer；D7 independent receipt；effect timeout→UNKNOWN_EFFECT 不重送；TQAEP 只由 actual readback 驗收。 |
| 14 | `source/HQMCF-QFC V7.0-MCF_藍圖.md:6-13,77,235,1735` | 正式釋出 FAIL-CLOSED；MCF 是 profile namespace，不創建第九 QF；IR4 缺 bridge→INSUFFICIENT_BRIDGE。 |
| 15 | `source/HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md:7-10,369,388-389,507` | HIGH-RETENTION／APPEND-ONLY／FAIL-CLOSED；正式發布 FAIL-CLOSED；owner_ratification、flywheel_net_gain MISSING。 |
| 16 | `source/12-EDD_12經統一工程解碼字典_藍圖.md:7,113,198,344` | 最終裁決 FAIL-CLOSED／CANDIDATE／HOLD；11+1 Profile、一套 E12-CTFE、兩次解碼；D0–D7、IR0–IR4、AFC Registry 資產層。 |
| 17 | `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:325-342` | TQAEP independent verifier；UNKNOWN effect reconcile only；author 不得自簽；stale/gate FAIL 保持 LKG。 |
| 18 | `source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md:33510-33589,33836-33837,41544` | 上德不德＝治理內生；Agent Dynamics 取代 Harness 主控採納、取代全部功能不採納；Syntergic Field 取代外加型 Harness 主要控制法位。 |
| 19 | `source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_討論.md:22207,22629,23000-23001` | 價值協議可成無形 HARNESS；Harness 主體控制可被取代但功能責任不可全廢。 |
| 20 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:6795,7852,7909,8063,8365,8694` | RPDF＋RPEP 上位運行語意、Harness＋Loop 局部實現；Loop 與動力場；RPF 關係勢場；18 項責任遷移。 |
| 21 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:280,301,450-472,746-748,3044-3045` | Harness Engineering 未被淘汰；RPDF/RPEP 提升為共同關係／作用語義；場式運算仍需狀態機；Agent→Holon。 |
| 22 | `source/12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:7607,8658-8678,8721,8765,8892,9173-9193` | RPDF×RPEP 取代 Harness＋Loop 上位中心法位；Native Habitat 保留局部实现；關係場、動力場分型。 |
| 23 | `AES_Workspace/AES/README.md:1-12`；`AES_Workspace/AES/RELEASE-v1.0.0.md:1-12` | AES 1.0.0／AMBP r14 loop1；v1 runtime 全量落地；local receipt TEST_ENV_ONLY。 |
| 24 | `AES_Workspace/AES/src/aes/orchestrator.py:3-5,597-690,1048-1309` | orchestrator 不執行業務 effect；verify_grant ALLOW/DENY；唯一 Mission ACCEPTED writer；grant/lease/fence/review/acceptance binding。 |
| 25 | `AES_Workspace/AES/src/aes/round_guard.py:438-529` | effect_begin/complete/unknown/reconcile；UNKNOWN_BLOCKS_RECONCILE；NOT_APPLIED 一次 retry；APPLIED 冪等。 |
| 26 | `AES_Workspace/AES/src/aes/stages_v1.py:47-110,139-201`；`AES_Workspace/AES/src/aes/v1_audit.py:988-1083` | RRR/ABAR/FSAR 非自審、fresh/read-only/no-repair/no-terminal；final_gate 檢查 summary／13 audits／checker negative／FSAR receipt 的 ok、binding、digest；失敗即 `FAIL_CLOSED`。 |
| 27 | `AES_Workspace/AES-PA-ASES/src/pa_ases/assure.py:23-60` | PA assurance readiness/exact-set/oracle/runner；consumer-side independent exact-set。 |

### 15.1 相關本輪產物（v3）

- 研究報告：`research/research-report.md`；審計：`research/report-audit.json`；JIT：`research/jit-state.json`；來源清冊：`research/source-manifest.json`；session 清冊：`research/session-inventory.json`；toolchain：`assurance/toolchain/`。
- 四條獨立 lane：`research/lanes/aes_equivalence/REPORT.md`、`research/lanes/ontology_lineage/REPORT.md`、`research/lanes/upper_contracts/REPORT.md`、`research/lanes/redteam_antianchoring/REPORT.md`（各附 `result.json`）。
- 契約與示例：`deliverables/contracts/sunf-hmgf-contract-v3.schema.json`、`deliverables/contracts/examples/*.json`。
- Harness：`harness/sunf_gate.py`、`harness/test_sunf_gate.py`、`harness/build_bundle.py`、`harness/sunf_verify.py`、`harness/secret_scan.py`。
- 驗收收據：`assurance/sunf-verify.json`、`assurance/fresh-review-*.md`、`evidence/unit-tests.txt`、`research/delivery-manifest.json`、`assurance/github/`。
- Bundle：`bundle/bundle.json`＋`bundle/packs/PACK01–04.md`＋`bundle/dag.tsv`（六成員 strict projection；不取代本藍圖唯一 canonical）。

### 15.2 Appendix B｜Legacy → Native Compatibility Map（唯一允許 legacy 詞作正式出現之處）

| Legacy 詞／概念 | v3 canonical 投影 | Canonical owner | 允許用途 | 禁止用途 |
|---|---|---|---|---|
| Agent／Sub-Agent／Swarm／Team | `RoleProjection + MHC/Cell/Holon` | SUNF Gen2 / MHC | 角色綁定、組織視圖、Appendix B＋history | primary actor/schema/authority/控制中心 |
| Harness | `BoundaryContract + Governance Gate + Deterministic Guard + AES verify-grant` | AES / MHC | Appendix B、legacy adapter、歷史證據 | Native Runtime 層名、schema primary、中央編排 authority |
| Loop | `Event→Scoped Projection→Relational Propensity→Joint Feasibility→Minimal Native Activation→Effect/Readback→Reconcile`；局部 `Local Bounded Recovery` | SUNF Gen2 / AES RoundGuard | Appendix B／legacy adapter／history | 中央控制循環、primary control authority |
| ONE ECP／Native PEP（legacy functional alias） | `AES Execution Admission（AES-EAG）`：AES orchestrator＋RoundGuard＋FDE/Native Host effect boundary | AES | 功能 alias、crosswalk、history | 第二 grant/lease/effect ledger、第二 issuer、second domain、gate id |
| ONE TQAEP（legacy functional alias） | `AES Independent Assurance（AES-IAG）`：RRR/ABAR/FSAR＋verify_accept(MISSION)＋final_gate＋PA exact-set | AES / PA-ASES / Owner | 功能 alias、crosswalk、history | 第二 signer／terminal writer／第二 qualification authority |
| 上德不德／無形 HARNESS／動力場／勢場 | `VNMCE value/invariant + RPDF×RPEP + VAGF/MGC + Semantic Topology JIT + MHC/Holon` | SUNF Gen2 / VNMCE | concept origin、lineage crosswalk、Appendix B | primary schema／實證物理／效能與歷史定理 |
| 舊 ECP/Native PEP/TQAEP code/API | v3 adapter 只可輸出 AES schema canonical IDs | AES | migration adapter、read-only projection | 直接作用、直接簽收據、擴權、繞過 AES verify-grant/verify_accept |

> 任何 primary heading、schema definition name、gate id、issuer authority、`from_domain`／`to_domain` 若使用 legacy 詞作 authority，均判 `LEGACY_PRIMARY_ONTOLOGY_REJECTED` + `DUPLICATE_AUTHORITY` / `FAIL_CLOSED`。

**最終誠實結論**：本 v3 藍圖完成的是「以 AES 1.0.0／AMBP r14 功能承接舊 ECP/TQAEP、以 V5.5→E10→E12→Global crosswalk 承接概念、以 clean-room GEN2 primary ontology 防止 legacy 錨定」的可重算候選工程方案。AES 控制／保證功能在本機有實作與收據，但 SUNF 產品 Runtime、`RUNTIME_EFFECT` domain adapter／provider readback、密碼學簽章／principal registry、SUNF RuntimeLKG restore drill、Owner ACK 與 A0–A4 效益 **仍未成立**；不得以 local unit/schema PASS 或 legacy 名稱數量冒充 release。


# GLOBAL AUDIT REMEDIATION ANNEX（NORMATIVE OVERLAY）

# SUNF v4 Global Audit Remediation Annex｜規範修補附錄

**法位**：本附錄是《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》v4.0-global-audit-remediated 的 normative overlay；與 v3 base 衝突處以本附錄為準；v3 原 bytes 保留唯讀。  
**Claim ceiling**：`TEST_ENV_ONLY / CANDIDATE / HOLD`；不宣稱 Owner ACK、formal qualification、J5、host attestation 或 production release。

## A0｜Authority Supersession & Legacy Alias Clause v1（CC-01、CC-02、SI-01）

`clause_id=ASC-SUNF-E12-001`；`status=CANDIDATE_OWNER_HOLD`；`declared_effect=CANDIDATE_PROJECTION_ONLY`；`parallel_authority_allowed=false`；`single_writer_required=true`；`fail_closed_code=AUTHORITY_UNRATIFIED_HOLD`。

- 上位依據：`source/SUNF-VNMCE V2.0-HMGF_討論.md:13515,13519,14669,15101`；CANONICAL PLAN `:22,234-235,252,315`；SUNF v3 §4.1/§4.5。
- 事實：上位討論把 L5/L6 的正式作用准入與獨立驗收列為 `ONE ECP／Native PEP／ONE TQAEP`，並明言 AES 與 SUNF 不應互相取代（`:14669`）。SUNF v3 以本地 AES 1.0.0 功能證據提出 AES-EAG/AES-IAG 承接；此為 **候選 override**，不是已由 Owner 核准的上位改版。
- 唯一 writer 候選：`scope_class=ENGINEERING_BUILD` 由 AES 1.0.0 orchestrator/PA-ASES/FDE 承接；`scope_class=RUNTIME_EFFECT` 若採 v3 承接，必須由 Owner ADR 明確批准並綁 `verify_accept`/PA exact-set/domain readback。未批准前：任何 RUNTIME_EFFECT 一律 `HOLD`；不得同時接受「SUNF admission」與「AES verify-grant」為同一 scope 的終審；不得新建第二 grant/lease/ledger/terminal/issuer。
- 功能拆帳：ECP/Native PEP 只作功能 alias→`AES-EAG`（orchestrator / verify-grant / RoundGuard / FDE-Native Host boundary）；TQAEP 只作功能 alias→`AES-IAG`（RRR/ABAR/FSAR / verify_accept / final_gate / PA assure）；不得以 legacy 名稱建立第二 authority。
- 本地實作邊界：v3 §4.1 的「完整功能原意」應降為 `LOCAL_PARTIAL`：`ENGINEERING_BUILD` 有 local code/receipts；`RUNTIME_EFFECT` 的 domain adapter、provider readback、readback-bound EffectReceipt、cryptographic principal/COI/trust anchor 尚未實作（CR-BP-03b/11/13 保持 OPEN）。
- 回滾：若 Owner 不批准，回退到上位討論之 L5/L6 原責任模型或維持全 HOLD；不得保留 v3 的雙重終審。

### A0.1 上位取代條款機器欄位

```json
{
  "clause_id": "ASC-SUNF-E12-001",
  "scope_class": "RUNTIME_EFFECT",
  "superseded_refs": ["CANONICAL:22", "CANONICAL:234-235", "CANONICAL:252", "CANONICAL:315", "SUNF_DISCUSSION:13515", "SUNF_DISCUSSION:13519", "SUNF_DISCUSSION:14669"],
  "superseding_authority": "AES",
  "legacy_aliases": ["ONE ECP", "Native PEP", "ONE TQAEP"],
  "allowed_locations": ["APPENDIX_B", "ADAPTER", "HISTORY_EVIDENCE_ONLY"],
  "ratifier": "OWNER_ADR",
  "effective_from": "HOLD",
  "status": "CANDIDATE_OWNER_HOLD",
  "declared_effect": "CANDIDATE_PROJECTION_ONLY",
  "parallel_authority_allowed": false,
  "single_writer_required": true,
  "fail_closed_code": "AUTHORITY_UNRATIFIED_HOLD"
}
```

## A1｜SUNDF 七類狀態與升級規則（SI-02）

| 類別 | 定義 | 允許 writer | 可作正式提交？ | 必要證據 |
|---|---|---|---|---|
| `Canonical` | 已通過原生 gate、獨立對帳的正式狀態 | SUNDF canonical writer | 是（僅此類） | exact subject/scope/oracle/receipt |
| `Local` | Cell 局部觀察／投影 | 局部 Cell | 否，經投影後才可申請 | local chart + scope + loss |
| `Candidate` | 候選語義／能力／模型 | 研究或 profile | 否 | source_refs + digest + CR |
| `Predicted` | 預測結果 | 規劃／推論 | 否 | model_revision + assumptions + expiry |
| `Observed` | Provider readback/實際觀測 | Native Host/Provider | 不得直接進 Canonical | readback_ref/digest/time |
| `Reconciled` | 已對帳結果 | AES RoundGuard/SUNDF reconcile | 可申請進 Canonical | reconcile evidence + outcome |
| `Historical` | 舊版／撤回／保留證據 | append-only ledger | 否 | version/parent digest + reason |

硬規則：`Candidate/Predicted/Local/Observed` 不得直接標 `Canonical`；`Observed→Canonical` 必須先有 `Reconcile` evidence；無 reconcile evidence 或 UNKNOWN 未結 → `CONTRACT_VIOLATION／SAFE_HOLD`。完整 transition matrix 待 Owner/獨立審查凍結（HOLD）。

## A2｜SUNMF 七認知路徑與模型重綁（SI-03）

七路徑：`LOCAL`（本 Cell 能力）、`EXTERNAL`（經授權外部服務）、`PEER`（同儕證據交換）、`COMPOSE`（多能力組合）、`INTERNALIZE`（經驗內化候選）、`DEFER`（保留缺口）、`REJECT`（非法／無權利）。每條路徑記 `cost/eligibility/scope/policy/expiry`；`INTERNALIZE` 只產生候選，不得直接 ACTIVE。

**Model rebinding**：`cell_id` 不變；模型／能力換新 revision；舊 grant、lease、qualification receipt 不得沿用；授權需重新判定；`peer` 訊息不得生成 grant；新模型未 qualification → `HOLD`。

## A3｜QRAE 六條件與三段分離（SI-04）

```
Eligible(c) = Need(c) ∧ Compatible(c) ∧ Qualified(c) ∧ Trusted(c) ∧ PolicyAllows(c) ∧ ResourceFeasible(c)
Eligible ⇏ Authorized ⇏ Accepted
```

資料來源：Capability/Need→12-EDD/KAF；Model Binding→SUNMF；Policy/Authorize→AES-EAG；Qualification→AES-IAG/Owner；ResourceFeasible→budget/resource ledger。QRAE 僅為 derived view，不得成為新 controller 或 new grant API；缺任一 false 不得 effect/qualification。

## A4｜HFP×TY-UFP 生成責任（SI-05）

- 候選選擇式：`c* = Select(Ω_t, T_t, X_t, Γ_t, B_t)`；`T/X/Γ/B` 任一缺 → 不得產生候選；`Ω_t` 為候選集合；`T_t` 目標、`X_t` 限制、`Γ_t` 治理／權利、`B_t` 預算。所有結果標 `CANDIDATE`。
- HFP 合格條件：bounded scope、清楚 owner、有效 capability/boundary、可觀測 effect/readback、可回退 history；未通過不得 `SPAWN/ACTIVE`。
- 太乙十四章／原典映射只作受權利約束的研究候選：元神/識神/守中/回光/火候/金華→候選欄位；版本／章序／rights HOLD；不新增 Agent OS、第 13 經或 Runtime。

## A5｜L2 數學織構責任分型（SI-06）

| 縮寫 | 責任 | 輸入→輸出 | 禁止越界 |
|---|---|---|---|
| `RPF` | typed relation/關係場候選 | cell states/edges→relation predicates | 不可取代 SUNDF；關係不是作用授權 |
| `RPS` | configuration propensity/value/risk | relation/config→propensity/risk vector | 不可成為 Truth/Authority |
| `RPD` | state transition/topology evolution | RPS/state→next topology | 不可成第二排程器 |
| `RPDF` | multi-scale joint feasibility/dynamic regulation | RPS/RPD/constraints→feasible config | 不可作中央 Harness/控制權威 |
| `QSRF` | 量子／關係場候選與逆向求解 | problem/constraints→candidate solutions | 不可量子化歷史／意識或新定理 |
| `VAGF` | value/權益可行域見證 | value constraints→feasible set | 不可平均抵銷硬約束 |
| `MGC` | 共同可行性／資源治理 gate | multi-Cell constraints→joint feasible/deny | 不可被其他收益補償 |

HMGF 是組合對象／邊界／局部狀態形式，不取代 RPDF；演算法與資料型別尚無實作收據，標 `CANDIDATE`。

## A6｜Dynamic Holarchy 型別關係與 DCL 九欄（SI-07）

八 typed relations：`contains / delegates / depends_on / cooperates_with / observes / grants / feeds_back / supersedes`。`contains/delegates/depends_on/feeds_back` 不得成環；`grants` 只經最終 AES 權威；`supersedes` 必須有 parent/version/history。

DCL strict fields：`scope_ref`、`coordinator_id`、`authority_ref`、`epoch`、`fencing_token`、`budget_ref`、`expires_at`、`revocation_ref`、`handover_ref`。effect receiver（非只有協調者）必須驗 `fencing_token/epoch/expiry`；舊 epoch/過期 → `FENCE_VIOLATION`；handover 必須對帳 effect ledger。

## A7｜混合數學剖面與 BoundaryMapSpec 七欄（SI-08）

五剖面：`Graph/Hypergraph`、`Cell Complex`、`Cellular Sheaf`、`Manifold/Atlas`、`Hybrid Dynamics`；不建五個 Runtime。
`BoundaryMapSpec` 七必要欄：`source_chart`、`target_chart`、`domain`、`codomain`、`invariants_preserved`、`information_loss`、`reversibility`。缺任一 → `REJECT`；不可逆投影標 `lossless` → `CONTRACT_VIOLATION`。
Atlas 與 Boundary Map 分離；拓撲維度／狀態維度／組合元數／Holarchy 尺度不得混算。

## A8｜Semantic Topology JIT 七集合硬交集（SI-09）

```
Feasible(c) = Spec(c) ∩ Capability(c) ∩ Boundary(c) ∩ Resource(c) ∩ Authority(c) ∩ Value(c) ∩ Risk(c)
```

先硬篩再在 feasible 集合上比較 `J(c)`；權限／權利／同意／硬資源／風險不得進普通可抵銷目標；缺任一前置集合不得進入 `J(c)`；無界／超時求解 → `SAFE_HOLD/BLOCKED`。七集合具體 predicate／solver 另案（HOLD）。

## A9｜最小充分技術棧十二領域與 167 項登錄（SI-10、TOOL-GAP）

來源 `SUNF...:14692-14703` 的十二領域已在 `tool-technology-coverage-matrix.json` 與 `TOOL_REGISTER.md` 全量登錄（167 列）：Pydantic/JSON Schema、NetworkX/圖庫、Z3/Solver、NumPy/SciPy、TopoNetX/GUDHI、Geomstats、Temporal Adapter、Native FSM/LangGraph Adapter、Native SDK/MCP Adapter、OpenTelemetry、Hypothesis、TLA+/TLC。全部為 `ADAPT_CANDIDATE`／`CONDITIONAL_CANDIDATE`／`HOLD`，不是已安裝或 qualified；不宣稱 Polars（來源未出現）或虛假最新版。每個工具需 TRC：version pin、license、CVE、相容性、退出/rollback，缺項 → `HOLD`。

## A10｜QF01–QF08 八功能族映射（SI-11）

| ID | 責任 | 候選實作職責 | 邊界 |
|---|---|---|---|
| QF01 | 分解 | decompose problem/constraints | 不建固定 agent |
| QF02 | 正向 | forward inference/simulation | 輸出僅候選 |
| QF03 | 耦合 | relation/coupling contract | 需共同可行見證 |
| QF04 | 資源／飛輪 | budget/resource/flywheel schedule | 需停止條件 |
| QF05 | 搜尋 | search/optimization | 受預算/權利限制 |
| QF06 | 控制／治理 | policy/guard/authority checks | 不簽 grant |
| QF07 | 觀測／重建 | readback/reconstruction | 不冒觀測為真相 |
| QF08 | 逆向 | inverse reasoning/counterexample | 不量子化或新定理 |

八者共用狀態、按需調用，不是八個永久 Agent／八套中央控制器；`QF09` 不存在；HQMCF 仍 FAIL-CLOSED（G0/G4/G10-G11 OPEN/MISSING/BLOCKED）。

## A11｜Cell Forge 三級演化與訓練資料隔離（SI-12）

三級：`L1 Task`（任務經驗）、`L2 Capability`（能力蒸餾/候選）、`L3 Architecture`（架構演化，Owner/ADR）。Pipeline：Accepted Execution Experience → Selector → Independent Qualification → Registry → NEXT/ACTIVE/LKG/REVOKE；不得直接寫 ACTIVE。
模型訓練另需 `DatasetManifest`（資料集、edition/rights、lineage、基線、超參數、checkpoint、評估集、停止條件、owner、consent）；train/dev/sealed holdout 依來源家族隔離，同家族 cross-split 泄漏 → `DENY`；訓練/權重/模型蒸餾不屬文件知識蒸餾，需獨立授權（HOLD，本輪不訓練）。

## A12｜Canonical ADR Reconciliation（SI-13）

原典 20 ADR Domains（`SUNF...:14824-14860`）完整列於 `deliverables/remediation/CANONICAL_ADR_RECONCILIATION.json`：AD01 HMGF 化、AD02 MHC、AD03 Holon 契約、AD04 角色／自治／組合正交、AD05 TY-UFP/HFP、AD06 HJ-CTEP、AD07 SUNDF、AD08 SUNMF、AD09 混合數學、AD10 Boundary/Sheaf、AD11 Holarchy/DCL、AD12 Semantic Topology JIT、AD13 QFC 八族、AD14 VNMCE 硬約束、AD15 ONE ECP/Native PEP、AD16 PER/Re-charting、AD17 Cell Forge/演化、AD18 CTFE D0-D7/11+1、AD19 AES/FDE、AD20 獨立驗收/遷移/LKG。每項均須有 `parent/derived_from/status`；AD15/AD19/AD20 之 authority 變更為 `OWNER_HOLD`；不得把不同 namespace 的 ADR 當獨立新決策。

## A13｜PCRO 四狀態（SI-14）

`PREDICTED → PREVENTED / OBSERVED / RCA_CONFIRMED`。`PREVENTED`（前置缺口消失）與 `OBSERVED`（相關性）不得單獨推導 `RCA_CONFIRMED`；必須有可區分實驗／證據。AFC-06/10 風險與 RCA 輸出必須帶四狀態之一；無證據卻升格 → `REJECT`；相關性當因果不得產生 qualification/auto-repair。

## A14｜HJ-CTEP 四尺度與六責任（SI-15）

四尺度：元／會／運／世（候選 temporal index）；六責任：Temporal Index、World State、Causal Graph、Model Binding、Scenario Forecast、Effect Reconciliation。與太乙分工：HJ-CTEP 管時序/因果/情境；太乙管生成/內化。與 SUNDF 共享唯一世界/effect 證據；時間索引/曆法常數不是物理定律或因果證明 → `MISLABELED_TIME_MODEL`。

## A15｜32 飛輪視角、8 責任域與停止條件（SI-16）

G1 研究、G2 工程、G3 Runtime、G4 治理、G5 安全、G6 資料/權利、G7 能力演化、G8 觀測/學習；14 既有飛輪×32 視角雙向 registry 只作候選映射（`deliverables/remediation/FLYWHEEL_REGISTRY.json`）。每個飛輪欄位：`trigger/input/output/resource_cap/stop/benefit/negative_feedback/qualification`；缺停止條件或資源上限 → `HOLD`；未實測不得填淨收益，A0–A4 全 `NOT_RUN`。

## A16｜Janus 三面權限語義（SI-17）

| Face | 可做 | 不可做 | Authority source |
|---|---|---|---|
| Whole | 協調內部、整合局部狀態、提案 | 繞過 effect ledger、代替 Owner | 母體 scope/contract |
| Part | 接受外部委派、回報局部 | 超出母體 scope、將委派當 grant | parent Authority/Grant |
| Peer | 交換 typed evidence/需求 | 以 peer 訊息生成 grant/資格 | 無隱含權限；需明確 contract |

三面皆需 `authority_ref/scope/fence`；缺 → `HOLD`；Local Bounded Recovery 的輸入/輸出/停止條件接回 Handoff/Effect；face 不是角色階級。

## A17｜B0–B4 評測臂完整化

| 臂 | 系統構成 | 目的 | 狀態 |
|---|---|---|---|
| B0 | SWOF／傳統 Agent OS 基線 | 傳統固定流程成本/失敗率 | NOT_RUN |
| B1 | SWNF 基線 | 語義網路/價值基線 | NOT_RUN |
| B2 | SUNF-VNMCE V1.3 | 舊 Runtime 可比基線 | NOT_RUN |
| B3 | SUNF×HMGF V1.1 | 中間版本 | NOT_RUN |
| B4 | SUNF×HMGF V2.0 | 目標候選 | NOT_RUN |

A0–A4 與 B0–B4 同任務集、同模型/工具/硬體/Oracle/版本 pin/holdout/盲評/等總預算；Owner 事前門檻未定前無任何改善百分比；全部 NOT_RUN。

## A18｜Release gate 6×6 crosswalk 與強化 evaluator（CC-05、G-RT-07）

| 原六 conjunct | 對應 gate / evaluator 條件 |
|---|---|
| BaselineVerified | AES-EXECUTION-GRANT + current PlanRevision/AES baseline |
| ContractConformant | PA-ASS-SURE-EXACT-SET + contract conformance conjunct |
| NativeEffectVerified | AES-EFFECT-RECONCILE + actual readback triple |
| IndependentAcceptance | AES-FSAR-INDEPENDENT + AES-VERIFY-ACCEPT-MISSION |
| RegressionPassed | regression conjunct / FSAR/PA exact-set 回歸結果 true |
| RollbackAvailable | AES-LKG-ROLLBACK + restore_test/readback |

`evaluate_release` 強制檢查六必要 gate、`owner_ack`（subject/scope 綁定）、`local_only_marker=false`、`release_scope`、`decided_at`、`no_blocking_cr=true`、`no_stale=true`、六 conjunct 全部精確布林 true，且 `receipt_ref` 可解析至有效 receipt；缺任一 → `FAIL_CLOSED`。gate/qualification 拒收 legacy issuer_authority（ECP/NATIVE_PEP/TQAEP）與 fake refs。

## A19｜LKG digest/reference 綁定與 revoke（G-RT-08）

LKG 必須：`manifest_digest == restore_readback_digest`（或明列 canonical transform，未列即拒）；所有 refs 非空可解析；`restore_tested=true`；`restore_observed_at` 有效；effect ledger 無未結 UNKNOWN；Owner ACK 與 blocking CR/stale 檢查通過。`revoke_lkg` 寫 `LKG_REVOKED`，沿 typed edges 回傳 downstream stale；SUNF production RuntimeLKG 尚未成立（CR-BP-04）。

## A20｜Anti-anchoring AAT 真跑邊界（G-RT-22）

- AAT-01/02/03/04/05/06/09/10 可由本輪 `global_audit_verify.py` 的 schema/heading/issuer/domain/alias/claim-ceiling 掃描與 gate 測試實跑，結果限 `TEST_ENV_ONLY`。
- AAT-07（fresh-AI clean-room 生成）與 AAT-08（legacy migration adapter）之正式行為驗收仍 `NOT_RUN`；不得稱 AAT-01..10 全部通過。
- Legacy term 在 primary schema/heading/gate/issuer_authority/domain/DAG id 出現 → `LEGACY_PRIMARY_ONTOLOGY_REJECTED`；Appendix B/adapter/history 白名單例外明示。

## A21｜Snapshot Validity、工具鏈 pin 與 external drift（LL-GAP-11、G-RT-10、G-RT-25）

所有可變 working-tree 來源需記 `snapshot_id/as_of/bytes/lines/SHA`；current receipt 只認本次新 RUN；本輪 official LF tree 完整值 `0b37a6eedb6fdf697f80bc5369d35e63719f40d1fb9f109c85b3e81466f32f7c`；歷史 `266f35a8…`、`25df2984…` 等 tree digest 必須附 variant（OFFICIAL_LF / SPLIT_WORKSPACE_CRLF）與 observation time，不互相比對為同一 variant；mutable source drift → `STALE_SOURCE`，不得沿用舊 PASS；工具鏈 live binding 需實跑 version/doctor/plugin tree 檢查或 fail-closed。

## A22｜來源反向與數字單一 ledger（G-RT-25、G-RT-26）

來源檔數以本次 workspace 重算：`source/` 65 檔、36,542,820 bytes、64 unique SHA；`global upgrade` 82 檔/723,040 bytes；E12 v1 原手稿 `83` 為 drift，這裡更正為 82；CANONICAL `64` 為歷史 baseline，本輪 65。所有引用需存在且在行號範圍；舊 `CLOSEOUT.md:1-12`（檔僅 11 行）更正為 `:1-5`；版本/未完成引用分開。完整 ledger 見 `research/numeric-ledger.json` 與 `deliverables/remediation/SOURCE_REVERSE_AUDIT.json`。


# TOOL / TECHNOLOGY / WORKFLOW / OPEN-SOURCE REGISTER（NORMATIVE APPENDIX）

# TOOL_REGISTER｜具名工具、技術、工作流與開源項目全量承接表

> 共 167 項；來源為 `research/lanes/toolchain/tool_selection_matrix.json`（E12 討論＋SUNF/canonical＋下位來源實際具名者，未添加 Polars）。
> 本表全部列入 SUNF v4 與 E12 v2 的 normative remediation annex；狀態只為治理處置，非已安裝／已 qualification。

| # | 名稱 | 類別 | 治理狀態 | 防降級判定 | 原 SUNF v3 具名 | 原 E12 v1 具名 | 來源定位 |
|---:|---|---|---|---|---|---|---|
| 1 | `AES 1.0.0 / AMBP 2026.12.23-r14` | control_plane | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:927,1041-1069,1088-1152 |
| 2 | `AES DOP（Purpose Governance）` | control_plane | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1125-1127,1590 |
| 3 | `AES RCC（Requirement Closure Contract）` | control_plane | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1128,1590,1610 |
| 4 | `AES TRC（Tool Realization Contract）` | control_plane | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1129,1591,1718-1724 |
| 5 | `AES JIT Capability Routing（14 能力路由）` | control_plane | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1130,1416-1439,1592 |
| 6 | `AES EDL（Evidence-driven Development Loop）` | control_plane | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1131,1336-1348,1593 |
| 7 | `AES Loop Audit（DOP/RCC/TRC/JIT/EDL 整合稽核）` | control_plane | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1597,1707 |
| 8 | `AES-CKRS research skill` | research_workflow | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1049-1053,1423 |
| 9 | `AES-CKRS knowledge-search skill` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1422,2364 |
| 10 | `AES-CKRS technical-investigation skill` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1425,1290 |
| 11 | `AES-CKRS evidence-verification skill` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1426,1317 |
| 12 | `AES-CKRS RCA research skill` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1427 |
| 13 | `AES-CKRS AIKD（含 aikd-preview/evaluate/replacement-check）` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2124-2189,2872 |
| 14 | `PA-ASES Blueprint Compiler / OIRP` | research_workflow | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1118,1249,1428 |
| 15 | `AMBP / four PACK` | research_workflow | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1128,1216-1243,1475,2657-2664 |
| 16 | `OpenSpec` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | True | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1510,1663,317; source/12-EDD_12經統一工程解碼字典_藍圖.md:311 |
| 17 | `PA-SBB（Solution/Blueprint selection）` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1429,1263,1270 |
| 18 | `PA CEE / aes_cee` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1435-1437,1827 |
| 19 | `FDE Execute` | research_workflow | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1119,1432 |
| 20 | `FDE Assure` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | True | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1433 |
| 21 | `FDE Deliver / LKG delivery` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | True | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1434 |
| 22 | `Codex Native Host` | host_runtime | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1943-1962,2050-2062 |
| 23 | `Codex Goals` | host_runtime | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2050-2062 |
| 24 | `Codex CLI / SDK / app-server` | host_runtime | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2054 |
| 25 | `MCP（Model Context Protocol）` | standard_protocol | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1949,3319,3348,3557 |
| 26 | `Agent Skills / Plugins / Stack / Profile` | workflow_standard | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3338-3353; source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:3490-3533 |
| 27 | `ARIS / ARIS selected methods` | research_method | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1979-2021,2140-2155 |
| 28 | `SuperARIS` | research_method | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2034-2048 |
| 29 | `ResearchClawBench` | evaluation_benchmark | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2312-2316 |
| 30 | `Scientific Agent Skills / claude-scientific-skills` | research_method | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2320-2326 |
| 31 | `Lab-Games（外部 benchmark 研究）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1990,2098-2110 |
| 32 | `PhysClosureBench（外部研究）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2112-2122 |
| 33 | `OpenAI human oversight of agent-mediated AI research（2026-12-18）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2068-2096 |
| 34 | `ReproBoundary（外部研究）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1671-1677 |
| 35 | `Coding Agents (Don't) Adhere to Process Requirements` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1665-1669 |
| 36 | `Specifications for Agentic Software Engineering（IEEE CS）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1657-1663 |
| 37 | `A0–A4 equal-budget evaluation arms` | evaluation_workflow | `NOT_RUN` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2726-2794; AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:356-368; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:619-641 |
| 38 | `Research Decision Ledger` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2092-2096 |
| 39 | `CKRS A/B 雙通道研究` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1301-1319; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:261-262 |
| 40 | `三種蒸餾：知識／工程／模型` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2191-2201 |
| 41 | `三向轉譯（典籍→科學假說→工程→研究回饋）` | research_workflow | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2487-2536 |
| 42 | `四種科研閉環` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2511-2515 |
| 43 | `T / R / QI / Q 四層科學法位` | standard_method | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2261-2276 |
| 44 | `Engineering Methods Collection（十卷教程方法蒸餾）` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3302-3365 |
| 45 | `LangChain` | tutorial_method | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3318,3322,3344 |
| 46 | `LangGraph` | tutorial_method | `REJECT_AS_CORE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3318,3338-3350 |
| 47 | `LangSmith` | tutorial_method | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3318 |
| 48 | `Langfuse` | tutorial_method | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3326,3330,3349 |
| 49 | `OpenClaw` | host_runtime | `REJECT_AS_CORE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3338,3351,3557 |
| 50 | `Jupyter` | experiment_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2377 |
| 51 | `Papermill` | experiment_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2378 |
| 52 | `Snakemake` | experiment_tool | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2381-2384 |
| 53 | `GitHub Actions` | ci_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2382,2603 |
| 54 | `DVC` | experiment_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2379,3292 |
| 55 | `MLflow` | experiment_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2380,3293 |
| 56 | `mise` | tool_runtime | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1718,2376 |
| 57 | `uv` | tool_runtime | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2376; source/HQMCF-QFC V7.0-MCF_藍圖.md:87-99 |
| 58 | `pytest` | test_tool | `CONDITIONAL_CANDIDATE` | `DOWNGRADED_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2375; source/HQMCF-QFC V7.0-MCF_藍圖.md:99 |
| 59 | `Python stdlib（含 unittest）` | runtime_language | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:384; HQMCF:99; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:133 |
| 60 | `SymPy` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2334,2437,2807 |
| 61 | `NumPy` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:127; source/HQMCF-QFC V7.0-MCF_藍圖.md:99; source/E12-CRE V2.0 x E12-KAF_討論.md:2335 |
| 62 | `SciPy` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2335,2438; source/HQMCF-QFC V7.0-MCF_藍圖.md:99 |
| 63 | `QuTiP` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2336,2438,3148; source/HQMCF-QFC V7.0-MCF_藍圖.md:99 |
| 64 | `Qiskit` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2337; source/HQMCF-QFC V7.0-MCF_藍圖.md:99 |
| 65 | `PennyLane` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2338 |
| 66 | `Lean 4` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2339,2345-2349,2437 |
| 67 | `mathlib4` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2339 |
| 68 | `Z3` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2340,2437 |
| 69 | `NetworkX` | math_formal | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2341,2450,2529; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:127 |
| 70 | `Hypothesis` | test_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2342; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:132 source/12-EDD_12經統一工程解碼字典_藍圖.md:103 |
| 71 | `JAX` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2343; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:127 |
| 72 | `Dafny` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:129 |
| 73 | `TLA+` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:129 |
| 74 | `Quimb` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:130 |
| 75 | `CVXPY` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:130; source/HQMCF-QFC V7.0-MCF_藍圖.md:92 |
| 76 | `SageMath` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:92 |
| 77 | `Python graphlib` | math_formal | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:98,2529; source/12-EDD_12經統一工程解碼字典_藍圖.md:98 |
| 78 | `Google OR-Tools CP-SAT` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:128; source/12-EDD_12經統一工程解碼字典_藍圖.md:100 |
| 79 | `SciPy MILP` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD_12經統一工程解碼字典_藍圖.md:100 |
| 80 | `CBETA` | corpus_source | `EXPERIMENTAL_HOLD` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2355,3057-3080; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:460 |
| 81 | `cbeta-org/xml-p5` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2356,3076 |
| 82 | `SuttaCentral` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2357,3077 |
| 83 | `ctext（中國哲學書電子化計劃）` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2358,3078,3071 |
| 84 | `Kanripo` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:181 |
| 85 | `DSBC` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:179 |
| 86 | `GRETIL` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:179 |
| 87 | `Dharmamitra` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:179,186 |
| 88 | `BDRC` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:180 |
| 89 | `84000` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:180 |
| 90 | `MITRA` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:180 |
| 91 | `arXiv` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2359,3103 |
| 92 | `OpenAlex` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2360,3103 |
| 93 | `Crossref` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2361,3103 |
| 94 | `Unpaywall` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3103 |
| 95 | `Zotero` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2362,3103 |
| 96 | `Docling` | document_tool | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2363,3244 |
| 97 | `GROBID` | document_tool | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3245 |
| 98 | `TEI P5 / Crit Apparatus` | standard_protocol | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2356; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:110; source/12-EDD_12經統一工程解碼字典_藍圖.md:96 |
| 99 | `JSON Schema 2020-12` | standard_protocol | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | False | True | source/12-EDD_12經統一工程解碼字典_藍圖.md:97-98; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:126 |
| 100 | `python-jsonschema` | library | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD_12經統一工程解碼字典_藍圖.md:97 |
| 101 | `Pydantic` | library | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:126 |
| 102 | `RDFLib` | graph_standard | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3258; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:126 |
| 103 | `SHACL` | graph_standard | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:126; source/HQMCF-QFC V7.0-MCF_藍圖.md:93 |
| 104 | `PROV-O` | standard_protocol | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:93 |
| 105 | `RFC 8785 JCS` | standard_protocol | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD_12經統一工程解碼字典_藍圖.md:106 |
| 106 | `W3C Trace Context` | standard_protocol | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:53 |
| 107 | `Obsidian` | knowledge_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3242,3248 |
| 108 | `MkDocs` | knowledge_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3243 |
| 109 | `QMD` | retrieval_tool | `CONDITIONAL_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2364,3241,3384,3549 |
| 110 | `GraphRAG` | retrieval_tool | `EXPERIMENTAL_HOLD` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3118,3254,3373-3388 |
| 111 | `LightRAG` | retrieval_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3255 |
| 112 | `Graphiti` | retrieval_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3256 |
| 113 | `Neo4j` | database_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3257 |
| 114 | `Tree-sitter` | code_index | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3269,3281 |
| 115 | `SCIP` | code_index | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3270 |
| 116 | `LSP` | code_standard | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3271 |
| 117 | `ctags` | code_index | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3272 |
| 118 | `Semgrep` | code_analysis | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3273 |
| 119 | `CodeQL` | code_analysis | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3274 |
| 120 | `ripgrep` | retrieval_tool | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3275; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:128 |
| 121 | `SQLite` | database_tool | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3287,3296 |
| 122 | `SQLite FTS5` | database_tool | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3288; source/12-EDD_12經統一工程解碼字典_藍圖.md:99 |
| 123 | `DuckDB` | database_tool | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3289 |
| 124 | `Parquet` | data_format | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3290 |
| 125 | `Git` | version_control | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3291; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:126 |
| 126 | `LanceDB` | vector_database | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3294 |
| 127 | `Qdrant` | vector_database | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3294 |
| 128 | `SLSA` | supply_chain_standard | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:115-116 |
| 129 | `GitHub artifact attestations` | supply_chain_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:116 |
| 130 | `OpenSSF Scorecard` | security_tool | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD_12經統一工程解碼字典_藍圖.md:104; source/HQMCF-QFC V7.0-MCF_藍圖.md:85 |
| 131 | `OWASP Actions Security / DevSecOps` | security_standard | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:51; source/HQMCF-QFC V7.0-MCF_藍圖.md:85 |
| 132 | `Hermes Agent` | host_runtime | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:3408,4755 |
| 133 | `DSH` | host_runtime | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:131; source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:3408 |
| 134 | `Claude Code` | host_runtime | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:131; source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:3408 |
| 135 | `Temporal` | infra_candidate | `REJECT_AS_CORE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 136 | `NATS` | infra_candidate | `REJECT_AS_CORE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 137 | `PostgreSQL` | infra_candidate | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 138 | `OPA` | infra_candidate | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 139 | `OpenTelemetry` | infra_candidate | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 140 | `E12-CRE 科研引擎` | system_role | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1913-1973,2412-2460 |
| 141 | `E12-KAF 單一 Registry` | system_role | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2977-2985,3030-3032,3180-3206 |
| 142 | `E12-CTFE D0–D7` | ir_workflow | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:372-418; source/12-EDD_12經統一工程解碼字典_藍圖.md:197-199 |
| 143 | `IR0–IR4 typed IR` | ir_workflow | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1288-1293; source/12-EDD_12經統一工程解碼字典_藍圖.md:172,198; source/HQMCF-QFC V7.0-MCF_藍圖.md:209 |
| 144 | `Engineering Navigator（六決策）` | decision_workflow | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:434-447; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:142,199 |
| 145 | `Per-span disposition（MAPPED/AMBIGUOUS/NOT_APPLICABLE/REJECTED/UNREVIEWED）` | decision_workflow | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:418; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:553; source/12-EDD_12經統一工程解碼字典_藍圖.md:198 |
| 146 | `AFC 三元組（Algorithm/Function/Code）` | asset_model | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:420-432,3180-3229 |
| 147 | `五類 logical facets（Knowledge/Algorithm/Function/Code/Data）` | asset_model | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2981-2997,3188-3206 |
| 148 | `Single append-only Registry × typed lineage × stale propagation` | asset_model | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3188-3206,3157-3176; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:357,389-393 |
| 149 | `KafRecordEnvelope` | asset_model | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | True | True | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:359-372; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:685-691 |
| 150 | `Living Wiki（知識持續編纂）` | knowledge_workflow | `CONDITIONAL_CANDIDATE` | `DOWNGRADED_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3109-3176 |
| 151 | `RAG（檢索增強生成）` | knowledge_workflow | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3113-3127 |
| 152 | `Code Graph / symbol-call-dependency index` | knowledge_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3123,3265-3281 |
| 153 | `HY-LTK（華嚴 Reference Profile）` | profile | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:214-242,314,131-145; source/HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md:136,24881-24992 |
| 154 | `HY-LTK L01–L08 八類資產` | asset_model | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md:24881-24992; AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:282 |
| 155 | `HQMCF-QFC（可選數理 Profile）` | profile | `EXPERIMENTAL_HOLD` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:6706-6751,1322-1336; source/HQMCF-QFC V7.0-MCF_藍圖.md:1-7,171 |
| 156 | `QF01–QF08 功能契約族` | math_contract | `EXPERIMENTAL_HOLD` | `NAME_ONLY_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:6706-6751,2233; source/HQMCF-QFC V7.0-MCF_藍圖.md:171,224 |
| 157 | `QFC / QRF` | math_contract | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | True | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:103-171,188-209 |
| 158 | `MCF-L0–L5（profile namespace）` | math_contract | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | True | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:122-131; AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:144-145 |
| 159 | `CT01–CT16（QFC→QRF adapter 管線）` | math_contract | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | True | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:188-207; AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:35,283 |
| 160 | `hqmcf-qfc-mcf（canonical Profile namespace）` | namespace | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | True | False | AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:36,271; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:43,118,271 |
| 161 | `MHC / Cell / Holon` | architecture_construct | `SUPPORT_ONLY` | `NAME_ONLY_REPAIRED` | True | True | source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md:44971-44993; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:206,749 |
| 162 | `RPDF×RPEP / RPS / RPD / RPF` | architecture_construct | `SUPPORT_ONLY` | `DOWNGRADED_REPAIRED` | True | True | source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:450-472,746-748; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:198,747-752 |
| 163 | `VAGF / MGC / QSRF（共同可行與價值治理）` | architecture_construct | `SUPPORT_ONLY` | `NAME_ONLY_REPAIRED` | True | True | source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md:41-42,77-92,44952-44993; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:198,748 |
| 164 | `FGCC / BGCC` | architecture_construct | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | True | False | source/E12-CRE V2.0 x E12-KAF_討論.md:507,554; source/12-EDD_12經統一工程解碼字典_藍圖.md:220; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:837 |
| 165 | `Semantic Topology JIT / Dynamic Holarchy` | architecture_construct | `SUPPORT_ONLY` | `NAME_ONLY_REPAIRED` | True | True | source/SUNF-VNMCE V2.0-HMGF_討論.md:13575-13590; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:748,839 |
| 166 | `ONE ECP / Native PEP / ONE TQAEP（legacy functional aliases）` | legacy_alias | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:555-559,1368-1374; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:1055-1058 |
| 167 | `IR4 guard：approved bridge + CP/TP/TNI + independent review` | math_contract | `EXPERIMENTAL_HOLD` | `DOWNGRADED_REPAIRED` | True | True | source/HQMCF-QFC V7.0-MCF_藍圖.md:77,209,235; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:45,285,724 |
