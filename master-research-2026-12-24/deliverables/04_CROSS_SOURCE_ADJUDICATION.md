# 04｜跨來源交叉比對、衝突鑑定與裁決

## 1. 上位裁決方法

本報告先按委託指定順位排序，再獨立標示每條主張的證據資格。排序只解爭議時的文件法位；它不把匯出的討論、候選藍圖、AI 建議或歷史 closeout 升格為 Owner 簽核或正式產品驗收。CANONICAL PLAN 自己亦明言六層順序是任務裁決約束而不是 Owner 核章（CANON L13、L141）。因此全報告採兩軸：**法位（rank）**與**證據狀態（candidate / local / HOLD / UNVERIFIED）**。

## 2. 主裁決表

| ID | 衝突／張力 | 裁決 | 狀態 |
|---|---|---|---|
| A-01 | E10 十經＋道基 vs E12 十一經＋一研究域 | 現行研究域採 `E12-11+1`：B01–B08、D09–D11、S12；S12 不是經典；`E10-10T` 與 `PRIOR-11+1` 只作獨立歷史 namespace，不合算 | ADOPT_CANDIDATE / 名冊待 Owner |
| A-02 | QF01–08 是 SUNF 核心功能，還是 HQMCF 可選？ | **拆兩層**：QF01–08 可作 SUNF 與 E12 的共同功能分類；`hqmcf-qfc-mcf` 作為可選數理 Profile／domain guard 仍 `FAIL-CLOSED`，不升格為核心 Runtime 或 Qualification | RECOMMENDED_SPLIT |
| A-03 | E12-KAF 與 SUNF SUNDF 誰是事實權威？ | KAF 保存來源、研究候選與合格資產的版本化血緣；SUNDF 保存 Runtime canonical state、observed effect 與 reconciliation。兩者用 typed handoff，不雙寫同一事實；未對帳 effect 不入 KAF 合格資產 | CONTRACT_TO_FREEZE |
| A-04 | KAF 狀態與系統狀態詞彙不同 | 建 mapping；`RAW/CANDIDATE` 非 release；`SUPPORTED` 僅研究支持，不宣告系統 PASS；`QUALIFIED` 需 scope、gate、receipt、period；`STALE/CONFLICTED` 隔離或降級，禁止覆寫 ACTIVE | CONTRACT_TO_FREEZE |
| A-05 | HQMCF V7 是否新 QF／Kernel/Runtime？ | 否；MCF 是 profile namespace；QF 八族固定；不建第九 QF、第七 Kernel；V7 `FAIL-CLOSED` | REJECT_AS_PRODUCT_CLAIM |
| A-06 | E12-CTFE 與 QFC-CTFE 同名 | 全稱分寫：`E12-CTFE` 是領域雙階段編譯候選；`QFC-CTFE-adapter` 只是 QFC→QRF 薄 adapter | NAMESPACE_SPLIT |
| A-07 | HY-LTK 是第二 Runtime/完整引擎？ | 否；華嚴候選 Reference Profile，read-only import、typed refs、delta、counterexamples；不派工/運行/訓練/授權/發布 | SCOPE_LOCK |
| A-08 | AES 是否接管 E12 語義或 SUNF Runtime？ | 否；AES 是工程控制；CKRS 研究證據；E12-CTFE 領域候選；SUNF Runtime。AES grant 不外溢為 runtime lease | BOUNDARY_LOCK |
| A-09 | 是否五套獨立資料庫？ | 否；單一 Registry、五類邏輯視圖，Wiki/FTS/Graph/DuckDB 可重建 | ADOPT_CANDIDATE |
| A-10 | 教程是否直接引入框架？ | 只作 Support/Method Donor；RAG、Agentic RAG、SQLite、Skills、MCP、可觀測性可蒸餾；LangGraph/OpenClaw/Supervisor 不當核心 | SUPPORT_ONLY |
| A-11 | Physical 65 vs v2 plan 64；bytes 不同 | 本輪現盤點 65 實體、36,542,820 bytes，唯一 SHA 64；全域藍圖頂層與子目錄同 SHA 為重複。保留 v2 舊值為歷史，不改舊檔 | RECONCILED |
| A-12 | E12 討論用 AES 0.9/CKRS 0.6；本輪實際 AES 1.0/CKRS 0.7 | 版本按時間分開；本輪另行執行並留證，不回填歷史，也不把歷史 own receipt 當本輪結果 | EXECUTION_RECONCILED |
| A-13 | HQMCF 101 tests/HY 44 tests 是否當前驗收？ | 皆為該版本有限本地觀測；兩者正式 release 仍 `FAIL-CLOSED`；本輪未重跑、不升格 | HISTORICAL_LOCAL_ONLY |
| A-14 | 歷史／物理／意識主張有多少證據？ | 保留為研究假說/功能類比；不作歷史事實、自然律、意識已轉移或量子優勢；量子運算依 Q-domain gate | HYPOTHESIS_ONLY |
| A-15 | 多份 WP/ADR 命名並存 | 保留 `GI-WP00–15` 為 canonical 工作包命名空間（CANON L343–347）；KR-E/CRE/KAF/SUNF WP 只作視圖/別名，對照如下 | ALIAS_ONLY |

