# E12 Lane Report（唯讀子代理 Nash）

- agent_id: 01a2afe7-51a6-79e1-ab20-b8e9c1d0530d
- scope: E12 v2 + annex + requirements/crs/work-packages + CANONICAL PLAN
- mode: read-only; no files written by subagent
- claim ceiling: TEST_ENV_ONLY

## 關鍵定位與不降級摘要

1. 責任邊界（M §4 L238-291、§6.1 L330-348）：Owner 掌意圖/scope/budget/K0/Oracle/rights；AES 唯一控制面；CKRS 唯一研究面；E12-CRE 八責任；E12-KAF 單一 append-only Registry；SUNF 唯一 Runtime。AES grant != SUNF lease。
2. 五 facets（M §6.2 L350-364）：Knowledge/Algorithm/Function/Code/Data 共用一 envelope；Wiki/FTS/向量/圖/DuckDB/QMD 都是可重建投影。
3. Schema：E12 v2 overlay 後 strict contract 為 18 definitions/18 examples；13 legacy + TypedEdge/EffectIntent/EffectAttemptRecord/ExecutionGrant/ResearchDecision。
4. CTFE/IR（M §6.6 L402-415；A R-E12-07 L55-57；R-E12-16 L98-103）：D0–D7、IR0–IR4 唯一整數層，IR4 需 approved bridge + math_guard + CP/TP/TNI + independent review；D0-D7 ↔ IR0-IR4 仍有兩份候選表，必須保留為 HOLD/RECONCILIATION_REQUIRED，不得靜默任選一份。
5. Navigator（M §6.7 L417-428；A L59-61）：六決策 REUSE/ADAPT/COMPOSE/EXTEND/RESEARCH/REJECT 與 span_dispositions（MAPPED/AMBIGUOUS/NOT_APPLICABLE/REJECTED/UNREVIEWED）分欄；UNREVIEWED 不計覆蓋。
6. AFC（M §6.8 L430-436；A L63-65）：Algorithm/Function/Code 不可壓扁；asset_key=(profile,stable_id,kind,revision,record_digest)；typed refs 必須可解析並重算。
7. HY（M §7 L444-518；A R-E12-06/17）：唯讀候選 Reference Profile，不派工/訓練/授權/發布/自批；private ledger、CBETA 原文、holdout、.pem 永不公開或整批入 KAF；公開 repo 僅 bounded projection。
8. HQMCF（A R-E12-16 L98-103）：canonical namespace `hqmcf-qfc-mcf`；舊 HQMCF-QFC 僅 alias；QF01–08 固定，MCF 只是 Profile，非 QF09/第七 Kernel/第二 IR；CT01–16 是 QFC→QRF adapter，不屬 E12-CTFE；gates FAIL-CLOSED。
9. 34 條 REQ-KAF-001..034 全在 M §9.1；`AC--KAF-*` 原雙連字號是缺口，已在 AMBP 正規化為 `AC-E12-R001..` 並保留原 req_id。16 條 REQ-GAUD-001..016 是 global audit overlay，不能混作 34 條 KAF。
10. 20 工作包 KAF-W00..W19：M §8.1 L526-547；HY 別名應為 HY-WP01..05，原 HY 使用 KAF-W09–W11/W18 標記為 LEGACY_LABEL_COLLISION_REPAIRED；AUD-W00..W11 是審查治理，不得取代 KAF 20 包。
11. 12 CR（M §11.3 L689-691）：CR-KAF-01..12 全部 OPEN_HOLD_DO_NOT_PROMOTE；6 HOLD 與 OPEN_HOLD 12 類並存但不得合併掩蓋。
12. 19 blockers（M §11.1 L654-676）：B01–B19 涵蓋權限升格、雙寫、stale、schema、評測、secret/executable、ontology 等。

## 研究與衝突裁決

- 必須保留 `requirements.json` 34 條、`goals.json` 8 條、`work-packages.json` 20 條、`unresolved-crs.json` 12 條的 lineage；本次 AMBP 新增 16 條 global audit overlay，總計 50 條 requirement。
- 原 KAF-W09–W11/W18 之 HY 命名碰撞已在 AMBP 中附加 HY-WP01..05 alias 並保留 legacy 註記。
- 所有 A0–A4/B0–B4、HY 44 tests、HQMCF 101 tests/Lean/remote CI 未在本輪重跑，必須維持 NOT_RUN。
