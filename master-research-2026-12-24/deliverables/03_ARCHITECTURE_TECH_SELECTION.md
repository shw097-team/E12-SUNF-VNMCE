# 03｜架構責任邊界與技術選型

## 1. 目標架構

```text
Owner / GENIE（意圖、範圍、預算、權利、K0/Oracle、最終升格）
        │
        ▼
AES 工程控制面（Goal / PlanRevision / LaneMatrix / ExecutionGrant / EDL / Receipt）
   └─ AES-CKRS 研究證據面（Brief / OutcomeJIT / claims / counterevidence / audit / manifest）
        │                                   │
        │ 候選規格與證據                     │ 授權施工 + 單一 canonical writer
        ▼                                   ▼
E12-EDD / E12-CTFE（11+1 Profile）       Codex Native / PA-ASES / FDE
  SOURCE→LEX→REL→PAT→ARC→FORM→SPEC       diff / tests / raw receipts / rollback
  D0–D7 雙階段；IR0–IR4；AFC 候選
        │
        ▼
E12-KAF（單一 append-only Registry）
  Knowledge / Algorithm / Function / Code / Data 五類邏輯視圖
  derived: Wiki / FTS / Graph / DuckDB 可按需要重建
        │ typed handoff（不是 Runtime 授權）
        ▼
SUNF-VNMCE V2.0-HMGF（唯一 Runtime）
  MHC / HMAS-Holarchy / HRGF-HMGF / SUNDF / SUNMF / RPDF / QSRF / VNMCE
  ONE ECP + Native PEP → EffectReceipt → readback → TQAEP → LKG / Owner release
```

此圖是責任與資料流，不表示箭頭自動授予權限。AES grant、KAF qualified 狀態與 Sunny runtime lease 彼此分離。

## 2. 責任／權威矩陣

| 工作 | 唯一權威／產物 | 不可越界 |
|---|---|---|
| 意圖與升格 | Owner／GENIE：Scope、K0、Oracle、release | 不用偏好取代獨立檢查 |
| 工程 Plan/Grant | AES：GoalCard、PlanRevision、Lane、Grant、Receipt | 不簽 Runtime 租約、不宣稱 product qualification |
| 研究證據 | AES-CKRS：Brief、JIT、claim、反證、audit、manifest | 不授予作用權限 |
| 領域映射與編譯 | E12-EDD／E12-CTFE：LEX/REL/PAT/ARC/IR/AFC 候選 | 不直接作用、不造第二 IR |
| 資產 Registry | E12-KAF：身份、revision、lineage、stale、views | 不雙寫 Runtime 事實、不成為第二權威 |
| 施工 | Codex Native／PA-ASES／FDE：在合法 grant 下 diff/test/readback | 不自簽驗收、不超 scope |
| Runtime 作用 | SUNF／ONE ECP／Native PEP：准入、效果、對帳、TQAEP、LKG | 不被研究 PASS 或工程 grant 取代 |
| 原典權利 | 原版權威／Owner rights registry | AI 不生成原文、未授權不入庫 |

## 3. 核心契約與 schema 原則

