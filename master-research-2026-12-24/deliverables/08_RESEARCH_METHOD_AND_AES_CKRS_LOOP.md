# 08｜研究方法、AES／CKRS 工具鏈、JIT/HARNESS/LOOP 與證據邊界

## 1. 工具鏈掛載與健康檢查

- **AES**: `1.0.0`，AMBP revision `2026.12.23-r14`，profile `aes-joint`，Python 3.11.9；CLI `scripts/aes_cli.py version`、`doctor --ckrs-root ...`。
- **AES-CKRS**: `0.7.0`，plugin tree SHA `25df2984125a6f44b1acd0c569fd29b9d84ce276bb901ff2dc119f47c79e8a7a`；`doctor` 回 `ckrs_live_binding.ok=true / status=VERIFIED_READBACK`。
- 以上是版本／樹讀回，不是 host attestation、J5 或正式 qualification。

## 2. AES 工程控制面

1. `GoalCard`：記錄 objective、constraints、verification、stop_conditions、scope/acceptance refs。
2. `plan import-native`：建立單一 mission 的 GoalBinding 與 append-only PlanRevision R1；PlanRevision 8 任務（T01–T08），R1 M2 activation 成功。
3. `LaneMatrix`：3 條唯讀研究 lane（lane-primary、lane-blueprints、lane-legacy）＋ Main 控制 lane；disjoint write scope；shared max active children=3。
4. Native subagents：A/B/C 三個唯讀研究子代理並行；A 完成後關閉；B/C 完成後關閉；Main 為唯一 canonical writer。
5. **動態 PlanRevision R2**：CKRS O4 發現真實 gap（65 實體 vs 64 唯一 SHA、legacy 測試分母差異、AIF 上位狀態）→ append-only `plan revise` 新增 T09，Main synthesis T05 加依賴 T09；自動 invalidated T05–T09；不變更 T01–T04。R2 activation 成功，舊 activation 標 stale。
6. 所有 AES 收據保持 `LOCAL_TEST_ENV_ONLY / TEST_ENV_ONLY_NOT_ATTESTATION`。

## 3. AES-CKRS 研究迴圈（JIT dynamic DAG）

- `brief`：adaptive mode；13 個 requested dimensions（original_intent、design_intent、requirements、pain_points、functions、positioning、goals、comparison、counterevidence、tradeoffs、recommendation、evidence、limitations）。
- `jit-init`：O0 corpus/obligations → O1 parallel retrieval → O2 outline → O3 deep read/synthesis → O4 gap check → O5 evidence axes → O6 triggered challenge/review → O7 canonical report → O8 self-check/manifest。
- **O0** DONE：AES/CKRS mount、Goal/Plan、source inventory 65/65、lane assignments。
- **O1** DONE：三 native research lanes＋CKRS exact-lexical search ledgers（SUNF、E12-KAF、MHC、HMGF、Registry、FAIL-CLOSED 等）＋ drilldown E12-KAF。
- **O2** DONE：`research/synthesis/coverage-outline.md` 13 維度與來源覆蓋計劃。
- **O3** DONE：三 lane 報告與 327 條 evidence；Main 深讀關鍵來源並完成 canonical report draft。
- **O4**：首次 strict audit 發現缺失 `design_intent` 與無有效 explicit file locator；已修補標題、補入 `current_handoff_v1.1.1.json:41` 與 `TASK_GRAPH_v1.1.1.json:46` 後重跑 PASS（100 locators、coverage 1.0）。另觸發真實 gap：來源計數 delta、legacy 測試分母與 AIF 狀態 → 動態新增 O1b/O3b 與 AES T09。
- **O1b / O3b = DONE**：針對 gap 的定點回讀與再綜合已完成（`research/lane_blueprints/gap-closure.md`）；O4 重檢 DONE，動態分支已閉合。
- **O5**：證據軸分開（provenance = hash/定位可重算；semantic_alignment = 研究閱讀與引文對齊；independence = 同源／鏡像去重後仍有限；challenge = 由實際反例與衝突觸發）。
- **O6 = DONE**：本輪有真實衝突／反例 trigger（legacy 未證命題、AIF 狀態、版本分母、QFC/HQMCF 邊界），fresh-context reviewer 獨立審閱回 `ACCEPT_WITH_NOTES`、0 blocking；非阻斷校正已處理，見 `assurance/fresh-review.md`。
- **O7 = DONE**：單一 canonical `research/research-report.md` 完成，strict report-audit PASS（13/13 維度、coverage 1.0、0 missing）。
- **O8 = DONE / JIT COMPLETE**：delivery manifest 93 files 經 CKRS build/verify 無 missing/unlisted/hash/bytes mismatch；local harness **27/27 PASS**；secret scan clean；AES Plan R2/activation R2 與 65/65 source integrity 都可重跑。

## 4. HARNESS／LOOP 原則

- **HARNESS**（本 repo `harness/verify_delivery.py`）只驗可重算事實：source hash/bytes/lines、65/65 證據覆蓋、quote 行範圍（嚴格字元子串與空白正規化分開計數）、authority rank 1–6、W0–W9 DAG 無環且 W8 為 LATER、A0–A4 全部 NOT_RUN、JIT/report-audit/manifest/secret-scan 狀態。它不做語義真值判決。
- **LOOP** 只在具體 gap/fail 時有界重讀、修正；本次只有 O4 真實 gap 一輪；沒有背景無限自我修正，沒有自動升格。
- **AES loop audit**（官方工具自身 runtime）本次結果 `ok=false / FAIL_CLOSED`，原因是 plugin runtime 缺上層 EDL、TRC probe、JIT decisions 與 trust anchor，**不是本任務研究失敗，也不能被寫成 AES 正式閉環通過**；本報告明確保留 `evidence/aes-loop-audit.json` 的原始結果。

## 5. 證據成熟度與 claim ceiling

| 類別 | 本輪能做到 | 不能宣稱 |
|---|---|---|
| 來源／定位 | hash、bytes、lines、逐字引文、65/65 覆蓋 | 全量逐句人工語義裁決、外部原文校勘 |
| 研究整合 | 13 維度、法位裁決、反證與衝突 | Owner 正式核准、canonical spec |
| 動態治理 | 動態 DAG、PlanRevision R2、fresh review | 完整 production lifecycle、native host attestation |
| 工程 | 本次 harness 與 JSON 證據可重跑 | 已部署 E12-KAF／CTFE／SUNF、A0–A4 效益 |
| Runtime | 設計與契約分析 | 真實效果、TQAEP 驗收、L5、J5、release |

## 6. 限制

- exact-lexical ripgrep 不是 QMD hybrid、embedding 或語義搜尋；沒有 QMD／native subagent 之外的秘密收集。
- 三條 lane 非全量逐行閱讀所有 36MB；覆蓋與已讀章節由各 lane coverage JSON 明列，主要來源與高優先仲裁段有深入閱讀。
- 鏡像、附錄、歷史版本大量重複；evidence ledger 保留來源 identity，後續研究不得重複計分。
- 本 repo 公開的是研究報告、證據定位、aggregate/hash；不包含受權利限制的完整 `source/` 原文或任何憑證。
