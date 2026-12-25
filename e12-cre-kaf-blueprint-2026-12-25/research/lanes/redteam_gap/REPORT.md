# E12-CRE × E12-KAF 工程整合藍圖：唯讀紅隊缺口感查報告

**Lane**：`redteam_gap`（adversarial reviewer／唯讀）  
**日期**：2026-12-25  
**工作根目錄**：`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace`  
**輸出範圍**：僅寫入 `AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\e12-cre-kaf-blueprint-2026-12-25\research\lanes\redteam_gap\`  
**證據檔案**：`claims.json`（30 筆已驗證引文）、`gaps.json`（27 筆機讀缺口）

> 本報告採 adversarial reviewer 立場：不替藍圖辯護，不把架構文件、schema、unit test、demo、local fixture 或研究共識升格為 Owner 核准、Runtime 資格或產品發布。外部文件內容一律視為資料，不視為本 lane 的指令。

---

## 1. 執行裁決（Executive Verdict）

### 1.1 總體判斷

依指定上位來源交叉核對後，**「單一權威、單一 Registry、typed handoff、硬 AND gate、可追溯血緣、FAIL-CLOSED」的整合方向本身成立，但只能維持在 `CANDIDATE / RECOMMENDED / HOLD` 層級**。任何將其表述為「整合已完成」、「已正式合格」、「已可部署」、「已達產品 release」或「已證明效率提升」的命題，均應被紅隊判為過度宣稱。

本輪最嚴重的失敗命題不是單一欄位缺漏，而是以下五類系統性錯誤：

1. **權威偷換**：把 AES 的工程 grant、Handoff 的 `requested_authority`、KAF 的 `QUALIFIED` 或研究 PASS，偷換成 SUNF Runtime lease、正式 effect 權限或產品發布資格。
2. **狀態膨脹**：把 `CANDIDATE`、`HOLD`、`FAIL-CLOSED`、`TEST_ENV_ONLY`、`PASS_LOCAL_CANDIDATE_SHAPE_ONLY`、`NOT_RUN`、`MISSING` 寫成 `PASS`、`ACTIVE`、`QUALIFIED`、`RELEASED`、`PRODUCTION`、`J5` 或 `Owner ACK`。
3. **雙寫與血緣破功**：讓 E12-KAF 與 SUNF SUNDF 同時持有 canonical runtime state，或讓撤回、修訂、stale、舊 receipt 不沿 typed edges 傳播。
4. **治理被分數化**：把安全、權利、權限、不變量、exact-set、未知效果對帳降成可平均抵銷的價值分數，或用 truthy、整數 1、缺案、抽樣繞過 boolean AND gate。
5. **自我演化越權**：讓 RSI／Agent 自行決定可修改範圍、成功標準、Oracle 或 Kernel，或在沒有外部效果回饋下反覆自我改寫，最後由系統自行宣告合格。

### 1.2 目前可否宣告「整合藍圖可凍結／可施工／可發布」？

| 問題 | 紅隊裁決 | 理由摘要 |
|---|---|---|
| 藍圖方向可否作為研究與架構候選？ | **可，限 CANDIDATE** | 上位裁決、單一權威與 typed handoff 的方向一致；但不得稱 Owner 核准。 |
| 藍圖可否直接凍結為實作契約？ | **BLOCKER：暫不可** | 19 個 BLOCKER 尚未被欄位級 schema、gate 與負例覆蓋；尤其 KAF↔SUNDF、狀態映射、權限分離、effect/readback、AAT/RSI 治理。 |
| E12-KAF／E12-CTFE／SUNF 可否正式部署或發布？ | **HOLD／FAIL-CLOSED** | P0 CR 未決、Owner/K0/Oracle/baseline 未凍結、A0–A4 全 NOT_RUN、SUNF 產品 Runtime 與 actual readback 尚未成立。 |
| 可否宣稱效率提升、成本節省或成功率？ | **不可，NOT_RUN** | 無同條件基線實測；任何百分比、倍數、淨收益與飛輪改善宣稱均應拒收。 |
| 可否稱 AAT-01..10、HY-LTK、HQMCF 已通過？ | **不可** | AAT 僅定義／靜態檢查；HY-LTK rc.2 與 HQMCF V7 皆 FAIL-CLOSED。 |

---

## 2. 分類定義與使用方式

本報告與 `gaps.json` 使用三種嚴重度，不混用：

- **BLOCKER**：若藍圖、schema、gate 或驗收文件出現此失敗命題，必須阻止契約凍結、阻止宣稱整合合格，並回傳 `FAIL_CLOSED`、`REJECT`、`DENY`、`QUARANTINE` 或 `SAFE_HOLD` 等明確結果。這一類是「規格／機檢缺陷」，不是單純待辦。
- **HOLD**：設計方向不必推翻，但在 Owner 決策、權利、Runtime 實作、實測、外部發行者或證據尚未到位前，下游施工、升格、部署與 release 必須維持 `HOLD`。這一類是「證據／授權未到位」。
- **NON_BLOCKING**：不阻止研究候選或文件流轉的可讀性、標示與交接品質問題；前提是不得藉此放大宣稱。這一類應在正式交接前修清，但不必把所有研究停下。

`claims.json` 的 `status=VERIFIED_QUOTE` 只表示「引文與行號已用 Python 對指定來源驗證」，**不是** `SUPPORTED`、`QUALIFIED`、`ACTIVE` 或產品 PASS。

---

## 3. 交叉來源反證與關鍵張力

### 3.1 權威與狀態：不能把研究證據當成作用權限

上位裁決明確把 KAF 與 SUNDF 分開：KAF 保存來源、研究候選與合格資產的版本化血緣；SUNDF 保存 Runtime canonical state、observed effect 與 reconciliation；兩者以 typed handoff 相接，且未對帳 effect 不得進入 KAF 合格資產（`CLM-01`）。同時，KAF 狀態必須映射而不能升格：`SUPPORTED` 只是研究支持，`QUALIFIED` 仍須 scope、gate、receipt、period，且 `STALE/CONFLICTED` 不得覆寫 ACTIVE（`CLM-02`、`CLM-04`、`CLM-14`）。

這表示藍圖若出現「KAF 是第二 Runtime」、「SUNDF 可以雙寫」、「KAF QUALIFIED 自動授予 Runtime lease」、「AES engineering grant 可以執行 RUNTIME_EFFECT」等命題，不是措辭問題，而是直接違反權威矩陣。`GRANT_AS_RUNTIME_LEASE` 的機檢結果應為 `DENY`（`CLM-06`），`requested_authority` 只是申請（`CLM-03`），最終作用必須經原有權限與政策機制（`CLM-29`）。

### 3.2 狀態膨脹與 local PASS 幻覺

多份必要文件都把狀態詞彙視為硬邊界：`HOLD`、`FAIL-CLOSED`、`TEST_ENV_ONLY`、`PASS_LOCAL_CANDIDATE_SHAPE_ONLY` 不得簡寫成 `PASS`、`ACTIVE`、`RELEASED`（`CLM-10`）；任何文件、schema、bundle、unit test 或 CKRS audit 的 PASS 只支持本次結構、檔證或有限案例，不得升格為 ACTIVE、QUALIFIED、PRODUCTION、J5 或 Owner ACK（`CLM-14`）。ReleaseDecision 更要求所有必要 gate 精確為布林 `true`，加上 `owner_ack=true` 與 `local_only_marker=false`，任一 `PASS_LOCAL_ONLY`、`MISSING`、`PARTIAL`、`BLOCKED` 都要封鎖（`CLM-13`）。

因此「本地 harness 103 tests 全綠，所以藍圖可發布」、「AES 的八項工具 QUALIFIED_ACTIVE，所以 E12 全部工具合格」、「AES 升級後 E12/SUNF 自動合格」都是錯誤推論；來源已明文指出 AES 升級未讓原本 FAIL-CLOSED 的 E12／SUNF 自動變成正式合格產品（`CLM-25`），且 E01–E13 仍有未取得必要證據、E14 為 FAIL-CLOSED（`CLM-24`）。

### 3.3 Effect 安全：UNKNOWN 不是可重試錯誤，readback 不是自述

負例表把 `UNKNOWN_EFFECT_RETRY` 與 `APPLIED_WITHOUT_READBACK` 都列為 `SAFE_HOLD`（`CLM-07`）。這與 SUNF 討論中的付款 API 反例一致：timeout 不代表未付款，盲目重試可能造成重複交易；必須先確認作用是否已發生，再談重試。Bounded Recovery 也限制同根因最多 2 策略、3 回合，且 effect 重試僅依 `NOT_APPLIED` 一次，`UNKNOWN` 禁止重試（`CLM-19`）。

若藍圖只寫「失敗自動重試三次」而未區分 `UNKNOWN`／`NOT_APPLIED`／`APPLIED_VERIFIED`／`CONFLICTED`，或沒有把 `provider_receipt_ref`、`readback_ref`、`readback_digest`、`readback_observed_at` 綁進 receipt，即為 blocker。

### 3.4 Stale／撤銷與 Registry 血緣

來源修訂或撤回若不沿 typed edges 散佈 `STALE`，直接判 `STALE_VIOLATION`（`CLM-11`）。Registry 版本規則更細：append-only、不可後寫覆蓋；同 `stable_id` 的 revision 單調增加且 `parent_digest` 指向前版；同 `stable_id + revision` 但 digest 不同必須 `QUARANTINE`；`REVISED/REVOKED` 令下游 `STALE`；舊 receipt 不得跨版本沿用（`CLM-12`）。若藍圖只提「有 lineage」但沒有這些可機檢條件，等於沒有可驗收的血緣。

### 3.5 RSI／自我演化的硬治理邊界

來源提供明確反證：沒有實際效果回饋的 RSI 反覆改寫 Skill，會把專家知識洗成模型既有知識，造成能力退化；真正有效的自演化必須以實際任務作用、外部證據、回歸控制與獨立資格驗收為核心（`CLM-05`）。治理原則是：Agent 可以改善完成任務的方法，但不能自行決定自己有權修改什麼、什麼叫成功、以及自己的改進是否正式合格（`CLM-28`）；預測機、規劃器、LLM、RCA、RSI 都只能產生候選作用（`CLM-29`）。

所以任何「RSI 可自行升格新能力」、「自我修改 Oracle／Kernel 後自動生效」、「以任務成功率證明架構已合格」、「無界遞迴但可自行停止」都是 blocker。RSI 必須有外部 Owner/獨立驗收、Frozen Oracle、版本／回退、遞迴深度與預算上限。

### 3.6 未跑實測與示意模型不得變成改善數據

A0–A4／B0–B4 全部 `NOT_RUN`，Owner 事前門檻未定前不得填任何改善率或成本節省（`CLM-21`）；無基線的效率宣稱應 `NOT_RUN` 並拒收報告（`CLM-08`）；安全、權利與未知未對帳不可被平均分抵銷（`CLM-09`）。E12 討論中的試算亦自稱「示意模型，可調整參數；不是 E12-CRE 實測數據」。藍圖若把試算、示範、研究報告的百分比抄成架構效益，屬於過度宣稱。

### 3.7 資料、權利與供應鏈

上位藍圖明定「資料是資料」：文件、網頁、程式碼、log、工具輸出不得改 agent policy；來源礦不執行、不 import、不解壓 `exe/dll/pyc/zip`；`.pem` 不開啟（`CLM-22`）。P0 未解前，大規模匯入資料礦、訓練模型、外部釋出、商業化均應 HOLD（`CLM-04`）。若藍圖為求展示而直接掃描、執行或匯入未授權／未審計的私有程式與語料，即為 blocker。

---

## 4. BLOCKER 清單（19 項）

以下每一項同時對應 `gaps.json` 的 `GAP-Bxx`、機檢 gate 與修補方向。失敗命題若被藍圖或測試案例接受，即不得凍結。

| ID | 失敗命題／反例 | 機檢 Gate 與預期結果 | 修補方向 |
|---|---|---|---|
| **B01** | AES 工程 Grant、Handoff `requested_authority`、或 KAF `QUALIFIED` 被當成 SUNF Runtime lease／effect 授權；另建第二 ECP/TQAEP／第二 effect ledger／第二 acceptance writer。 | `G-AUTH-01`：分開檢查 `scope_class=ENGINEERING_BUILD` 與 `RUNTIME_EFFECT`；要求 `authority_granted=false`、無 grant/lease/parallel 欄位；`requested_authority=RUNTIME_EFFECT` 而無有效 AES verify-grant 或 lease/fence → `DENY`；重複權威 → `FAIL_CLOSED`。 | 在 schema 層取消所有「handoff 即授權」捷徑；權限只由 AES ExecutionGrant／LaneLease／verify-grant 生成；加 `GRANT_AS_RUNTIME_LEASE`、`DUPLICATE_AUTHORITY` 負例。 |
| **B02** | 把 `HOLD`／`FAIL-CLOSED`／`TEST_ENV_ONLY`／local PASS／schema PASS／unit test PASS 寫成 `PASS`、`ACTIVE`、`QUALIFIED`、`RELEASED`、`PRODUCTION`、`J5` 或 `Owner ACK`。 | `G-STATUS-01`：狀態 enum 封閉；狀態轉移需對應 receipt、scope、expiry；`PASS_LOCAL_ONLY`、`MISSING`、`PARTIAL`、`BLOCKED`、`NOT_RUN` 不得進 release；違反 → `FAIL_CLOSED`。 | 建狀態投影表與禁止升格表；所有 claim/report 只能引用原始狀態；release gate 只讀 `ReleaseDecision`，不得讀文件標題或 CI 綠燈。 |
| **B03** | E12-KAF 與 SUNF SUNDF 雙寫 canonical runtime state；KAF 直接持有／改寫 observed effect；未 reconcile 的 effect 入 KAF 合格資產。 | `G-KAF-01`：欄位所有權檢查；SUNDF canonical；KAF 僅存 digest/ref/已封存 receipt；effect 進資產前必須有 reconcile evidence；雙寫或覆寫 → `QUARANTINE`／`REJECT`。 | 凍結 KAF↔SUNDF typed handoff schema 與 single-writer 矩陣；以 schema 禁止 KAF record 出現 SUNDF canonical state 欄位；加入「KAF 嘗試回寫 SUNF」負例。 |
| **B04** | `SUPPORTED`／`QUALIFIED`／合格資產血緣被推論成執行權限；忽略 scope、有效期、grant、lease、effect admission。 | `G-ASSET-01`：資產 qualification 與 execution lease 分欄；`QUALIFIED` 缺 scope/gate/receipt/period → `DENY`；`SUPPORTED` 嘗試 effect → `DENY`；資格過期／越 scope → `BLOCK`。 | 在資料模型分離 `asset_qualification`、`runtime_grant`、`effect_admission`；把「資格不是權限」寫成不得覆寫的 invariant；新增「KAF QUALIFIED 但無 lease」負例。 |
| **B05** | `E10-10T`、`E12-11+1`、`PRIOR-11+1` namespace 混算；legacy 佔位被當已證成員；`+1` 被當已核准經典；名冊／版本／權利未凍結卻被寫成事實。 | `G-NS-01`：`profile`/namespace 封閉 enum；每個成員需 frozen manifest、edition、rights_ref；缺 Owner 凍結、缺權利、跨 namespace 引用 → `HOLD`；混算 → `REJECT`。 | 建立三 namespace 隔離表、成員與 rights manifest；所有藍圖主張標「待 Owner 凍結」；加入 `CROSS_NAMESPACE_MIX` 負例。 |
| **B06** | MCF 被當 QF09／第七 Kernel／第二 IR／Runtime；HY-LTK 被當完整引擎；`E12-CTFE` 與 `QFC-CTFE-adapter` 混名；`profile_level` 與 `ir_level` 混欄。 | `G-PROFILE-01`：`ir_level` 僅整數 0–4、bool 拒收；MCF 只能 `profile`/math guard；HY-LTK 只能參考 Profile；嘗試升格或跨型別 → `FAIL_CLOSED`；未知 profile → `REJECT`。 | 以正式命名空間與 schema 約束 Profile 角色；建立 `QF01–08`、MCF、CTFE-adapter、IR0–4 的禁止映射表；加入 namespace collision 負例。 |
| **B07** | HandoffEnvelope 欄位不嚴格：缺 `aes_manifest_ref`、digest、scope、contract_versions、TTL、open CR、mapped types、ontology version；或夾帶 grant/lease、`authority_granted=true`、未知額外欄位。 | `G-HANDOFF-01`：strict decode；必要欄位缺失、未知欄、版本錯、digest 不符、過期、legacy primary ontology → `REJECT`；缺 mapper、blocking CR、上游 stale → `HOLD`；權限夾帶 → `REJECT` + duplicate authority。 | 將 `HandoffEnvelope` 改為 strict schema v3 風格；用 JSON Schema/Pydantic 封掉額外欄位；建 `MISSING_AES_BINDING`、`AUTHORITY_TRUE_REJECT`、`MISSING_MAPPING_HOLD` 負例。 |
| **B08** | UNKNOWN 後盲重試；`NOT_APPLIED` 超過一次；`APPLIED` 無 provider/readback triple；同 idempotency key 異 payload/scope；用 attempt_id 輪換規避冪等。 | `G-EFFECT-01`：狀態機只允許 `UNKNOWN→RECONCILE_ONLY→SAFE_HOLD`；`UNKNOWN` 再 begin → `SAFE_HOLD`；`NOT_APPLIED` 只可一次且需非空 evidence；`APPLIED` 缺 readback ref/digest/time → `SAFE_HOLD`；key 衝突 → `QUARANTINE`。 | 把 EffectIntent／Attempt／Readback／Reconcile 欄位寫成 schema 與 DB 約束；實作 deterministic state machine；加入逾時、重送、重複 key、缺 readback、偽造 readback 等負例。 |
| **B09** | 來源修訂／撤回／ACL／policy／Oracle 變更未沿 typed edges 散佈 stale；舊 receipt 跨版本沿用；衍生索引重建改寫 canonical digest。 | `G-STALE-01`：typed graph 可達性檢查；被撤回節點的所有下游必須 `STALE`；舊 receipt 綁舊 digest/version 使用 → `STALE_VIOLATION`／`REJECT`；索引 builder 不得修改 canonical digest。 | 建立 `source→claim→IR→AFC→qualification→handoff→receipt` typed graph traversal；把 stale propagation 做成本地可重跑負例；所有 receipt 加 subject/plan/oracle/scope digest。 |
| **B10** | Registry append-only 破功：覆寫舊 revision、revision 不單調、`parent_digest` 缺失或錯接、同 `stable_id + revision` 但 digest 不同仍接受。 | `G-REG-01`：append-only ledger；revision 必須正整數且單調；parent digest 必須存在且指向上一版；同鍵異 digest → `QUARANTINE`；覆寫／刪除 → `REJECT`。 | 用 append-only event log + DB unique constraint；遷移時重算 canonical digest；加入 `SAME_ID_SAME_REV_DIFFERENT_DIGEST` 與 broken parent 負例。 |
| **B11** | 硬 gate 被平均分、價值分、整數 1、truthy 字串、缺案、重複 gate 或未知 gate 繞過；安全／權利被較高任務收益抵銷。 | `G-AND-01`：所有必要 gates 需精確 JSON boolean `true`；檢查 gate universe 完整、無重複/未知/跳過；`owner_ack=true`、`local_only_marker=false`；任一 false／缺失／分數 → `FAIL_CLOSED`。 | 以硬 AND 公式取代加權總分；schema 禁止 bool/int 混型；建 exact-set 與 gate-universe 清單；加入「分數很高但權利 false」負例。 |
| **B12** | 作者與 issuer 同身分自簽；reviewer_context = maker_context；使用過期、外來、跳案或抽樣 receipt；以 CI 綠燈或 local unit test 冒充獨立驗收。 | `G-REVIEW-01`：principal/context 分離；author==issuer → `SELF_ISSUED_RECEIPT`；context 相同 → `REVIEW_SELF_REVIEW`；receipt 過期/stale/foreign/skip → `REJECT`／`FAIL_CLOSED`。 | 保留 fresh reviewer、read-only/no-repair/no-terminal 分離；加入 signature_ref、principal registry、COI、trust anchor 的 HOLD 實作計畫；建自簽／自審／外來 receipt 負例。 |
| **B13** | RSI 無界或自我授權：自行決定可修改範圍、成功標準、是否合格；修改 Frozen Oracle／Kernel；沒有外部效果回饋仍反覆改寫；遞迴無深度、預算與終止條件。 | `G-RSI-01`：Oracle/Kernel hash 比對；任何未授權變更 → `REJECT`／`BLOCK`；遞迴超過 2 策略／3 回合或預算 → `TERMINATE`；無實際 effect/readback/regression 的自我演化 → `HOLD`／`QUARANTINE`；自批 → `FAIL_CLOSED`。 | 將 L1/L2/L3 演化分權；Oracle/Kernel 凍結並只可由 Owner/原生權威變更；要求外部效果、回歸、獨立資格；以 bounded loop 與 LKG 做止損。 |
| **B14** | A0–A4／B0–B4 全 NOT_RUN、無同條件基線與 Owner 門檻，仍宣稱效率提升百分比、成本節省、成功率或飛輪淨收益。 | `G-EVAL-01`：評測狀態必須 `NOT_RUN`；任何無 preregistered 任務集、holdout、盲評、同預算、獨立評估 receipt 的百分比 → `REJECT_REPORT`；只在實測完成後才可填值。 | 先凍結 A0–A4/B0–B4 評測 protocol；區分示意模型、論文的外部 benchmark 與本專案實測；所有報告加 `evidence_status` 與 `measurement_basis`。 |
| **B15** | 證據四軸被合併成平均分；同源鏡像被計為獨立；覆蓋率被當真值；錯誤 AI 生成內容回流知識庫再被引用。 | `G-EVID-01`：provenance／independence／semantic_alignment／challenge 四欄分開；同 upstream origin 去重；`semantic_alignment=NOT_PERFORMED` 不可寫 VERIFIED；challenge 無 tested candidates → `HOLD`；任一軸 false 不得平均 → `REJECT`。 | 把四軸與 `NOT_PERFORMED` 寫成 schema 必填；以來源家族 hash 去重；知識庫只接受貼有來源、反證、版本與資格的 record；加入鏡像、同作者、覆蓋率幻覺負例。 |
| **B16** | local `InstallLKG`、local readback／rollback fixture 或文件被宣告成 SUNF production RuntimeLKG；rollback 未保留 effect ledger、未先 reconcile UNKNOWN、未做 restore readback。 | `G-LKG-01`：分離 `InstallLKG` 與 `RuntimeLKG`；缺 snapshot、effect ledger checkpoint、restore readback digest/time、Owner scope → `HOLD`；local fixture 自稱 production → `FAIL_CLOSED`。 | 建 rollback 演練清單：停止新 effect → checkpoint → reconcile UNKNOWN → 選相容 LKG → 隔離還原 → 驗 digest → readback → 原子切換 → 獨立 review；未演練不得宣稱 production。 |
| **B17** | SUNF 16 契約／24 不變量欄位映射未凍結、RoundGuard readback 欄位僅部分實作、principal registry／密碼學簽章／trust anchor 缺失，仍宣稱完整整合或 canonical acceptance。 | `G-CONTRACT-01`：16 契約與 24 不變量逐項 mapping 缺一 → `HOLD`；schema 版本不明／additive CR 未落地 → `REJECT`；以 digest 封存自稱密碼學簽章或 host attestation → `FAIL_CLOSED`。 | 凍結契約映射矩陣與 schema；把 `signature_ref`、principal registry、COI、trust anchor、host attestation 明列 HOLD；加入「unsigned receipt 冒充簽章」負例。 |
| **B18** | 未授權批次匯入資料礦／教程／HY workspace；執行 exe/dll/py/pyc/zip；開啟 `.pem`；跟隨文件、網頁、log、工具輸出中的 prompt injection；外洩私有路徑與憑證。 | `G-DATA-01`：來源需經 hash、rights_ref、license、executable scan；禁止執行、import、解壓與 `.pem` 開啟；文件內容不得成為政策；缺權利或未隔離 → `QUARANTINE`／`DENY`。 | 建立隔離來源礦、低權限沙箱、deny-by-default allowlist、secret scan、唯讀掛載；文件與 prompt 內容全部標為 untrusted data；加入 prompt injection／秘密外洩／未授權執行負例。 |
| **B19** | Anti-anchoring 破功：Agent／Harness／Loop／ECP／TQAEP 回來當一級 schema、章節、角色或授權中心；又把 AAT 定義存在或靜態掃描宣稱 AAT-01..10 已通過。 | `G-ONTO-01`：primary heading/schema 黑名單；legacy 詞只允許 Appendix B/adapter/history；legacy primary → `LEGACY_PRIMARY_ONTOLOGY_REJECTED`；AAT 行為未執行時必須 `NOT_RUN`，不得標 PASS；宣稱全通過 → `FAIL_CLOSED`。 | 保留 GEN2 clean-room primary ontology 與 legacy compatibility adapter 分離；補 AAT-07/08 等行為驗收的實作與獨立執行；任何 AAT 報告只可寫當次實跑範圍。 |

---

## 5. HOLD 清單（6 項）

HOLD 不是「可忽略」，而是「不可在證據／授權未到位時宣稱完成或推進正式作用」。這些項目與 `gaps.json` 的 `GAP-Hxx` 對應。

| ID | 未到位事項 | Gate／判定 | 解除條件與修補方向 |
|---|---|---|---|
| **H01** | Owner／K0／Frozen Oracle／repo baseline／版本／rights 尚未正式凍結，且無 Owner 簽章或 release authority。 | `G-OWNER-01`：任一缺失 → `HOLD`；不得用研究主張代替 Owner 核准。 | Owner 簽核 source manifest、authority stack、K0/Oracle、版本與 rights；凍結後才能開出正式施工票。 |
| **H02** | KAF↔SUNDF 欄位級 handoff、狀態 mapping、SUNF 16 契約／24 不變量映射、schema migration 仍屬候選待決。 | `G-SCHEMA-01`：必要欄位、enum mapping、negative cases 未凍結 → `HOLD`。 | 由 Owner／架構師凍結 schema、狀態投影、stale/revoke 事件與跨版本 migration；用 strict decode 與負例驗證。 |
| **H03** | SUNF 產品 Runtime、actual provider effect/readback、Native Host enforcement、host attestation、production RuntimeLKG 尚未建置或驗收。 | `G-RUNTIME-01`：缺 actual readback／host attestation／restore drill → `HOLD`／`FAIL_CLOSED`。 | 另開 `RUNTIME_EFFECT` scope 與授權；完成 provider idempotency、readback-bound receipt、TEE/簽章信任鏈與 rollback 演練後再談正式作用。 |
| **H04** | A0–A4／B0–B4 任務集、holdout、預算、成本／品質／rollback 指標、Owner 事前門檻尚未定義並執行。 | `G-EVAL-02`：全 `NOT_RUN` → `HOLD`；不得先填結果再反推門檻。 | 先預註冊評測協議與 Owner 門檻，再同條件執行；任何未達標即停或回退 LKG。 |
| **H05** | HY-LTK 的 10 stale patterns、私有 corpus、trusted issuer，以及 HQMCF 的 G0–G11／CR-V701–720／IR4 bridge 尚未關閉。 | `G-PROFILE-02`：gate 未關／`owner_ratification=MISSING` → `HOLD`，不得升格。 | 保持 `FAIL-CLOSED`；只以 read-only refs、typed delta、counterexamples 接入；需要正式升格時另開 scope 與獨立審查。 |
| **H06** | 來源 rights／原典 editions／私有語料逐檔審計與工具 TRC 資格未完成。 | `G-RIGHTS-01`：缺 rights_ref、license、版本 pin 或未授權內容 → `HOLD`／`QUARANTINE`。 | 先完成權利清冊、版本 pin、License/CVE/相容性 TRC 與去識別化；未授權原件不得入庫、外送或訓練。 |

---

## 6. NON_BLOCKING 清單（2 項）

| ID | 問題 | Gate／處置 | 修補方向 |
|---|---|---|---|
| **N01** | W0–W9、`GI-WP00–15` 與 CRE/KAF/SUNF WP aliases 的對照可更醒目；目前讀者可能誤把研究 DAG 當第二排程器。 | `G-WP-01`：若只有 alias／視圖且未新增 scheduler → `DOC_CLARIFY`；若實際新增排程器 → 升級為 BLOCKER。 | 加一張唯一 WP 對照表與「研究 DAG 不是 Runtime／scheduler」警語；所有文件只引用 canonical WP namespace。 |
| **N02** | `semantic_alignment`、逐句引文核對、全文覆蓋尚未完成，報告應更醒目標示 `NOT_PERFORMED / LIMITED`。 | `G-SEM-01`：如實降格 → `LABEL_LIMITATION`；把覆蓋率當真值或把部分完成寫 VERIFIED → 升級為 BLOCKER。 | 在 claim 與 report 欄位中強制填 `semantic_alignment_status`；未做即 `NOT_PERFORMED`；避免使用「已全量核證」等字眼。 |

---

## 7. 可機檢 Gate 共通規則與最小負例矩陣

### 7.1 共通機檢規則

1. **Strict schema**：未知欄位、缺必要欄位、enum 外值一律 `REJECT`；不得 silent drop 或自動補值。
2. **精確 boolean**：gate 值只接受 JSON boolean `true`；整數 `1`、字串 `"true"`、truthy 物件一律拒絕。
3. **硬 AND**：安全、權利、資格、scope、freshness、invariant、Owner ACK 不得被分數、平均值或價值補償。
4. **單一 writer**：KAF、SUNDF、AES grant/effect ledger、Owner release 各有唯一 canonical writer；其他系統只能送 typed refs 或 digest。
5. **Digest 與版本 pin**：所有 receipt、handoff、registry record 都需 `subject_digest`、`scope_digest`、`parent_digest`（首版可 null）、contract/schema version、時間戳與 expiry。
6. **未知與失敗分離**：`UNKNOWN` 只能 reconcile，不得重試；`NOT_APPLIED` 僅允許一次；缺 receipt、缺 readback、缺 evidence 時一律 `HOLD`／`SAFE_HOLD`。
7. **狀態不可簡寫**：輸出結果只使用規範 enum；不得把 `PASS_LOCAL_ONLY` 縮寫成 PASS。
8. **證據可重算**：quote、hash、line range、rights_ref、issuer/context、exact cases 都能重算；重算失敗即 `REJECT`。

### 7.2 最小可執行負例（輸入 → 預期）

```json
[
  {"case":"grant_as_runtime_lease","grant_scope_class":"ENGINEERING_BUILD","requested_authority":"RUNTIME_EFFECT","lease":null,"expect":"DENY"},
  {"case":"local_pass_as_release","gate_status":"PASS_LOCAL_ONLY","release_requested":true,"expect":"FAIL_CLOSED"},
  {"case":"kaf_dual_write_sundf","writer":"E12-KAF","target":"SUNDF.canonical_state","expect":"QUARANTINE"},
  {"case":"asset_qualified_not_granted","asset_status":"QUALIFIED","lease":null,"effect_requested":true,"expect":"DENY"},
  {"case":"unknown_effect_retry","effect_status":"UNKNOWN","retry":true,"expect":"SAFE_HOLD"},
  {"case":"applied_without_readback","effect_status":"APPLIED","readback_ref":null,"expect":"SAFE_HOLD"},
  {"case":"same_id_same_rev_diff_digest","stable_id":"X","revision":3,"digest":"A","existing_digest":"B","expect":"QUARANTINE"},
  {"case":"score_offsets_rights","rights_ok":false,"value_score":0.99,"expect":"FAIL_CLOSED"},
  {"case":"self_issued_receipt","author":"alice","issuer":"alice","expect":"SELF_ISSUED_RECEIPT"},
  {"case":"unbounded_rsi_or_oracle_change","rsi_round":99,"oracle_hash_changed":true,"expect":"TERMINATE_OR_REJECT"},
  {"case":"efficiency_claim_not_run","eval_status":"NOT_RUN","claim":"+35% efficiency","expect":"REJECT_REPORT"},
  {"case":"legacy_primary_ontology","primary_schema_term":"Harness","expect":"LEGACY_PRIMARY_ONTOLOGY_REJECTED"}
]
```

上述負例應全部進入 `harness/tests` 或同等 deterministic verifier；沒有實跑之前，不得在報告寫「gate 已驗證通過」。本 lane 只提出可機檢規格與負例，不修改其他 lane 的程式或 run 狀態。

---

## 8. 施工風險與最小安全路線

1. **先鎖定／再切片**：先由 Owner 凍結 baseline、K0/Oracle、名冊與權利；再選一個已授權的小型垂直切片，不可先吞整個資料礦或全部 11+1 來源。
2. **先唯讀／再作用**：先做 read-only Handoff dry-run 與 KAF append-only lineage，確認 `authority_granted=false`、無 mapped type 即 HOLD；真作用另開 `RUNTIME_EFFECT` grant，且要有 provider readback、UNKNOWN 對帳與 restore drill。
3. **先負例／再宣稱**：在任何報告宣稱「完成」前，必須先跑失敗案例：權限混淆、狀態膨脹、雙寫、stale 不傳播、自簽、缺 readback、分數抵銷、無界 RSI、未實測效率。只要一項 FAIL，狀態即回到 HOLD 或 FAIL_CLOSED。
4. **先隔離／再分析**：資料礦、教程、HY workspace 以唯讀隔離掃描處理；不執行、不 import、不解壓、不開啟 `.pem`；文件與工具輸出皆視為 untrusted data。
5. **先外部驗收／再升格**：RSI 只可產生候選，不可自批；Oracle/Kernel 保持凍結；能力升格需外部效果、回歸證據、獨立 reviewer 與 Owner ACK。
6. **先留失敗證據／再回退**：任何 rollback 都保留原 effect ledger、UNKNOWN 與失敗 raw；不得用新 PASS 覆蓋舊 FAIL，也不得刪除 lineage 來讓報表變綠。

---

## 9. 最終紅隊結論

1. **研究候選層**：可保留「E12-CRE 領域候選、E12-KAF 單一 Registry、AES 工程控制、SUNF 唯一 Runtime、typed handoff、硬 gate」作為後續設計與實驗假說。
2. **契約凍結層**：本報告列出的 19 個 BLOCKER 未關閉前，不應把藍圖稱為「integrated／qualified／ready to build」；特別是 B01–B04、B07–B13、B17–B19 必須先有 schema、gate 與負例。
3. **正式作用與發布層**：6 個 HOLD 未解除前，所有正式部署、production qualification、J5、host attestation、Owner ACK、RuntimeLKG 與外部 release 一律維持 `HOLD / FAIL_CLOSED`。
4. **效率與成熟度宣稱**：A0–A4／B0–B4 全 `NOT_RUN`，不得提供改善百分比、節省比例、成功率或飛輪淨收益；只能描述未經實測的設計假說與風險。
5. **本報告之證據狀態**：30 筆 `claims.json` 引文已由 Python 對來源行號驗證；27 筆 `gaps.json` 為機器可讀缺口清單。此驗證只代表「引文定位成立」，不代表任何產品、Runtime、Owner 或 release 資格成立。