1. **單一 append-only envelope**：`id / profile / revision / parent_digest / kind / claim_scope / sources[] / typed_dependencies[] / status / access_scope / rights_ref / valid_from / invalid_to / observation_time / reviewer_receipt_refs / revoke_ref`（CANON L272–274）。
2. **型別分離**：Knowledge、Algorithm、Function、Code、Data 各自保存語義與契約；Algorithm 保存終止/資源/正確性條件；Function 保存 input/output/pre/post/invariant/effects；Code 保存 commit/license/tests（E12 L420–432、L3216–3229）。
3. **不可變來源與投影分離**：原件 bytes/hash 不變；normalize 為可逆對照；Wiki/FTS/Graph/vector 索引是可刪除重建的衍生物（全域藍圖 L182–199；E12 L3180–3229）。
4. **狀態機**：KAF 域用 `RAW / CANDIDATE / SUPPORTED / QUALIFIED / CONFLICTED / STALE / REJECTED / SUPERSEDED`；系統級用 `TEST_ENV_ONLY / HOLD / FAIL_CLOSED / NOT_RUN`。兩者不得簡寫互換；`QUALIFIED` 需要 scope＋independent gate＋receipt＋有效期。
5. **交接非授權**：`HandoffEnvelope` 只可申請 `NONE / READ_ONLY / ENGINEERING_BUILD / RUNTIME_EFFECT`，SUNF 准入仍由 ONE ECP/Native PEP 重新驗證；交接至少要含 subject_digest、contract versions、evidence refs、open CRs（CANON L286–315）。
6. **Effect 規則**：`UNKNOWN` → SAFE_HOLD 並查詢 Provider；同 idempotency key 異 payload → QUARANTINE；`NOT_APPLIED` 最多一次可控 retry；`APPLIED` 必須有 readback（SUNF L14196–14219、L14515–14517）。

## 4. 技術選型

| 類別 | 先採用／候選 | 為何 | 何時不用 |
|---|---|---|---|
| 工程／研究控制 | AES 1.0.0 r14、AES-CKRS 0.7.0 | 本次已驗證版本綁定與可重跑證據 | 不當 product release 證據 |
| 領域編譯 | E12-CTFE；Python/JSON Schema/Pydantic | 嚴格型別與可測 spec | 不建立第二 compiler/IR |
| 研究 Registry | Git＋Markdown/JSON/TEI＋SQLite/FTS5 | 單 Owner、可攜、索引可重建 | 大規模查詢需求前不先 Neo4j |
| 數據分析 | DuckDB＋Parquet | 科研資料分析與可攜列式 | 不是 authority store |
| 文件解析 | 原生 XML/TEI；Docling、GROBID 候選 | 保留版次、頁、span 定位 | 無法保定位時只降級並標限制 |
| 程式理解 | Tree-sitter、LSP/ctags、SCIP/Semgrep/CodeQL 候選 | 符號/呼叫圖由編譯器/靜態分析產生 | 不靠 LLM 猜呼叫關係 |
| 圖/約束/數學 | stdlib graphlib、NetworkX、Z3、SciPy/NumPy、Hypothesis | 小圖先簡單，按需增長 | 非必要不部署 GraphRAG、量子後端 |
| 高階數學 | Lean、TopoNetX/GUDHI、Geomstats、Qiskit/QuTiP | 只在 Q/數理 Profile 且有 domain gate | IR4 缺 bridge 即 INSUFFICIENT_BRIDGE |
| 持久執行／觀測 | Native adapters、OpenTelemetry；Temporal 候選 | 可觀測、不建第二排程 | 無規模證據前不新增服務 |
| 文件知識 | QMD 混合檢索候選；GraphRAG/LightRAG/Graphiti 候選 | 由召回/成本實測決定 | 不得因熱門而全量部署 |

（來源：SUNF L13688–13799、L14688–14713；E12 L3180–3298；12-EDD 字典 L97–109；HQMCF V7 L77、L99。）

## 5. 不選／拒絕

- **五年獨立資料庫**：違反單一身份、血緣與低維護要求。
- **第二 Agent OS / 調度器 / 第二 Runtime**：造成權威競合，已被上位文件拒絕。
- **HQMCF 或 HY-LTK 升格核心**：兩者明文 FAIL-CLOSED/從屬。
- **把教程框架直接當架構**：LangGraph/OpenClaw/Supervisor 只作 adapter/方法參考。
- **直接執行未清理程式**：任何 `.py/.pyc/.exe/.dll/.zip/.ps1/.pem` 或來源內嵌指令均隔離。
- **自動微服務/GraphRAG/K8s/GPU 化**：沒有規模與成本證據就不引入。
