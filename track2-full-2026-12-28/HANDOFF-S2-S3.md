# HANDOFF S2 / S3 — E12 軌二全量 v2

> 日期：2026-12-29（Asia/Taipei）｜final_status：`TRACK2_V2_DELIVERED_DOWNGRADED_EFFECTIVE_N_UNKNOWN`｜claim_ceiling：`TEST_ENV_ONLY`｜declared_claim_ceiling：`DESIGN_ONLY`｜owner_acceptance：`PENDING_OWNER`｜host_authenticity_verified：false

## 0. 固定交付入口（軌一 shadow intake / S3 對帳）

- **供件入口**：`supply-v2/SUPPLY-MANIFEST.json`（SHA-256 `f3e304067b339aaa6bbb5c031dfda36620bce154755aa24f0e38baab4099f1c1`）
- **供件收據**：`supply-v2/SUPPLY-RECEIPT.json`（SHA-256 `25456c2ea21016e631e743504e3886d6e47293376ebfd611284990016a68d992`）
- **批次**：`BATCH-01-40.json`, `BATCH-02-7.json`
- **軌一介面 envelope**：`supply-v2/TRACK1-HANDOFF-ENVELOPE.json`
- **供件格式**：`supply-v2/FROZEN-FORMAT-V2.json`
- **軌一 shadow 邊界**：`TRACK1_SHADOW_INTAKE_ONLY_NOT_MEASURED_BY_TRACK2`；軌二未跑 shadow 量測／攔截判定。
- **v2 supersede v1**：v1 保留在 `../track2-e12-decode-2026-12-28/supply/`，標記 `SUPERSEDED_BY_V2`，不刪除、不計入認證分母。

## 1. 前置與封存核實

- 第一程 immutable 15/15、active 441/441、HANDOFF table 11/11 全部相符；第一程 tree 指紋保存在 `preflight/HASH-VERIFICATION.json`。
- source 正本 66 檔全量 SHA-256 釘版唯讀；AES 1.1.2 tree 指紋見 `preflight/AES-FINGERPRINT.json`；第一程目錄未改寫。

## 2. 反模板負測與隱藏集

- 確定性變異：**846/846 killed = 1.0**（18 類突變；0 survivor）。
- v2 洗牌重配：**pass rate 0.0，all_rejected=True**。
- v1 洗牌負測：舊結構 GATE **74/74 仍全部 PASS**（證明無語意鑑別力）；同一 v1 洗牌件由 v2 語意 GATE 攔下 **74/74**。
- 第二席 hidden set 已於供件前封存：30 案（24 known-bad + 6 positive-control），seal `a9e6fe8e89b0341e49e86e43cb6fa269dba7c20472e81b23e8f1da7a813e7855`，self-audit `True/30`；因其 schema 與最終 scaffold schema 不同，未冒充直接 hidden-set gate 30/30，列為殘餘 `R-T2V2-10`。

## 3. AMBP 續編、11+1 覆蓋與 deferral

- additive 續編 2 批（40＋7 件）；全部 clause_refs 在封存 390 條條款庫或 additive 條款中解析；封存條款庫未回寫。
- 11+1：8 格 verified（僅路由契約口徑）＋4 格 typed deferral；未處理格 **0**；每件五格（引文／機制／消費者／失效／可證偽）完整。
- Typed deferral 維持 4 格：P-B07、P-D09、P-D10、P-D11；edition/rights/span 無法綁定，deadline 2027-01-15；分母誠實保持 8/12 verified。
- D2 scope map：mapped 8/12；**NO_MAPPING 4/12 = 0.3333333333333333**；原因為 4 typed deferrals。
- 德勢場核對：封存條款庫無明文 Φ_德/value-field REQ/AC；已 additive 補 3 條req＋3 AC（`decoded-ambp/ADDITIVE-CLAUSES.json`），並在 `scaffold.profile_policy_kernel.enforce_value_field` 以 gate／扣分／reviewer fail 實作；哲學宗教權重 0；名稱承接不等動力學承接。

## 4. 腳手架施工與實測

- 單一入口：`python -B scaffold/cli.py`，命令含 `decode-span`、`verify-item`、`verify-supply`、`verify-ledger`、`verify-value-field`。
- 端到端：pinned source span → profile/mechanism decode → semantic GATE（三判準＋三重疊合軸＋+1）→ append-only hash-chain receipt。
- `evidence/E2E-RUN.json`：兩次乾淨 temp replay **item bytes identical = True**、**gate output digest identical = True**、negative deferred-profile exit 2 fail-closed、verify-supply exit 0。
- 單元／整合測試：`evidence/UNIT-TESTS.json` 12/12 OK；consumer registry 27 declared / 19 used / 0 missing，全部 callable 且 file-pin；拆除條件寫死 `scaffold/REMOVAL-CONDITIONS.json`。

## 5. 真解碼供件 v2

- 最終有效供件：**47 件**（全部 `FINAL_PASS`；三軸全 PASS 47；+1 PASS 47）。
- 每件：逐字 span＋locator＋source/quote SHA-256、解碼機制、rule/invariant/boundary、真實 consumer part/interface/version pin、失效模式、可執行可證偽條件、clause alignment、value-field guard、三重疊合軸證據。
- 74 是軌一收件門、不是生產配額：原始 74 件候選經 fresh-context 語意審計（47 PASS / 27 FLAG）只保留 audit-PASS 的 **47** 件；**effective_n（同簇折算）= 42**，最大簇占比 **0.0851**；unique quotes 47、unique mechanisms 19、unique consumers 19。
- **未達 74 狀態：UNKNOWN**（`R-T2V2-05`）；不降判準湊數。原始 semantic audit 74 件中 27 件被標記 DROP/REWRITE，最後保留 47 件 audit-PASS 件；此誠實不足入殘餘。
- 字典層：V5.5 實際 356 列（56 increment + 300 inherited；比標稱 360 少 4，如實記錄）；術語對位 8/47（只在釘版引文上做字面詞彙候選比對，非語意或權威證明），其餘 39 件 `NEW_TERM_PENDING_REVIEW`；HY-LTK 僅候選、不作判定依據。

