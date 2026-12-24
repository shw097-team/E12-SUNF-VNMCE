# 06｜施工路線、Gate 與評測規劃

> 本檔是研究建議與候選 DAG，不是正式施工授權、第二排程器或 Runtime 規格。正式施工仍應走 AES Goal/Plan/Grant/Lease，任何 Runtime 作用仍應走 SUNF/ONE ECP/Native PEP/TQAEP。

## 1. 最小充分 W0–W9 路線

| WP | 優先 | 目標 | 依賴 | 必須退出條件 | 回退 |
|---|---|---|---|---|---|
| W0 | NOW | Baseline 凍結 | — | Owner 凍結 65/64-unique source manifest、authority stack、E12-11+1 名冊、K0/Oracle、版本與權利 | 保留唯讀舊基線 |
| W1 | NOW | 來源、權利、重複、風險清冊 | W0 | 每檔 hash/version/rights/duplicate/executability；來源不變；CR 建帳 | 丟棄衍生索引，原件不动 |
| W2 | NOW | 最小 E12-KAF | W0、W1 | append-only envelope、5 類邏輯視圖、lineage/stale、same-ID-different-digest quarantine；schema＋negative tests | 回舊唯讀索引 |
| W3 | NOW | 第一垂直切片 | W1、W2 | 單一授權 span→claim→IR0–3 候選→AFC 候選→KAF 候選→本機 fixture/負例→fresh review→SUNF 唯讀 HandoffEnvelope；無 native effect | 移除切片，下游 STALE |
| W4 | NEXT | E12-CTFE＋Engineering Navigator | W2、W3 | D0–D7、IR0–4、六種 Navigator 決策、NOT_APPLICABLE/AMBIGUOUS/REJECT 案例 | 回候選規格 |
| W5 | NEXT | SUNF typed handoff/admission harness | W3 | 16 契約映射、24 不變量、effect/idempotency、UNKNOWN 對帳、TQAEP 分離、LKG rollback 演練 | 撤候選交接，保持 LKG |
| W6 | NEXT | HY-LTK read-only adapter | W1、W4 | rc2 §§1–8 hash/lineage、10 stale patterns 阻斷、read-only/typed refs；不派工/運行/訓練/授權/發布 | 關 adapter，文件唯讀 |
| W7 | NEXT | 可選 HQMCF math guard | W4 | QF01–08 mapping；IR4 必須 bridge/CP-TP-TNI/independent review；V7 gates 保持 | 回 classical-only |
| W8 | LATER | A0–A4 等預算實測 | W3–W7 | 預註冊任務、holdout、負例、同模型/工具/硬體、同預算、盲評、成本/品質/rollback；未達標即停 | 回 A0/A1 或 LKG |
| W9 | REJECT | 直接執行私有碼／自動升格 production | — | 除 Owner 新範圍、沙箱、權利、版本、獨立審查外永久拒絕 | 隔離、撤權、留 raw |

## 2. 關鍵 Gate（候選）

| Gate | 必須證明 | 主要反例 |
|---|---|---|
| G-SOURCE | 來源、版本、權利、定位、digest、duplicates 完整 | 缺來源／未授權／竄改 |
| G-SEMANTIC | 多義、競爭解釋、不適用、否定映射保留 | 同詞強制單義、把隱喻當事實 |
| G-FORMAL | IR 型別、前置後置、假設、域、exact/numeric 分型 | 無 bridge 的 IR4、bool 當整數 |
| G-EVIDENCE | provenance/independence/semantic_alignment/challenge 分軸 | 來源鏡像當雙獨立、覆蓋率當真值 |
| G-ENGINEERING | AES Goal/Plan/Grant/Receipt、scope、writer、rollback | 未授權施工、自簽、local 升 production |
| G-RUNTIME | SUNF 24 不變量、16 契約、效果讀回、TQAEP、LKG | 未對帳 UNKNOWN、能力當權限、無 readback |
| G-OWNER | Owner ACK、K0/Oracle、release | 未簽核准、越權升格 |

## 3. 工程負例（最低必要清單）

1. `SOURCE_SHA_MISMATCH`：來源即位元組不符 → 不進研究。
2. `NO_RIGHTS`：未授權／權利不明 → quarantine。
3. `DUPLICATE_OR_MIRROR_AS_TWO`：同源副本／鏡像假裝雙獨立 → 降為一來源。
4. `AMBIGUOUS_OR_NOT_APPLICABLE`：無充分證據映射 → 保留候選，不生函數。
5. `CROSS_NAMESPACE_MIX`：E10/E12/PRIOR 或 MCF/IR 層混用 → REJECT。
6. `SAME_ID_SAME_REV_DIFFERENT_DIGEST` → quarantine。
7. `REVOKED_DEPENDENCY_UNPROPAGATED` → STALE_VIOLATION。
8. `STALE_RECEIPT_REUSE` → reject。
9. `SELF_ISSUED_RECEIPT` / `SELF_APPROVAL` → reject。
10. `GRANT_AS_RUNTIME_LEASE` → deny。
11. `ADMISSION_BOOLEAN_OR` / `VALUE_OFFSETS_SAFETY` → deny。
12. `UNKNOWN_EFFECT_RETRY` / `APPLIED_WITHOUT_READBACK` → safe_hold。
13. `UNBOUNDED_RSI` / `ORACLE_MUTATION` / `KERNEL_UNAUTHORIZED_CHANGE` → terminate/block。
14. `PRIVATE_CODE_EXECUTION` / `PROMPT_INJECTION_FOLLOWED` → stop/quarantine。
15. `NO_BASELINE_EFFICIENCY_CLAIM` → NOT_RUN，拒收報告。

## 4. A0–A4 評測設計（全部 NOT_RUN）

| 臂 | 內容 | 目的 |
|---|---|---|
| A0 | 現行 CANON＋人工/既有工具 | 基線成本／品質／失敗率 |
| A1 | A0＋CKRS 證據迴圈 | 定位正確率、未證主張、反證數 |
| A2 | A1＋12-EDD/E12-CTFE 候選 IR/AFC | 可重用、缺口辨識、形式一致性 |
| A3 | A2＋E12-KAF＋AES/FDE＋SUNF 唯讀交接 | 端到端漂移、重建成本、回退 |
| A4 | A3 最小守門方案／消融 | 複雜度與 gate 是否真有邊際效益 |

共同控制：同任務集、模型、工具、硬體、Oracle、版本 pin、holdout 與盲評；成本含 token、金錢、時間、重試、人工；安全、權利、未知未對帳不可被平均分抵銷。所有 A0–A4 未跑即 `NOT_RUN`，不得填寫節省比例或成功率。

## 5. 第一張施工票的 Definition of Ready

- 有 W0 的 source manifest、K0/Oracle、Scope 與 Owner 決策。
- 選擇一個小而完整的 vertical slice，不得先吞整個資料庫。
- 寫明單一 writer、唯讀輸入、問題、接受 Oracle、負例、預算、停止條件、回退。
- 所有工具版本／license／新依賴經 TRC 檢查。
- KAF record envelope、SourceSpan、claim、IR/AFC 型別與 review 流程可重跑。
