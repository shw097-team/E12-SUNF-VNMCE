# PACK03 · 架構、契約與宿主（e12-cre-kaf-ambp-20261226）

## 組件

- **Owner**：scope/K0/Oracle/rights/版本/預算與最終升格權威
- **AES 1.1.0 / AMBP r18**：唯一工程控制與保證核心；提供 Goal/Plan/Grant/Ledger/Review 收據
- **AES-CKRS 0.8.0**：研究、來源定位與四軸證據服務；JIT 動態 DAG
- **PA-ASES Blueprint Compiler 0.6.0**：AMBP 六成員 bundle 編譯與 strict validation
- **PA-ASES FDE Stack 0.5.0**：Builder、RCA、SBB 與 exact-set assurance
- **E12-CRE**：科研引擎：發現、反證、形式化、實驗、蒸餾、工程化與知識更新
- **E12-KAF**：唯一 append-only Registry，五類邏輯資產視圖與 typed lineage
- **E12-CTFE / IR0–IR4**：D0–D7 候選編譯層；IR4 受 bridge/math guard/independent review 約束
- **Engineering Navigator**：REUSE/ADAPT/COMPOSE/EXTEND/RESEARCH/REJECT 六決策，不產生執行權
- **AFC 三元組**：Algorithm／Function／Code 三族侯選資產與多對多 typed edges
- **HY-LTK Workspace**：唯讀候選 Reference Profile 與隔離研究礦，不派工、不訓練、不授權
- **HQMCF V7**：可選數理 Profile/domain guard，FAIL-CLOSED，不建第九 QF 或第二 Kernel

## 契約

- `SingleRegistry`：E12-KAF only; five logical asset views; no five isolated DBs
- `AppendOnlyRevision`：monotonic revision; parent_digest; same id+revision diff digest => QUARANTINE
- `TypedLineageStale`：typed edges with endpoint/revision/digest/type/scope; reverse stale propagation
- `EvidenceAxes`：provenance/independence/semantic_alignment/challenge separated
- `CTFEIR`：D0-D7 candidate compile; IR0-IR4 only; IR4 requires bridge+guard+review
- `NavigatorAFC`：six decisions, no automatic grant; AFC triplet not flattened
- `HYHQMCFBoundary`：HY read-only candidate; HQMCF optional profile, FAIL-CLOSED
- `FullScopePhasedLoop`：P0-P7 phases within one loop; no scope reduction
- `OpenHoldPreservation`：all 12 OPEN_HOLD and 12 CRs preserved

## 宿主角色

- Owner：最終治理與 release 權威（ACTIVE_AUTHORITY）
- AES 1.1.0：工程控制/保證（LOCALLY_VERIFIED_TEST_ENV_ONLY）
- AES-CKRS 0.8.0：研究與證據（LOCALLY_VERIFIED_TEST_ENV_ONLY）
- Blueprint Compiler 0.6.0：AMBP 六成員 bundle 編譯（LOCALLY_VERIFIED_TEST_ENV_ONLY）
- FDE Stack 0.5.0：施工/保證/InstallLKG 接縫（LOCALLY_VERIFIED_TEST_ENV_ONLY）
- SUNF product Runtime：目標 Runtime 與 provider effect/readback（HOLD_NOT_IMPLEMENTED）
- E12-KAF product Registry：單一 Registry/store/typed edges/migration（HOLD_NOT_IMPLEMENTED）