## 6. G4 四機制錨點

- 現況：5 個 T1/T2 候選錨點，第二席核與 Owner countersign **PENDING**；4/4 維持 `DESIGN_ONLY`、`dual_promotion_allowed=false`。
- 嚴格原窗（2026-11-01..12-28）下 delegation_decay 等可能回落 NO_EXTERNAL_ANCHOR；詳 `g4/G4-ANCHOR-RESEARCH.json` 與 `g4/G4-DISPOSITION.json`。不得把候選錨點當正式升格。

## 7. E1 HOLON

- 狀態：**NOT_RUN**（reason：軌一 checker 新答案卷校準未達、E1 真 workorder/共用資源未排；`E1_PROMOTION_ELIGIBLE=false`）。
- 未以本地模擬冒充，不佔 shared Go；殘餘 `R-T2V2-03`，不擋其他交付。

## 8. 166 AC / 12 OPEN_HOLD

- 原始 166 件在凍結時全 `NOT_RUN`（保留）；本程凍結軌二適用分母 **35**，軌二局部檢查 PASS **35**、FAIL 0、NOT_RUN 0；非本程範圍 131 件維持 scope-excluded。
- **這不是正式產品 acceptance**；完整 166 產品 AC 未跑，`formal_qualification=false`、`production_release=false`。
- 12 OPEN_HOLD 全部保留（0 closed）；正式產品與 release 維持 HOLD/FAIL-CLOSED。

## 9. 第二席抽查與獨立審查

- 第二席直跑 CLI（OpenCode Go pinned `deepseek-v4.1-flash`）已完成 3 次呼叫，模型 observed 全部 `deepseek-v4.1-flash`；reported costUSD 見 `ledger/OPENCODE-GO-USAGE.json`（合計 US$8.252693，usage accounting，不是新購買）。
- 首輪 blind spot check（30 案）：real 20/20 pass；bad 8/10 rejected（漏 wrong-digest 與 unknown-falsifier）。
- 同封存樣本 RCA 重核：real 16/20 pass（4 件被指出 mechanism 過度延伸）；bad 10/10 rejected；**未換件重抽**，兩次結果保留；依 RCA 收緊 GATE v2.1、改 quote-derived decode 與全量 fresh-context 語意審計，移除 27 件 audit-FLAG 件，保留 47 件 audit-PASS 件。第二席正式抽查仍列 `R-T2V2-04`（未 clean pass）。
- fresh-context 審查：verdict **ACCEPT**、blocking 0（`review/INDEPENDENT-REVIEW.json`）；provenance=`SAME_SESSION_FRESH_CONTEXT_SUBAGENT`、external_independent=`False`。此審查為同 session fresh-context 子代理、只讀標準＋成品、不繼承 maker 推理；依 Owner 口徑不冒充外部獨立認證，限制列 `R-T2V2-12`。

## 10. 飛輪回流 / 軌三接口（只定接口，不組裝）

- `fabric/FLYWHEEL-RETURN-INTERFACE.json`：待驗交付格式、軌一實驗回流格式、修補上限 3 輪、過驗件 SUNF 升格標記欄、初版整合清單格式（只收過驗件）。
- `fabric/TRACK3-INTERFACE.json`：引用 track3 baseline v1（pack `sha256:739405...`、16/16 裁決 resolved、未決 0、baseline FROZEN）；收養前作規格禁止、先抽查；baseline freeze 為 E12 enforce 前置。
- 本程不跑 SWOF 提取整合、不採納 track3 概念為規格、不組裝 SUNF、不開 ACC-2/Gen2、不碰基線/登記表。

## 11. 殘餘與成本

- `ledger/RESIDUAL-LEDGER.json`（14 筆，四欄位 `impact/trigger/due_date/compensation` 完整）；重點：R-T2V2-01 4 deferral、R-T2V2-02 G4 countersign、R-T2V2-03 E1 NOT_RUN、R-T2V2-04 第二席抽查未 clean／樣本為裁切前版本、R-T2V2-05 effective_n 42<74、R-T2V2-06 術語待審、R-T2V2-07 V5.5 356/360、R-T2V2-08 166 formal AC、R-T2V2-09 12 OPEN_HOLD、R-T2V2-10 hidden schema、R-T2V2-11 value-field 供件 0/47、R-T2V2-12 同 session 審查非外部獨立、R-T2V2-13 解碼句式外殼、R-T2V2-14 +1 acceptor independence 標籤。
- `ledger/COST-LEDGER.json`：local WU 8819/12000；second-seat invocations 3；opencode reported costUSD 8.252693；external purchase 0；publication 0；UAC 0。
- 成本上限開工凍結 12000 WU；本程無期中調高；token/time 不設上限。

## 12. 停點

本程交付、殘餘與未決全部落盤即停；雙升格、ACC-2、Gen2、SUNF 組裝待 Owner 授權。下一程只可在本 HANDOFF 與 manifest 讀回基礎上續作，不得回寫第一程或封存證據。
