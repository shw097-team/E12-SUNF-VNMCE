# PACK04 · 施工、驗收與交付（e12-cre-kaf-ambp-20261226）

## 切片 DAG（投影原生 tasks.md，不另立清單）

| 任務 | 依賴 | 退出 |
|---|---|---|
| KAF-W00 |  | 記錄 AES 1.1.0／AMBP 2026.12.25-r18、AES-CKRS 0.8.0、PA-ASES Blueprint Compiler 0.6.0、PA-ASES FDE Stack 0.5.0 工具鏈收據 ; 30-entry source manifest（14 authority + 10 derived + 6 transitive read-only sources）bytes/SHA/lines 固定 ; Owner scope／K0／Frozen Oracle／名冊待決清單明列 |
| KAF-W01 | KAF-W00 | 每個來源具 edition/license/rights_ref 或缺證 HOLD ; E10/E12/PRIOR/HY/HQMCF namespace 隔離 |
| KAF-W02 | KAF-W01 | KafRecordEnvelope strict schema 通過 ; append-only/revision/parent_digest/digest collision negative tests 通過 |
| KAF-W03 | KAF-W01 | claim 必須綁 source_span/quote/axes ; provenance／independence／semantic_alignment／challenge 不可平均抵銷 |
| KAF-W04 | KAF-W02,KAF-W03 | 每階段 candidate_only=true ; IR4 三項 bridge/guard/review 缺一即拒收 |
| KAF-W05 | KAF-W04 | REUSE/ADAPT/COMPOSE/EXTEND/RESEARCH/REJECT 均有正反例 ; 任何決策不得產出作用權限 |
| KAF-W06 | KAF-W02 | Knowledge/Algorithm/Function/Code/Data 各一 strict example ; AFC 三元組不可壓扁，typed edges 可多對多 |
| KAF-W07 | KAF-W02,KAF-W06 | revision/revoke 事件可沿 reverse edges 找受影響節點 ; 索引重建不改 canonical digest |
| KAF-W08 | KAF-W07 | SQLite FTS5／QMD／symbol index 任一投影可由 canonical records 重建 ; 投影不含唯一權威資料 |
| KAF-W09 | KAF-W01 | 5,796 檔／770,325,182 bytes 盤點與 extension 風險表 ; 92-artifact main manifest 與 snapshot digest 97aae3a3… 驗證 ; 清單排除 .pem/私有原文/executable，不執行 |
| KAF-W10 | KAF-W09 | adapter 僅允許 query/show/impact 類唯讀操作 ; 不得 training/model run/grant/promote ; 版本 pin 91a1148 與 snapshot digest 固定 |
| KAF-W11 | KAF-W06,KAF-W10 | Knowledge/Algorithm/Function/Code/Data 映射表全數有退出／隔離狀態 ; 私有 ledger 與 CBETA 原文 0 入庫 ; 候選不需也不得自動升格 |
| KAF-W12 | KAF-W04 | QF01–08 僅作可選 Profile 功能族 ; 第九 QF／第七 Kernel／第二 IR 負例全拒收 |
| KAF-W13 | KAF-W03,KAF-W05,KAF-W07 | 一合法來源 span → claim → D0–D7 候選 → KAF record → 負例 → fresh review 全鏈可重播 ; 結果僅 TEST_ENV_ONLY |
| KAF-W14 | KAF-W08 | 以 record id、source locator、state、stale 導航 ; 不得編輯 canonical record 或簽資格 |
| KAF-W15 | KAF-W05,KAF-W06,KAF-W07 | strict contract v2 18 definitions／18 examples 與 16/24/12 traceability 全部通過 ; 90+ unit tests、86+ destructive negative mutations 與 harness 真跑 ; delivery manifest 可重算 |
| KAF-W16 | KAF-W09 | secret scan 0 findings ; 不執行工作區程式、不讀 .pem、不公開私有定位 ; push 前後 readback 一致 |
| KAF-W17 | KAF-W01,KAF-W13 | 五臂等預算、同任務集、盲評、holdout、成本／品質／rollback 指標 ; 全部標 NOT_RUN |
| KAF-W18 | KAF-W11,KAF-W16 | Handoff authority_granted=false、GEN2 ontology、mapped_types 非空 ; EffectReceipt UNKNOWN/APPLIED/NOT_APPLIED 負例通過 ; 不發任何真實 Runtime 租約 |
| KAF-W19 | KAF-W15,KAF-W17,KAF-W18 | CR-KAF-01..12 逐條列 gate 與解鎖事件 ; InstallLKG 與 RuntimeLKG 分帳 ; Owner ACK/公開 release 仍 HOLD |

## 驗收

- `AC-E12-R001`：REQ REQ-KAF-001 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R002`：REQ REQ-KAF-002 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R003`：REQ REQ-KAF-003 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R004`：REQ REQ-KAF-004 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R005`：REQ REQ-KAF-005 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R006`：REQ REQ-KAF-006 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R007`：REQ REQ-KAF-007 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R008`：REQ REQ-KAF-008 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R009`：REQ REQ-KAF-009 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R010`：REQ REQ-KAF-010 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R011`：REQ REQ-KAF-011 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R012`：REQ REQ-KAF-012 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R013`：REQ REQ-KAF-013 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R014`：REQ REQ-KAF-014 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R015`：REQ REQ-KAF-015 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R016`：REQ REQ-KAF-016 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R017`：REQ REQ-KAF-017 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R018`：REQ REQ-KAF-018 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R019`：REQ REQ-KAF-019 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R020`：REQ REQ-KAF-020 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R021`：REQ REQ-KAF-021 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R022`：REQ REQ-KAF-022 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R023`：REQ REQ-KAF-023 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R024`：REQ REQ-KAF-024 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R025`：REQ REQ-KAF-025 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R026`：REQ REQ-KAF-026 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R027`：REQ REQ-KAF-027 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R028`：REQ REQ-KAF-028 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R029`：REQ REQ-KAF-029 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R030`：REQ REQ-KAF-030 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R031`：REQ REQ-KAF-031 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R032`：REQ REQ-KAF-032 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R033`：REQ REQ-KAF-033 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R034`：REQ REQ-KAF-034 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。
- `AC-E12-R035`：補丁需求 REQ-GAUD-001 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R036`：補丁需求 REQ-GAUD-002 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R037`：補丁需求 REQ-GAUD-003 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R038`：補丁需求 REQ-GAUD-004 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R039`：補丁需求 REQ-GAUD-005 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R040`：補丁需求 REQ-GAUD-006 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R041`：補丁需求 REQ-GAUD-007 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R042`：補丁需求 REQ-GAUD-008 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R043`：補丁需求 REQ-GAUD-009 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R044`：補丁需求 REQ-GAUD-010 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R045`：補丁需求 REQ-GAUD-011 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R046`：補丁需求 REQ-GAUD-012 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R047`：補丁需求 REQ-GAUD-013 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R048`：補丁需求 REQ-GAUD-014 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R049`：補丁需求 REQ-GAUD-015 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
- `AC-E12-R050`：補丁需求 REQ-GAUD-016 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。