## 3. KAF ↔ SUNDF 建議 typed handoff（研究候選，非新規範）

| 資料 | KAF 持有 | SUNF/SUNDF 持有 | 規則 |
|---|---|---|---|
| 來源與研究主張 | source span、sense、IR/AFC 候選、evidence refs | 只讀 ref | 不可反向改寫原件 |
| Runtime 狀態／效果 | 只存對外 digest/ref 與已封存 receipt 副本 | canonical state、EffectIntent、EffectReceipt、reconciliation | 單寫在 SUNF；KAF 不雙寫 |
| 合格資產 | asset id/revision/qualification scope/expiry/rights | admission decision、usage evidence | KAF `QUALIFIED` 不推出 runtime lease |
| 失效與撤銷 | 依 typed dependencies 標 STALE | 依原生 lease/effect ledger 撤權或降級 | 任何一端變更形成事件並可對帳 |

JSON 最小欄位建議：`handoff_id, from_domain, to_domain, subject_digest, asset_refs[], contract_versions, requested_authority, evidence_refs[], open_crs[], expires_at`。其中 `requested_authority` 只是申請，不是授權（CANON L295–315）。

## 4. 狀態詞彙對照建議

| E12-KAF 域狀態 | 可投影到研究／工程視圖 | 不可誤讀 |
|---|---|---|
| RAW | 來源原文已固定、可追溯 | 不是通過 |
| CANDIDATE | 待驗證研究／工程候選 | 不是 ACTIVE |
| SUPPORTED | 有證據支持、待獨立 gate | 不是正式 PASS |
| QUALIFIED | scope 內合格，附 independent receipt、期限 | 不是 production release |
| CONFLICTED | 存在未解反證／爭議 | 必須隔離、不得用平均分覆蓋 |
| STALE | 上游來源/依賴變更 | 下游自動降級重審 |
| REJECTED | 違反契約／被反證 | 保留歷史，不刪證據 |
| SUPERSEDED | 有合格後繼版本 | 舊引用不可跨版沿用 |

## 5. 上位 14 個研究模型的 lineage

SUNF 最終把前 11 輪模型收斂為同一架構的不同視圖，不建立 14 套服務（SUNF L13394–13417）。在整合中應保留其責任而不重造系統：

| 上位模型 | 在本架構的從屬視圖 | 注意 |
|---|---|---|
| MCRM（V4.0） | RCA／風險／受治理 RSI 的約束視圖 | 不是獨立 Runtime 或外部相容性魔障 solver |
| CEL | 演化與能力分期視圖 | 不替代 canonical version/lineage |
| ECA / BMAE-ADR / HSTR | 架構世代／語境／歷史研究視圖 | 歷史與二分心智假說只能 UNVERIFIED |
| QRAE / HECM | 能力探索與資格候選視圖 | 發現不授予權限 |
| HMGF V1.0–V2.0 | MHC/Holarchy/共同可行性核心組合契約 | 不把每個實體強制成完整 Holon |
| PER | 預測—效果—對帳視圖 | UNKNOWN 先對帳 |
| DCL | 動態協調租約視圖 | 需原生 authority 與 fencing token |
| HRA / PCRO / RCI 等 | 風險編排、修復、遞迴協調候選 | 尚未成為正式 Gate 或 product claim |

## 6. WP 命名對照

| 來源 | 命名 | 處置 |
|---|---|---|
| CANONICAL PLAN | `GI-WP00–15` | 保留為 canonical 工作包命名空間 |
| SUNF V2.0-HMGF | WP00–WP15（Baseline、MHC、SUNDF、QFC、Native Habitat、Integration...） | 映射到 W0–W9 DAG 的視圖；不另開排程器 |
| E12-CRE | CRE-W00–11（科研生命週期） | 映射到 W3–W8 |
| E12-KAF | KAF-W00–11（來源、Registry、Wiki、Graph、AFC、stale、SUNF） | 映射 W1–W8 |

本報告的 W0–W9 是研究建議 DAG，不是新的 Runtime 或 scheduler；正式施工仍經 AES 的 Goal/Plan/Grant，正式作用仍經 SUNF。

## 7. 仍未解決的 P0 衝突（HOLD）

1. **Owner/K0/Oracle 正式凍結**：目前沒有 Owner 簽章或 release authority。
2. **11+1／PRIOR 名冊與權利**：名單與原典 edition/rights 尚未全數核定。
3. **KAF ↔ SUNDF 欄位級契約與狀態 mapping**：本報告只提研究候選，需 Owner/架構師以 schema 與負向測試凍結。
4. **QF 功能分類 vs HQMCF Profile qualification 的 schema 邊界**：雖已建議拆層，仍需欄位級設計。
5. **HY-LTK 10 stale patterns、私有 corpus、獨立發行者**仍缺；HQMCF G0–G11/CR-V701–720 仍未關。
6. **工具資格（TRC）**：QMD、Docling、Tree-sitter、SQLite、GraphRAG 等尚未建立本專案專用資格收據；只有候選比較。
