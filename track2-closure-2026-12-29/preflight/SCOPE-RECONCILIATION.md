# SCOPE-RECONCILIATION — E12 軌二 closure（track2-closure-2026-12-29）

> **as_of_utc**：2026-12-29T00:55:23Z  
> **claim_ceiling**：`TEST_ENV_ONLY`（供件／S3 之 declared promotion ceiling 為 `DESIGN_ONLY`）  
> **狀態**：`PREFLIGHT_SCOPE_RECONCILIATION_ONLY`；本檔不宣告任何工作項完成、驗收或升格。  
> **owner_acceptance**：`PENDING_OWNER`；`host_authenticity_verified=false`、`formal_qualification=false`、`production_release=false`。  
> **本子代理只讀來源、只寫**：`preflight/SCOPE-RECONCILIATION.md` 與 `preflight/SCOPE-RECONCILIATION.json`。未改寫封存證據、軌一／軌三本體、`source/` 正本、AES 本體或憑證。

---

## 0. 一句話結論

使用者本次十項工作是 `track2-full-2026-12-28` 的**再上一層 closure 範圍**：現行 closure 的 `GOAL.md`／`PLAN.md`／`TASKS.tsv` 已把大部分工作放入 T02–T15，但仍需把 **v2 原本允許降標／列殘餘的項目** 明確升成 blocking must-pass，並補上 v2 沒有的 **G4 逐機制第二席核定、E1 真跑（不是 NOT_RUN）、value-field 供件、術語逐項裁定、V5.5 356/360、shadow 實際交付／回流接收、S3 準備包、異 session 外部獨立審查**。  
**核心缺口**：v2 的 `effective_n=42 < 74`、第二席抽查未 clean、hidden set schema 未對齊、G4 第二席未核、E1 `NOT_RUN`、value-field applicable `0/47`、術語 `39/47` pending、V5.5 少 4 列、shadow 尚未交付 v3、S3 準備包不存在、獨立審查是同 session fresh-context（非外部）。因此本次不能用 v2 的「降標交付＋殘餘列清」當出口。

### 0.1 先讀到的封存事實（唯讀）

- `track2-closure-2026-12-29/preflight/ARCHIVE-HASH-VERIFICATION.json` 已記錄第一程 `track2-full-2026-12-28` 經 `SEAL-MANIFEST.json` 驗證：**1032/1032 files、21,427,550 bytes、tree SHA-256 `5fa4a94d…813db02`、manifest SHA-256 `3f4e3a70…16e9f70`、missing/mismatches=0、restore rerun ok**。本範圍對帳子代理未改寫該檔或第一程；僅把它當 preflight 輸入，最終出口仍需 closure 自己的新 manifest／還原重跑。
- v2 `EXIT-GATE.json` 自報 `TRACK2_V2_SCOPE_DELIVERED_WITH_DECLARED_RESIDUALS`，並明列 14 筆 residual；`HANDOFF-S2-S3.md` 亦明確承認 47 件 raw／effective_n 42、27 件 audit-FLAG 排除、第二席抽查未 clean、hidden set schema 未對齊、G4 待第二席、E1 NOT_RUN、39 術語待審、V5.5 356/360 少 4、VF 0/47、外部獨立審查不足。這些是本次 closure 的起跑缺口，不是可沿用 PASS。
- 條款庫 `CLAUSE_LIBRARY.json` 為 **390 條**（166 req + 166 AC + 46 WP + 12 OPEN_HOLD）。以關鍵詞掃描條款庫，**shadow／第二席／G4／V5.5／deferral／S3／assembly／hidden set／effective_n 等詞在 390 條標題中沒有明文條款**；它們是本次 Track2 操作型 must-pass，需在 closure control 明確新增，不可偽稱是封存條款庫新增或改寫條款。AMBP 仍透過來源、獨立保證、claim ceiling、驗收與 OPEN_HOLD 條文施加邊界（見 §9）。

---

## 1. 依據與唯讀輸入

本對帳依下列權威／顯示層級閱讀（不改寫）：

1. 本次 closure：`track2-closure-2026-12-29/GOAL.md`、`PLAN.md`、`TASKS.tsv`、`TASK-LIST.md`、`preflight/ARCHIVE-HASH-VERIFICATION.json`。
2. 第一程封存（v2）：`track2-full-2026-12-28/GOAL.md`、`PLAN.md`、`TASKS.tsv`、`HANDOFF-S2-S3.md`、`EXIT-GATE.json`、`control/MUST-PASS.json`、`MUST-PASS-ADDENDUM-2026-12-28.json`、`SEMANTIC-GATE-SPEC.json`、`COST-CEILING.json`、`ledger/RESIDUAL-LEDGER.json`、`supply-v2/SUPPLY-MANIFEST.json`、`supply-v2/DIVERSITY-REPORT.json`、`supply-v2/MUTATION-REPORT.json`、`supply-v2/SHUFFLE-REPORT.json`、`checker/`、`g4/`、`holon/`、`dictionary/`、`decoded-ambp/`、`fabric/`、`review/`、`acceptance/`、`seal/`。
3. 前一程降標：`track2-e12-decode-2026-12-28/HANDOFF-S2-S3.md`、`EXIT-GATE.json`、`clause-library/CLAUSE_LIBRARY.json`、`clause-library/SEAL-RECEIPT.json`。
4. 上位 AMBP：`ambp-full-reaudit-2026-12-26/GOAL.md`、`HANDOFF.md`、`CLOSEOUT.md`、`deliverables/E12-CRE × E12-KAF_AMBP_v1.1.md`、`deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.1.md`；全域稽核：`global-integration-audit-2026-12-25/HANDOFF.md`、`CLOSEOUT.md`、`deliverables/remediation/OPEN_HOLD_REGISTER.json`；Master Research：`master-research-2026-12-24/HANDOFF.md`、`CLOSEOUT.md`。
5. 唯讀來源：`source/12-EDD_12經統一工程解碼字典_藍圖.md`、`source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md`、`source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md`、`source/SUNF-VNMCE V2.0-HMGF_討論.md`、`source/E12-CRE V2.0 x E12-KAF_討論.md`。

### 1.1 最關鍵輸入與 SHA-256（完整清單見 JSON `inputs[]`）

| 檔案（相對於 repo root，除非另註） | SHA-256 |
|---|---|
| `track2-closure-2026-12-29/GOAL.md` | `1c9abe51694545b609f043dbeb6cee69f9f6852950b5899a8ccb0b06df5f755b` |
| `track2-closure-2026-12-29/PLAN.md` | `9f08d34c26cce82729a121bea2a292a1fef0792c0ea832e2c39b6d96ea4f731e` |
| `track2-closure-2026-12-29/TASKS.tsv` | `1e51e62d949fdedb7a68e8998e2b72b347e1246ba0f404c368e299554068edf0` |
| `track2-full-2026-12-28/HANDOFF-S2-S3.md` | `9dc222e3616799349b1db6fc3ed49c9ec1435fd8d5c89c841f073d17125067ef` |
| `track2-full-2026-12-28/EXIT-GATE.json` | `aa776a83a9f42055079583be6cb2200eb82df06e136eaf20e87e0b4d0b2f8926` |
| `track2-full-2026-12-28/control/MUST-PASS.json` | `eade3918bf375704e8d6ea921c8fc972b8372b114762c5434532a611728aa9b1` |
| `track2-full-2026-12-28/control/SEMANTIC-GATE-SPEC.json` | `3f02d58a38dee23caebc6f0ad3ff3f443eaabfd597877db579c163601658b846` |
| `track2-full-2026-12-28/ledger/RESIDUAL-LEDGER.json` | `94ba3dfb80a7e541da96a2ee91ddeb4f3f47837ae63442acb2731ecbcbd3f58e` |
| `track2-full-2026-12-28/supply-v2/SUPPLY-MANIFEST.json` | `f3e304067b339aaa6bbb5c031dfda36620bce154755aa24f0e38baab4099f1c1` |
| `track2-e12-decode-2026-12-28/clause-library/CLAUSE_LIBRARY.json` | `90f92f6170a28ab5f6d090a4093369588b237247e451fadd72425c7630854f50` |
| `ambp-full-reaudit-2026-12-26/deliverables/E12-CRE × E12-KAF_AMBP_v1.1.md` | `50e71e8ee02c8d7a305b04413e5c455e904282280b8fab7c36fe0ae16c7e6dfe` |
| `ambp-full-reaudit-2026-12-26/deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.1.md` | `50aa0b9c7a739921b77d17ce7e869c50d5106b98886cce21f17bd223566a1a9d` |
| `track2-closure-2026-12-29/preflight/ARCHIVE-HASH-VERIFICATION.json` | `9d0acd9505900c1c22f84edcd6483f344bd495c403ed8140c7fb76dd28357b56` |

---

## 2. 封存基線現況摘要

| 項目 | v2 封存現況 | 本次 closure 目標／是否已被列為 blocking |
|---|---|---|
| 供件 raw／effective_n | raw `FINAL_PASS` 47；same-cluster discounted `effective_n=42`；target 74 未達；74 個原始候選語意審計 47 PASS／27 FLAG，27 件被排除 | **raw≥74 且 effective_n≥74**；27 FLAG 修復或新產真件；軌一收件門通過 |
| 三重疊合／+1 | 三軸 47/47 PASS；+1 47/47 PASS；但 +1 本地規則接受器欄位被標 `independent_of_maker/checker=true`（R-T2V2-14） | 每件三軸證據；+1 label 改為本地規則接受器、不可冒充外部獨立 |
| 覆蓋 | 11+1：8/12 verified（路由契約口徑）＋4/12 typed deferral；未處理格 0；每 verified 格 5/5 | 空格 0；4 deferral 逐格處理（見 §3.7） |
| 變異／洗牌 | 18 類 ×47＝846/846 killed（1.0）；v2 shuffle pass 0.0；v1 shuffle 在舊 gate 74/74 PASS、v2 gate 拒 74/74 | 對 final v3 全集重跑，維持 kill 1.0、shuffle 拒絕全數；GATE 版本號與全量重跑紀錄 |
| 句式外殼 | 47 件 `decoded_rule/invariant/boundary/failure_modes` 共用生成句式（R-T2V2-13 unresolved） | 外殼殘餘消除；逐件 quote-grounded 非樣板文字；非模板檢查可重現 |
| 第二席抽查 | 首輪 real 20/20、bad 8/10（漏 2）；重核 real 16/20、bad 10/10；同封存 pre-trim 30 案；無 clean pass；模型 observed 全部 `deepseek-v4.1-flash`；回報成本 US$8.252693 | 新樣本分層盲抽 real n≥20 + known-bad 對照；clean pass；模型硬門；失敗修補後重抽新樣本、保留舊結果 |
| Hidden set | 30 案（24 known-bad＋6 positive），self-audit ok，但 schema 與最終 v2 scaffold 不合，未直跑；R-T2V2-10 | schema 對齊後另封存、直跑、揭曉計分（不冒用舊結果） |
| G4 四機制 | `delegation_decay`／`permit_interception`／`effect_reconciliation`／`evolution_eligibility`；5 個 T1/T2 候選；第二席核與 Owner countersign pending；全部 `DESIGN_ONLY`、`dual_promotion_allowed=false`；嚴格原窗可能回退 NO_EXTERNAL_ANCHOR | 4/4 逐機制第二席核定；不足維持 DESIGN_ONLY 並明文排除雙升格；不降標準 |
| E1 HOLON | `real_run_status=NOT_RUN`；groups_run 0/12、drills_run 0/4；無模擬冒充；shared Go 0；E1_PROMOTION_ELIGIBLE=false；Track1 checker calibration 未達、answer sheet 未封 | 真跑 12 組＋4 演練；共用資源優先序／重查紀錄；不得模擬冒充、不得停工等 |
| Value-field | 47 件最終供件 `value_field_guard.applicable=0/47`；additive 3 req +3 AC 與 enforce_value_field 已實作但無 VF-applicable 實件 | VF 供件補齊；不得硬塞被 audit 排除的候選；需可重跑 guard 證據 |
| 術語／V5.5 | 8/47 aligned、39/47 `NEW_TERM_PENDING_REVIEW`；V5.5 actual 356＝56+300，declared 360，短少 4（unique surface terms 335） | 39 逐項裁定或清零；V5.5 356/360 對帳（不得捏造缺列） |
| 4 deferral | P-B07／P-D09／P-D10／P-D11；edition/rights/span 綁不到；D2 NO_MAPPING 4/12；deadline 2027-01-15 | 逐格嘗試綁定；綁到轉 verified；綁不到維持 typed 並更新 trigger／owner／deadline／補償 |
| Shadow | 只有通訊介面（FLYWHEEL-RETURN-INTERFACE）與 v2 47 件 envelope；未交付 v3；未接收實驗回流；未實際跑 shadow 判定 | 交付 v3 envelope；建回流接收器；RCA 修補轉譯 SOP（每 finding 3 輪上限）；誤擋由軌一／獨立判定，軌二不自跑自判 |
| S3 準備包 | 只有 `TRACK3-INTERFACE.json` 與 5 個 T3 接口；無 assembly manifest／接口清單／衝突缺口／驗收條款草案／dry-run | 產出五件 S3 準備包，全部 `DESIGN_ONLY`，不產合併正本、不組裝 AMBP |
| 獨立審查 | v2 fresh review `ACCEPT`、blocking 0，但 provenance `SAME_SESSION_FRESH_CONTEXT_SUBAGENT`、`external_independent=false`（R-T2V2-12） | 異 session／第二席外部獨立審查；blocking 清零；保留舊 review；本輪 subject 重新封存 |
| 封存還原 | v2 自己的 1032 檔封存／restore rerun ok；closing preflight 已重算 archive hash | closure 新 manifest／seal／restore rerun、shared receipt 只 append 本段、HANDOFF 給軌一與 S3 |
| 166 AC／12 OPEN_HOLD | 166 原始 `NOT_RUN`；軌二適用 35 條為 local scope 聚合檢查；12 OPEN_HOLD 全保留；full product acceptance=false | 更新追蹤但不得把 35 local checks 當正式 166 產品驗收；12/12 hold 保持 open |

**重要**：以上「v2 封存現況」是起點，不是本次結果。特別是 v2 的 `effective_n=42`、第二席未 clean、hidden set 未對齊、G4 未核、E1 NOT_RUN、VF 0/47、39 pending、V5.5 少 4、shadow 未交付、S3 未備、外部獨立未做，皆為本次 blocked 原因。

---

## 3. 十項工作逐項對帳

### 3.1 WS-01 供件補足（對應 closure T02／T03／T04）

- **原始要求**：`(1) 供件補足：修復 27 件 audit-FLAG 或新產真件，effective_n 達軌一收件門 74、覆蓋空格 0、句式外殼殘餘消除，變異 kill 與洗牌鑑別力維持、三重疊合逐件證據；`
- **現況**：v2 最終 47 件全部 `FINAL_PASS`、三軸 47/47、+1 47/47；47 unique quotes/spans、19 mechanisms、19 consumers、42 clusters、max cluster 4（share 0.0851）。但 `effective_n=42 < 74`，74 個原候選中有 27 件 audit-FLAG 被排除；R-T2V2-13 句式外殼仍在、R-T2V2-14 +1 標籤不實。11+1 覆蓋 8 verified／4 typed deferral、unprocessed=0。突變 846/846（18 類）；v2 shuffle pass 0.0。
- **Gap**：①raw 與 `effective_n` 皆低於 74；②27 FLAG 未修補或替換；③句式外殼未清零；④+1 接受器 independence 標籤錯誤；⑤要把 `effective_n` 當硬門，不能只湊 raw 數量；⑥必須對 final v3 全集重跑 mutation／shuffle／diversity／三軸。
- **補救**：先完成 GATE v3（非模板檢查、正確 local-rule acceptor 標籤、三軸＋+1），再修復/重產 27 FLAG 或新產真件，直到 raw≥74 且經同一演算法重算 `effective_n≥74`；對每件保留逐字 span、locator、source/quote digest、機制、consumer pin、失效模式、可證偽條件、三軸證據；重跑 18 類以上 mutation、全量 shuffle、v1 negative、diversity/cluster map 與 effective_n；任何新增件不得與既有件同一 semantic cluster 以灌水。
- **Must-pass candidate**：`CMP-01` — final v3 供件 `raw_valid_count≥74` 且 `effective_n≥74`；覆蓋未處理格 0；v2 句式外殼簽名殘餘 0；每件三軸 PASS 與可重算證據；mutation kill rate 1.0；shuffle pass rate 0.0；+1 欄位標 local_rule_acceptor 且不作外部獨立宣稱；v1/v2 位元組不變。
- **狀態**：`BLOCKING_GAP_CONFIRMED`（現行 closure PLAN T02–T04 已列方向，T04 exit condition 有 `raw>=74, effective_n>=74`，必須把句式外殼、+1 標籤與 27 FLAG 修復證據列為 blocking，不能接受「降標 UNKNOWN」）。
- **條款錨點**：AMBP-E12-R010／R011（來源、rights、span、無來源即無規範）、R047（破壞性變異與回歸）、R059（AFC 三元組）、R074（重算與拒 stale）、R076（合格知識成長非文件數量）。

### 3.2 WS-02 第二席分層盲抽 clean pass（T06）

- **原始要求**：`(2) 第二席分層盲抽 clean pass（n≥20＋known-bad 對照，模型硬門 deepseek-v4.1-flash，失敗 RCA 修 GATE/供件後重抽新樣本、舊結果保留）；`
- **現況**：首輪 real 20/20 PASS、bad 8/10 rejected（漏 wrong-digest、unknown-falsifier）；重核 real 16/20（4 false reject：009/002/039/063）、bad 10/10；同一封存 pre-trim 30 案（sample seal `85021ca6…`），未對 final 47 重抽；三次模型呼叫 observed 均 `deepseek-v4.1-flash`，回報 costUSD US$8.252693；R-T2V2-04 未 clean。
- **Gap**：①沒有 final v3 供件上的 clean pass；②舊樣本來自裁切前 74 件 pool，ID 未對應最終供件；③首輪／重核各有漏殺或誤殺；④必須在 RCA 修補 GATE/供件後重抽新樣本，而非沿用舊樣本。
- **補救**：先完成 GATE/供件修補，再從 final v3 供件分層盲抽（profile × mechanism 覆蓋、`real n≥20`、`known-bad controls` 至少維持 10 或更強）；在 dispatch 前封存 sample＋key（答案不進 model brief）；以 seat2 read-only direct CLI（或本次 main 指定的同級第二席 route）跑；檢查實際模型的 `model_usage_keys` 恰好 `["deepseek-v4.1-flash"]`、唯讀工具面 `{Read,Glob,Grep}`、raw stdout/stderr/result hash；任何未達 clean 即 RCA→修 GATE/供件→新 sample id/seal 重抽，保留全部舊嘗試與結果。
- **Must-pass candidate**：`CMP-02` — final v3 新分層盲抽 `real≥20` 全數達 expected PASS、`known-bad` 全數 expected REJECT、模型硬門 PASS、無答案洩漏、無 sample 替換冒充；若失敗，記錄 RCA 與新一輪新 sample；舊結果不可刪改。clean pass 不得只計算 accuracy 而忽略任一 false reject／missed bad。
- **狀態**：`BLOCKING_GAP_CONFIRMED`。
- **條款錨點**：AMBP-E12-R021（獨立保證四軸、exact-set、fresh context）、R074（重算／拒 stale）、AMBP-SUNF-R034（RSI 不得自驗）、R057（reviewer context ≠ maker）。

### 3.3 WS-03 Hidden set schema 對齊後直跑揭曉（T07）

- **原始要求**：`(3) hidden set schema 對齊後直跑揭曉；`
- **現況**：舊 hidden set 30 案（24 known-bad＋6 positive），seal `a9e6fe8e…7855`、self-audit `ok=true/30`；但 schema 與最終 v2 scaffold 不同，無法直接作為最終 GATE 輸入；舊結果不能宣稱 hidden-set gate 30/30（R-T2V2-10）。現有 evaluator 是另寫的 `eval_hidden_set.py`，不是直接經 final GATE CLI/adapter。
- **Gap**：①缺 final GATE schema 對齊的 hidden set/value 欄位；②沒有「封存後直跑」與「先 freeze 後揭曉」證據；③不能把舊 schema 結果當新結果；④必須防止答案 key 進 GATE 執行路徑。
- **補救**：建立新的 aligned hidden set（保留舊 hidden set/seal 原樣，標 superseded 或歷史），欄位完全符合 final GATE v3 報名 schema；先 seal 題目與 key（雜湊綁定），再把 label-free 題目直接餵 entrypoint/CLI，執行後才揭曉 expected labels，比對全部 expected verdict；如舊 negative/positive 仍要用，需逐案 schema upgrade 且重新 seal；固定 gate/spec/schema hash 後才跑，跑後不得改題。
- **Must-pass candidate**：`CMP-03` — final schema-aligned hidden set 已先封存；直接以 final GATE 真實入口執行 label-free cases；揭曉後 `expected=actual` 全數正確（若沿用 30 案即 24/24 known-bad REJECT＋6/6 positive PASS = 30/30）；無 unknown check/schema error；答案不洩漏進 GATE input；舊 hidden set 不變。
- **狀態**：`BLOCKING_GAP_CONFIRMED`。
- **條款錨點**：AMBP-E12-R021、R074、R011；Track2 的 hidden-set 操作門需在 closure control 自建，非封存 390 條直述。

### 3.4 WS-04 G4 四機制強錨點第二席核定（T08）

- **原始要求**：`(4) G4 四機制強錨點第二席核定，補不到維持 DESIGN_ONLY 並明文排除雙升格範圍，不降錨點標準湊過；`
- **現況**：`G4-ANCHOR-RESEARCH.json`／`G4-DISPOSITION.json` 記 4 機制、5 個 T1/T2 候選；`second_seat_anchor_quality_review=PENDING`、`owner_countersign=PENDING_OWNER`；全部 `claim_ceiling_after=DESIGN_ONLY`、`dual_promotion_allowed=false`。嚴格原窗下 `delegation_decay` 之 Macaroons (2014) 可能出窗、`permit_interception` 之 NIST 2020／未標日期 OpenAI 頁可能出窗、`effect_reconciliation` 之 AWS update-only 日期可能不算 original publish in-window；只有 `evolution_eligibility` 的 MDPI 2026-11-30 明確在窗。研究檔也提醒 T2 vendor-only 與 preprint 不得當強錨點。
- **Gap**：①無第二席逐機制核定；②嚴格窗／primary URL 重驗／vendor-only 反例未裁定；③沒有逐機制明文列出哪些機制「不得雙升格」；④不能把候選直接當正式 anchor 或 formal qualification。
- **補救**：固定 G4 標準與 strict window 後，交第二席對四個機制逐一作 anchor-quality 核定，針對每個候選記錄 primary source hash／日期證據／countercheck／是否 in-window／是否可作為強錨；若不足，明確寫 `NO_STRONG_ANCHOR`／`DESIGN_ONLY`，不得用 preprint、out-of-window、vendor-only 或哲學宗教材料替代；任何強錨通過也只更新 anchor 狀態，不在本次做雙升格；明列 `dual_promotion_excluded_mechanisms`／`dual_promotion_allowed=false`；Owner countersign 仍 pending。
- **Must-pass candidate**：`CMP-04` — 4/4 機制各有一筆第二席逐機制核定 receipt（模型／route／來源／日期窗／決策／理由），且 `dual_promotion_allowed=false` 全數成立；無強錨者保持 `DESIGN_ONLY` 並列明確排除；不得降低 anchor 標準。
- **狀態**：`BLOCKING_GAP_CONFIRMED_ALLOWED_DESIGN_ONLY_OUTCOME`（此項唯一允許的未升格終局是「第二席已逐機制核定後仍無強錨，維持 DESIGN_ONLY 並明文排除雙升格」；不是未審核的 PENDING）。
- **條款錨點**：AMBP-E12-R031／R048（A0–A4 未跑不得宣稱改善／release）、R070（外部研究只作 evidence）、AMBP-SUNF-R060、R062（claim ceiling／全部閘門 AND）。

### 3.5 WS-05 E1 HOLON 真跑 12 組＋4 演練（T09）

- **原始要求**：`(5) E1 HOLON 真跑 12 組＋4 演練（共用資源排優先序，排不到並行其他項＋持續重查，不得停工等、不得模擬冒充）；`
- **現況**：v2 `E1-HOLON-RESULT.json`：`real_run_status=NOT_RUN`、groups_run 0/12、drills_run 0/4、`local_simulation_used=false`、shared Go 0、`E1_PROMOTION_ELIGIBLE=false`；前置條件 `track1_checker_calibration_current=false`（Track1 先前 observed false release W95 upper >0.05、calibrated=false）、`answer_sheet_sealed_and_pre_reveal_freezed=false`、`shared_resource_priority_schedule_obtained=false`。`E1-ANSWER-SHEET-CONTRACT.json` 另要求 90-case（74 clean＋16 defects）/校準/盲測/ledger/30-day 等前置；v1 曾有本地確定性模擬 12+4，v2 明確禁止把它當真跑。
- **Gap**：①0 組真跑；②Track1 checker calibration/answer-sheet/workorder/共用資源未備；③目前 closure T09 僅依賴 T02，沒有 E1 前置任務／資源優先序節點；④不得用本地模擬或 `NOT_RUN` 當出口。
- **補救**：先由 main 釘版真實 E1 workorder／protocol 與必要前置（fresh answer-sheet 校準、封存 key、共用資源優先序）；若資源排不到，記錄 queue/recheck 並行做其他 T；不得 idle 等。待資源可得就真跑 12 組（先 6 對再 12 對的規則若 protocol 要求）＋4 drills；記錄真實 workorder id、模型／route、前後 readback、用量／成本、owner touches、stop-loss、receipt completeness；任何結果（PASS/FAIL/UNKNOWN）如實記錄，但「是否真跑完 12+4」本身必為 true。
- **Must-pass candidate**：`CMP-05` — 有真實 E1 執行 receipt：12/12 組、4/4 演練、workorder/route/model/時間/成本/readback/stop-loss 欄位可重算，全部非本地模擬、非 `NOT_RUN`；共用資源排程／重查日誌存在；`E1_PROMOTION_ELIGIBLE` 不得在未達 M30 門檻時被寫 true（不得把 existence proof 當 effect proof）。
- **狀態**：`BLOCKING_GAP_CONFIRMED`（v2 原 `typed_or_nonblocking` 允許 NOT_RUN，本次使用者已覆蓋為真跑必達；見 §6）。
- **條款錨點**：AMBP-E12-R031／R048、R062／R040（研究／實驗回饋）、AMBP-SUNF-R064（Holon 治理與獨立 review）、R060、R062；E1-M30 契約另見 `E1-ANSWER-SHEET-CONTRACT.json`（非 390 條直述）。

### 3.6 WS-06 Value-field、術語 39、V5.5 356/360（T05）

- **原始要求**：`(6) value-field 供件補齊、術語待審 39 清零或逐項裁定、V5.5 356/360 對帳；`
- **現況**：最終 v2 47 件 `value_field_guard.applicable=0/47`（R-T2V2-11）；additive 3 req＋3 AC、`enforce_value_field` gate／扣分／reviewer fail 與單元測試已存在，但無最終供件以 VF 為實際機制；47 件術語 8 aligned／39 `NEW_TERM_PENDING_REVIEW`；V5.5 `declared_label=360`、actual_table_rows=356（A1 increment 56＋V4 inherited 300），`declared_minus_actual=4`、unique surface terms=335；不得捏造缺列。
- **Gap**：①VF 供件實件為 0；②39 術語未逐項裁定；③V5.5 少 4 列仍未與來源方／權威版本對帳完成；④closure T05 exit condition 只寫 `VF-applicable>=1`，不足以定義「供件補齊」與「39 逐項裁定」的可驗收口徑。
- **補救**：對 final v3 供件全件保留 `value_field_guard`，以封存 source 逐字 span 尋找真 VF 機制，或在有明確裁定下用 additive 條款，不得硬塞被 audit-flag 的候選；明確決定「補齊」門檻（至少 1 件真 VF-applicable 還是所有適用件）。39 個 baseline pending 術語逐一列 status（aligned／approved／rejected／deferred with trigger），新 v3 新出現的 pending 也需處置，`unadjudicated=0`。V5.5 以 source hash 重算 360 vs 356、列出 56+300、unique 335、缺失 4 的來源段（若有）及處置；不捏造、不把 356 冒稱 360。
- **Must-pass candidate**：`CMP-06` — final v3 供件 VF guard 資料齊全且達釘版門檻（預設至少 1 件 source-grounded VF-applicable；全件欄位完整）；39/39 baseline 術語與 v3 新增 pending 無未裁定；V5.5 356/360 完整對帳 receipt（56+300=356、declared 360、差 4 的證據／處置）；哲學宗教權重 0。
- **狀態**：`BLOCKING_GAP_CONFIRMED_ALLOWED_ADJUDICATED_OUTCOME`（「清零」或「逐項裁定」二擇一，但不得留未裁定 pending；VF 門檻待主控釘版，見 §8）。
- **條款錨點**：AMBP-E12-R010／R011、R017、R058、R065、R075、R076；AMBP-SUNF-R061（權利／profile 邊界）。

### 3.7 WS-07 4 個 typed deferral（T05）

- **原始要求**：`(7) 4 deferral 能綁則綁、綁不到維持 typed 更新 trigger；`
- **現況**：P-B07／P-D09／P-D10／P-D11 為 typed deferral（edition／rights／span 缺；deadline 2027-01-15；R-T2V2-01；OH-05）；D2 NO_MAPPING 4/12；沒有逐格綁定嘗試紀錄。
- **Gap**：①四個 deferral 尚未逐格做 edition／rights／span 綁定嘗試；②trigger 仍是概括式，缺具體 owner／workorder；③若綁到需有 verified 供件與覆蓋／D2 更新，不能只改文字。
- **補救**：逐格搜尋並記錄：canonical edition、rights/license/ref、edition digest、逐字 source span、owner/workorder；若全部綁到，產生 v3 verified 供件並更新 11+1 覆蓋與 D2 mapping；若仍綁不到，保留 typed deferral，更新具體 trigger（缺哪個欄位、由誰解鎖）、owner、deadline、compensation，並明示不得 generation 或混算 denominator。P-B07 需對應 OH-05 解鎖條件。
- **Must-pass candidate**：`CMP-07` — 4/4 格各有 disposition；能綁者具 verified evidence 與覆蓋更新；不能綁者 `TYPED_DEFERRAL` 完整四欄（trigger/owner/deadline/compensation）且 `unprocessed=0`；D2 map 與 verified denominator 一致；不得捏造 edition/rights。
- **狀態**：`BLOCKING_GAP_CONFIRMED_ALLOWED_TYPED_OUTCOME`。
- **條款錨點**：AMBP-E12-R010／R017／R058／R075、AMBP-SUNF-R061；OH-05。

### 3.8 WS-08 Shadow 供件交付、回流接收、RCA 修補翻譯、誤擋邊界（T10）

- **原始要求**：`(8) shadow 供件交付：envelope 更新交付軌一、接收實驗回流、RCA 修補轉譯（上限 3 輪），誤擋判定不自跑自判；`
- **現況**：v2 只有 `fabric/FLYWHEEL-RETURN-INTERFACE.json`（定義 `E12_TRACK1_EXPERIMENT_REPORT/1`、`max_repair_rounds=3`、過驗 SUNF 升格欄位等）與 `fabric/TRACK3-INTERFACE.json`；`supply-v2/TRACK1-HANDOFF-ENVELOPE.json` 只綁 v2 47 件；HANDOFF 明記 `TRACK1_SHADOW_INTAKE_ONLY_NOT_MEASURED_BY_TRACK2`；已檢視之 v2 封存輸入中未見實際 Track1 回流報告、v3 envelope、receiver 或 SOP 實作。
- **Gap**：①未交付 v3 envelope；②未建可驗證的 backflow receiver；③未把「RCA 修補翻譯」落成可執行 SOP／狀態機（含 3 輪硬上限、未收斂處理）；④未明文寫死「誤擋判定屬軌一／獨立方，軌二不自跑、不自判、不自算 false-block rate」。
- **補救**：產生 v3 envelope（manifest sha、entry/item count、raw/effective_n、gate/spec hash、declared ceiling `DESIGN_ONLY`、shadow scope `TRACK1_ONLY`、`track2_shadow_measurement=NOT_RUN_BY_TRACK2`）；實作 backflow intake schema/validator（若 Track1 實報存在則 ingest／hash-bind；若不存在，只能以明確標示的非權威 contract fixture 做 parser 測試，不得假稱收到實報）；建立 repair translation SOP／log，每個 finding 最多 3 輪，每輪含 root cause、fixed artifact hash、full regression、fresh-context review；第 3 輪仍未收斂不得靜默替換或放行，保留 blocking 並進 RCA／重工；明文 false-block adjudication boundary 由軌一／independent 判。
- **Must-pass candidate**：`CMP-08` — `shadow/` 具 v3 envelope、receiver、repair SOP、false-block boundary 四件並綁新供應 manifest；receiver 有實際或明示 `NO_BACKFLOW_RECEIVED_YET` 的接收紀錄（不可假造）；SOP 的 `max_repair_rounds=3` 與四欄每輪可驗；envelope／boundary 全數標 `DESIGN_ONLY`／`TEST_ENV_ONLY`，且 `track2_shadow_measurement=NOT_RUN_BY_TRACK2`、`false_block_adjudication_authority=TRACK1_OR_INDEPENDENT`。
- **狀態**：`BLOCKING_GAP_CONFIRMED`（實際回流是否存在見 §8 Q-05；無論如何 receiver/SOP 與 truthful receipt 是 blocking）。
- **條款錨點**：AMBP-E12-R019／R053（HandoffEnvelope）、R020／R054（Effect 安全）、R040、R055（typed edge／stale）、R021；AMBP-SUNF-R055、R056、R058；邊界另見 v2 HANDOFF。

### 3.9 WS-09 S3 組裝準備包（T11）

- **原始要求**：`(9) S3 組裝準備包：組裝 manifest、接口清單、衝突/缺口清單、組裝驗收條款草案、dry-run 對帳標 DESIGN_ONLY，不產合併正本；`
- **現況**：v2 只有 `fabric/TRACK3-INTERFACE.json`（引用 Track3 baseline pack digest、16/16 resolved、5 個 T3-IF 接口）；沒有 S3 準備包五件，沒有組裝 manifest，也沒有 dry-run。
- **Gap**：①缺五件；②需明列與 AMBP/Track3/Track1/SUNF 的接口與版本 pin；③衝突／缺口需分級與處置；④驗收條款只能是 draft，不能變正式 qualification；⑤dry-run 必須證明不產合併正本／不執行組裝。
- **補救**：建 `s3-prep/ASSEMBLY-MANIFEST.json`、`INTERFACE-LIST.json`、`CONFLICT-GAP-LIST.json`、`ACCEPTANCE-CLAUSES-DRAFT.json`、`DRY-RUN-RECONCILIATION.json`；逐項綁 final supply-v3、shadow envelope、Track3 baseline hash、clause-library seal、AMBP 1.1 references；所有欄位明標 `DESIGN_ONLY`、`assembly_executed=false`、`merged_canonical_created=false`、`owner_acceptance=PENDING_OWNER`；dry-run 以 manifest/hash/接口一致性檢查與負例驗證，不產生完整 AMBP 正本。
- **Must-pass candidate**：`CMP-09` — 五件存在且互相 hash 綁定；`CONFLICT-GAP-LIST` 無未列衝突；`ACCEPTANCE-CLAUSES-DRAFT` 明示 draft/非官方；dry-run 通過並證實 `merged_canonical_created=false`；全部標 `DESIGN_ONLY`/`TEST_ENV_ONLY`；未組裝 AMBP、未做 SUNF 初步實作、未改軌一／軌三。
- **狀態**：`BLOCKING_GAP_CONFIRMED`。
- **條款錨點**：AMBP-E12-R002（主契約骨架）、R019／R053、R040、R055、R074、R034；AMBP-SUNF-R055／R058；Track3 interface 的 baseline 前置另見 `TRACK3-INTERFACE.json`。

### 3.10 WS-10 外部獨立審查、封存還原、HANDOFF（T13／T14／T15）

- **原始要求**：`(10) 外部獨立審查（異 session/第二席）blocking 清零、封存還原重跑、HANDOFF 更新給軌一與 S3。`
- **現況**：v2 `review/INDEPENDENT-REVIEW.json` verdict `ACCEPT`、blocking 0，但 provenance `SAME_SESSION_FRESH_CONTEXT_SUBAGENT`、`external_independent=false`（R-T2V2-12）；v2 對自己 1032 檔完成 seal／restore rerun／shared receipt append；本次 closure preflight 已重算 archive hash，但 closure 自己的新 manifest／seal／restore／HANDOFF 尚未完成。
- **Gap**：①沒有異 session／第二席外部獨立審查；②closure outputs 未封存／未做新的 restore rerun；③shared receipt 尚未 append closure 段；④未更新 HANDOFF 給軌一與 S3；⑤必須保留舊 review、舊 seal、舊 receipt，不可改寫。
- **補救**：由不同 session 或第二席 direct CLI（唯讀、無 maker reasoning、無 repair、無 terminal 權限）審 current closure subject（final v3 supply＋all gates＋shadow＋S3 package）；記 provenance／independence class（不可把 same-model bounded 假稱 cross-family external）；所有 blocking 修完重審到 0；舊 REJECT/舊 review 保留。建立 closure 新 seal manifest（排除 dynamic receipts）＋receipt；在 clean temp 還原後重跑 clique CLI/tests/verify；shared receipt 僅 append 本段並驗 prefix hash 不變；更新 HANDOFF-S2-S3 給軌一（v3 envelope/backflow/SOP）與 S3（組裝 manifest/interfaces/conflicts/acceptance draft/dry-run）並明示不組裝、不升格、owner pending。
- **Must-pass candidate**：`CMP-10` — 外部獨立 review receipt（異 session 或第二席，read-only，subject hash bound，blocking=0，舊結果保留）；closure manifest/seal/restore rerun 全 pass；shared receipt append-only prefix 不變；HANDOFF 更新且 entrypoint 可解析；所有 flags 正確；未對外發布。
- **狀態**：`BLOCKING_GAP_CONFIRMED`。
- **條款錨點**：AMBP-E12-R021、R034、R048、R074、R075、R053；AMBP-SUNF-R034、R057、R058、R062。

---

## 4. 漏項與弱點（相對 v2 GOAL／PLAN／HANDOFF／EXIT-GATE／MUST-PASS／條款庫）

| ID | 漏項／弱點 | 為何 v2 不足 | 本次補法 | 建議 must-pass |
|---|---|---|---|---|
| O-01 | 「殘餘列清」被 v2 當降標出口 | v2 `MUST-PASS.json` fail_policy 說 must-pass 未過可降標交付；本次使用者要求 blocking 未清零不得停 | closure control 明示新 fail policy；非授權 typed 例外外，UNVERIFIED／HOLD／residual 不得出口 | `MP-X03` |
| O-02 | `effective_n` 門檻 | v2 MP-05 接受 `UNKNOWN/downgraded`，MP-06 只記錄 effective_n 42；raw 與 effective_n 都可未達 74 | 把 `raw≥74` 且 `effective_n≥74` 同時列 blocking；以 final v3 重新聚類 | `CMP-01` |
| O-03 | 句式外殼殘餘 | v2 把 R-T2V2-13 當 residual，未列 must-pass | 非模板檢查＋外殼殘餘 0＋獨立語意審計 | `CMP-01` |
| O-04 | 第二席 clean pass／重抽 | v2 T14 只 `DONE_WITH_RESIDUAL`；舊樣本是 pre-trim、無 clean pass；R-T2V2-04 允許保留舊樣本不重抽 | final v3 新分層盲抽；失敗修補後重抽新樣本、舊結果保留；模型硬門 | `CMP-02` |
| O-05 | Hidden set schema 對齊與直跑 | v2 R-T2V2-10 只列補證，無 aligned hidden set 直跑 | 新 aligned set、先 seal、直接 GATE run、後揭曉、30/30 | `CMP-03` |
| O-06 | G4 逐機制第二席核定與雙升格排除 | v2 G4 只列 disposition、second seat/Owner pending；無逐機制核定，無明文 exclusion scope | 4/4 第二席逐機制 receipt；不足維持 DESIGN_ONLY；明列 dual-promotion exclusion | `CMP-04` |
| O-07 | E1 真跑及前置 | v2 MP typed_or_nonblocking 允許 E1 NOT_RUN；closure T09 未列 calibration/answer-sheet/workorder 前置 | 真 workorder＋12+4；資源優先序／重查，不得模擬；前置 dependencies 入 DAG | `CMP-05` |
| O-08 | VF 供件／術語 39／V5.5 | v2 接受 VF 0/47、39 pending、356/360 列 residual；closure T05 只 `VF-applicable>=1` | VF 供件補齊並釘版門檻；39 逐項裁定或清零；V5.5 356/360 完整對帳 | `CMP-06` |
| O-09 | 4 deferral 綁定嘗試 | v2 只保留 typed deferral，未留逐格綁定嘗試與具體 trigger | 4/4 嘗試；能綁轉 verified；不能綁 typed 更新 trigger/owner/deadline | `CMP-07` |
| O-10 | Shadow 實際交付／回流／SOP | v2 僅 interface，明確不跑 shadow、無 backflow、無 repair SOP | v3 envelope＋receiver＋3 輪 repair SOP＋false-block boundary | `CMP-08` |
| O-11 | S3 準備包 | v2 只有 Track3 interface，無 S3 五件 | 五件 `DESIGN_ONLY`、dry-run、不產合併正本 | `CMP-09` |
| O-12 | 外部獨立審查 | v2 只 same-session fresh-context，external=false | 異 session／第二席 readonly review，blocking 0，舊結果保留 | `CMP-10` |
| O-13 | R-T2V2-14 +1 接受器標籤 | 不在使用者 10 項摘要，但 v2 residual 指 `independent_of_maker/checker=true` 可能誤讀 | GATE v3 改 local_rule_acceptor 標籤並全量重跑 | `MP-X05` |
| O-14 | 166 AC／12 OPEN_HOLD 誠實口徑 | closure T12 有列，但用戶 10 項摘要未提；v2 只 35 條 local aggregate checks | 更新追蹤，保留 166 原始 NOT_RUN、35 local 口径、12/12 OPEN_HOLD；不得當產品驗收 | `MP-X04` |
| O-15 | 成本上限／無 LOOP 上限政策衝突 | v2 `COST-CEILING.json` 有 12000 WU 內部上限；本次要求不設 token／時間／工作單位額度，成本只記帳 | closure control 明示本次 supersede，只記帳，不改寫 v2 封存 bytes | `MP-X03` |
| O-16 | 共用收據帳 append-only／封存 | v2 MP-10 有做，但用戶 10 項未列；closure 自己的新封存不能沿用 v2 receipt | closure 新 manifest/seal/restore；shared receipt 只 append，前綴不變 | `CMP-10`／`MP-X01` |

---

## 5. 建議 consolidated MUST-PASS（供主控寫入 closure control；本檔未改 control）

| 建議 ID | 驗收條件（摘要） | 來源 |
|---|---|---|
| `MP-C01` | v3 供件 raw≥74 且 effective_n≥74；覆蓋空格 0；外殼殘餘 0；三軸逐件；mutation kill 1.0；shuffle reject 全數；+1 local-rule label 正確 | WS-01 |
| `MP-C02` | final v3 分層盲抽 real≥20 + known-bad 全對；模型 `deepseek-v4.1-flash` 硬門；clean pass；失敗重抽新樣本且舊結果保留 | WS-02 |
| `MP-C03` | aligned hidden set 先封存，直接 GATE 直跑後揭曉；expected=actual 全數（30/30 或更強）；無答案洩漏 | WS-03 |
| `MP-C04` | G4 4/4 機制第二席逐機制核定；不足維持 DESIGN_ONLY 且明文排除雙升格；`dual_promotion_allowed=false`；不降錨點標準 | WS-04 |
| `MP-C05` | E1 真跑 12 組＋4 演練（非模擬、非 NOT_RUN）；共用資源優先序／重查紀錄；workorder／model／cost／readback／stop-loss 完整 | WS-05 |
| `MP-C06` | VF 供件補齊（門檻釘版）；39 術語逐項裁定或清零；V5.5 356/360 對帳；不捏造缺列 | WS-06 |
| `MP-C07` | 4 deferral 逐格嘗試綁 edition/rights/span；綁到轉 verified；綁不到 typed 四欄更新；D2/denominator 一致 | WS-07 |
| `MP-C08` | shadow v3 envelope 交付；backflow receiver；repair translation SOP（3 輪上限）；誤擋由軌一／獨立判定，不得自跑自判 | WS-08 |
| `MP-C09` | S3 準備包 5 件齊──assembly manifest／interface list／conflict-gap list／acceptance clauses draft／dry-run；全 DESIGN_ONLY；不產合併正本 | WS-09 |
| `MP-C10` | 異 session／第二席外部獨立審查 blocking 0；closure seal／restore rerun；shared receipt append prefix 不變；HANDOFF 給軌一與 S3 | WS-10 |
| `MP-X01` | 開工與收尾封存 hash/tree 不變；只寫 closure；不改 archive/v1/v2/軌一/軌三/source/AES/憑證；secret scan clean | cross-cutting |
| `MP-X02` | 全體 claim ceiling／flags 正確；不組裝 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不發布、不花費、不碰憑證 | cross-cutting |
| `MP-X03` | 不以 UNVERIFIED／HOLD／residual 當出口；只有本次明示 typed outcome 可作為已裁定狀態；LOOP 無上限、無 token/時間/WU 上限，成本只記帳 | cross-cutting |
| `MP-X04` | 166 AC 追蹤更新、35 local scope 口徑不冒充產品驗收；12/12 OPEN_HOLD 維持 open | cross-cutting |
| `MP-X05` | GATE v3 版本號＋全量重跑；R-T2V2-14 +1 接受器改為 local_rule_acceptor，不再標 independent_of_maker/checker=true | cross-cutting |

> **注意**：`MP-C04` 之「無強錨維持 DESIGN_ONLY」與 `MP-C07` 之「綁不到維持 typed」是使用者明示的已裁定終局，不是用 residual ledger 逃出口；它們仍需 4/4 逐機制／逐格完整證據。`MP-C05` 停點要求的是 E1 **真跑完成**，不等於 E1 效果合格；E1 的效果指標須照 M30/protocol 如實記錄，未達不得寫 PASS 或 promotion。

---

## 6. 與 v2 規則的 scope override（只在新 session 生效，不回寫舊檔）

1. **降標出口取消**：v2 `MUST-PASS.json` fail_policy 允許 must-pass 未過只能降標交付；本次要求 blocking 未清零不得停，且 `UNVERIFIED/HOLD/殘餘列清` 不是合法出口。例外：使用者明示的 4 deferral typed 終局（已 4/4 disposition 後）與 G4 第二席核定後無強錨之 DESIGN_ONLY＋排除雙升格、術語逐項裁定；這三者是「有證據的指定狀態」，不是一般 residual 豁免。
2. **有效樣本門檻硬化**：v2 MP-05／GOAL 允許 effective_n 42 仍未達 74 以 UNKNOWN/降標交付；本次要求 `effective_n≥74`（raw 也要≥74）。
3. **第二席抽查硬化**：v2 T14 接受 `DONE_WITH_RESIDUAL` 與同封存 pre-trim 樣本不重抽；本次要求 final v3 新樣本 clean pass，失敗 RCA 後重抽新樣本，舊結果保留。
4. **Hidden set 直跑**：v2 R-T2V2-10 只列比較限制；本次要求 schema 對齊、封存、直接 GATE 直跑後揭曉。
5. **G4/E1 硬化**：v2 MP-07 只 disposition、typed_or_nonblocking 允許 E1 NOT_RUN；本次 G4 需 4/4 第二席逐機制核定（無強錨可 DESIGN_ONLY），E1 需 12+4 真跑，不得同以 v2 的 pending／NOT_RUN 收尾。
6. **外部獨立審查硬化**：v2 MP-09 接受 same-session fresh-context subagent（R-T2V2-12）；本次要求異 session／第二席、external independent provenance；不得把同 session 子代理當外部認證。
7. **成本／LOOP 政策覆蓋**：v2 `COST-CEILING.json` 的 12000 WU 上限與 token/time 記帳口徑，本次改為「無 LOOP 輪次上限、不設 token/時間/工作單位額度，成本只記帳」；不改寫 v2 封存 bytes，只在 closure control 新凍結。
8. **shadow 邊界不變但交付升級**：v2 只介面、不跑 shadow；本次仍不跑 shadow 量測／判定（軌一／獨立方才是判者），但要交付 v3 envelope、backflow receiver、RCA 修補轉譯 SOP 與誤擋邊界。

---

## 7. 現行 closure PLAN 的具體補強點（T02–T15）

| 現行 task | 已有方向 | 需要補強的 blocking 口徑 |
|---|---|---|
| T02 | GATE v3、非模板檢查、+1 label、三軸回歸 | 明列 GATE 版本遞增後**全部** final 集／known-bad／mutation／shuffle 重跑；+1 `independent_of_maker/checker` 改為 false/local_rule_acceptor；外殼 detector 可重算 |
| T03 | 解碼器 v3、27 FLAG 修復/重產 | 逐件記錄 27 FLAG 的原 audit reason → 修補或被新真件取代；不得只改模板文字；需 fresh-context semantic audit；外殼殘餘=0 |
| T04 | v3 供件、mutation/shuffle/diversity、effective_n≥74 | exit 同時要求 raw≥74 與 effective_n≥74、覆蓋空格 0、三軸 100%、+1 label、v2 bytes 不變；effective_n 演算法、threshold sensitivity、cluster map 可獨立重算 |
| T05 | VF／術語／V5.5／4 deferral | 固定 VF「補齊」門檻；39 baseline 逐項裁定表（含新 v3 terms）；V5.5 356/360 對帳 receipt；4 deferral 逐格綁定嘗試與 typed 四欄更新 |
| T06 | 第二席分層盲抽 n≥20 + known-bad，模型硬門 | 明定 clean pass = real 20/20 expected PASS + bad 全 expected REJECT + model 全 gate PASS；失敗後新 sample（新 seal、新 id），舊 sample/結果保留；不得沿用 v2 pre-trim sample |
| T07 | Hidden set schema 對齊、封存、直跑、揭曉 | 規定 label-free 題目直接進 final GATE CLI/adapter；key 不在 gate input；揭曉後比對 expected=actual；舊 hidden set 原樣保存；不自行改寫 expected 湊 30/30 |
| T08 | G4 四機制第二席核定、DESIGN_ONLY 邊界 | 加 4/4 逐機制 receipt schema（anchor id、source hash、日期窗、countercheck、verdict、reason）；加 `dual_promotion_excluded_mechanisms`；Owner countersign 仍 pending；不得把 T2 vendor-only 直接當強錨 |
| T09 | E1 真跑 12+4（共用資源優先序、不得模擬） | 增加 E1 前置 dependency：Track1 checker/answer-sheet 校準、真 workorder、共用資源 queue；等待期並行其他 T + recheck log；exit 要求 12/12＋4/4 真跑 receipt，而不是只寫 result 檔案 |
| T10 | Shadow v3 envelope／回流／SOP／3 輪／不自判 | 明確 receiver 接受 `E12_TRACK1_EXPERIMENT_REPORT/1` 且驗 manifest hash；若實報不存在，只能明標 `NO_BACKFLOW_RECEIVED_YET`＋非權威 fixture 單測，不得假稱接收；3 輪未收斂的 blocking 處理寫入 SOP |
| T11 | S3 準備包五件、DESIGN_ONLY、不產正本 | dry-run 必須斷言 `merged_canonical_created=false`、`assembly_executed=false`、`owner_acceptance=PENDING_OWNER`；五件互相 hash 綁定；不得改軌三 baseline 或 Full AMBP |
| T12 | 166 AC／OPEN_HOLD | 明確 166 原始 NOT_RUN 保留、35 條只是 Track2 local aggregate scope、12 holds open；不得用 closure PASS 取代產品 qualification |
| T13 | 外部獨立審查、RCA／修補／回歸 | 加 `reviewer_session_id != maker_session_id`、read-only/no-repair/no-terminal、maker reasoning 未提供、subject digest 綁定、舊 review 保留；blocking 0 是必要條件，不能靠寫 residual 結案 |
| T14 | 全量測試、manifest 封存、還原重跑、shared receipt append | 必須對 closure 自己的 outputs 做 manifest/seal/restore，而非只引用 v2 1032 檔封存；restore temp 驗 hash 後重跑 CLI/tests；shared receipt prefix hash 不變 |
| T15 | 殘餘、成本、EXIT-GATE、HANDOFF、停點 | 加 closure 新 EXIT-GATE 必須 0 blocking；HANDOFF 分軌一與 S3 入口；cost ledger 記錄本段 tokens/time/WU/second-seat cost，不設 cap；停點明列未授權的 assembly/promotion/initial implementation |

---

## 8. 需要主控釘版或裁定的澄清（不阻擋開工；不要用猜測填門檻）

| ID | 問題 | 建議釘版 |
|---|---|---|
| Q-01 | 「value-field 供件補齊」的驗收門檻是「至少 1 件 VF-applicable 且自足」還是「所有最終供件都須 applicable」？現行 closure T05 exit 只寫 `VF-applicable>=1` | 建議：**所有最終供件皆保留完整 `value_field_guard` 結構；至少 1 件以封存 source 逐字支持的 VF-applicable 實件**；若主控要更嚴，於 T05 開工前改成明確數字，不得後設降門檻。不得將被 audit-FLAG 的候選硬塞回供件。 |
| Q-02 | E1 的「12 組＋4 演練」與 E1 answer-sheet contract 的 90-case / 74 clean+16 defect / M30 30-day trial / A-B blind evaluation / independent calibrated checker 的關係 | 建議：開工前凍結**本次採用的 E1 protocol 與真 workorder**；12 組與 4 演練必須是真實 E1/工作單執行，若 M30 要求 fresh calibration/answer-sheet，先做前置；不得把 v1 本地模擬或 v2 NOT_RUN 當真跑。 |
| Q-03 | G4「第二席核定」是否已足以改 anchor status，或仍需 Owner countersign 才能做後續 promotion | 建議：本次**只要求第二席逐機制核定**；即使通過仍 `claim_ceiling=DESIGN_ONLY`、`dual_promotion_allowed=false`、Owner countersign 仍 pending；本次不做雙升格。 |
| Q-04 | Hidden set 是否沿用舊 30 案（24 bad＋6 positive）做 schema 升級，或必須重建新 30 案 | 建議：可沿用來源案例但必須產生**新的 aligned hidden set 與新 seal**；保留舊檔不變；composition 至少維持 24 bad＋6 positive（或更強），先 seal 再 direct run；不得重用舊已揭曉 key 影響新分數。 |
| Q-05 | Track1 回流報告目前是否存在／何時可得；若不存在，WS-08 能否以「receiver 就緒＋`NO_BACKFLOW_RECEIVED_YET`」結案 | 建議：先建 receiver/SOP 並標真狀態；若有實報則 ingest。使用者要求「接收實驗回流」，若主控認為必須有實際 report 才能過，應把「取得並 ingest 至少一份經驗證的 Track1 實驗報告」列 blocking；不可拿自造 fixture 冒充。 |
| Q-06 | `DONE_WITH_DECLARED_TYPED_LIMIT` 與「殘餘不是出口」的關係 | 建議：只有本次明示的 (a) 4 deferral 綁不到之 typed deferral、(b) G4 第二席核定後無強錨之 DESIGN_ONLY 且排除雙升格、(c) 術語逐項裁定之 deferred disposition 可以使用；其他任何 UNVERIFIED/HOLD/residual 均不得作為出口。 |
| Q-07 | Shadow 修補 3 輪上限屆滿仍未收斂時的處理 | 建議：不得第 4 輪偷跑、不得默默換件；保留 finding 為 blocking，進 RCA／重做 GATE/供件，直到符合或列為需 Owner 裁決的意圖矛盾；不可用 residual 結案。 |
| Q-08 | 成本上限與 v2 12000 WU 的衝突 | 建議：本次 closure control 明示 v2 12000 WU 上限不再適用（只為歷史封存），本段無 token/time/WU 上限，成本只記帳；不回寫 v2 COST-CEILING bytes。 |

---

## 9. 條款庫／AMBP 藍圖對接與限制

- **封存條款庫**：`CLAUSE_LIBRARY.json` 的 390 條＝166 requirements＋166 acceptance_cases＋46 work_packages＋12 open_holds；本對帳只讀，不改寫任何條款，也不把 Track2 operational gates 混入封存條款集。  
- **沒有明文條款的本次 gating 名稱**：對 390 條標題做關鍵詞掃描，`shadow`、`second seat`、`第二席`、`G4`、`V5.5`、`deferral`、`S3`、`assembly`、`hidden set`、`effective_n`、`shuffle`、`術語`、`外部獨立` 等均無直接條款。這些是 **Track2 closure 本地 must-pass**，需在 `track2-closure-2026-12-29/control/` 新檔中釘版；不得改寫封存條款庫來遷就。  
- **可用的上位條款錨點**（非取代本地 must-pass）：
  - 來源與 rights：`AMBP-E12-R010`、`R011`、`R017`、`R058`、`AMBP-SUNF-R061`。
  - 獨立保證與反自審：`AMBP-E12-R021`、`AMBP-SUNF-R034`、`R057`。
  - 變異／重算／拒 stale：`AMBP-E12-R047`、`R074`、`R045`。
  - handoff／contract／typed edge：`AMBP-E12-R019`、`R053`、`R055`、`AMBP-SUNF-R055`、`R058`。
  - claim ceiling／正式升格限制：`AMBP-E12-R034`、`R048`、`R075`、`AMBP-SUNF-R060`、`R062`。
  - Evaluation／Holon：`AMBP-E12-R031`、`R048`、`AMBP-SUNF-R060`、`R064`。
- **12 OPEN_HOLD**：`global-integration-audit-2026-12-25/deliverables/remediation/OPEN_HOLD_REGISTER.json` 的 OH-01..OH-12 全部保留；與本次直接相關：OH-05（rights/11+1 roster/4 deferral）、OH-07（HQMCF/G4/IR4）、OH-08（A0–A4/B0–B4）、OH-09（AAT-07/08）、OH-10（tools/TRC）、OH-11（signatures/trust anchor）、OH-12（external drift/snapshot）。不得在 closure 假關閉。

---

## 10. 建議出口／非出口（給 main 更新 EXIT-GATE 時使用）

### 10.1 合法出口必要條件

1. `MP-C01`–`MP-C10` 全部 PASS（其中 `MP-C04` 若無強錨則必須先有 4/4 第二席 NO_STRONG_ANCHOR/DESIGN_ONLY 核定；`MP-C07` 若綁不到必須先有 4/4 typed 四欄更新）。  
2. `MP-X01`–`MP-X05` 全部 PASS；`blocking_findings=[]`；外部獨立 review 由異 session／第二席執行且 provenance 誠實（`external_independent=true` 僅當審查者確實外部獨立；second-seat 僅標實際 independence class，不假稱 cross-family）；`restore_rerun.ok=true`；`HANDOFF-S2-S3` 已更新。  
3. `owner_acceptance=PENDING_OWNER`、`claim_ceiling=TEST_ENV_ONLY`、supply/S3/ shadow declared ceiling `DESIGN_ONLY`、`formal_qualification=false`、`production_release=false`、`host_authenticity_verified=false`。  
4. `ledger/COST-LEDGER.json` 有本段 tokens/time/WU/second-seat invocations/reported cost；無 cap、無外購、無發布、無憑證。  
5. 封存 archive、v1/v2 supply、source、軌一/軌三本體均未被寫入；closure manifest 與 restore receipt 完備；shared receipt 只 append。

### 10.2 不是合法出口

- `UNVERIFIED`、`HOLD`、`PENDING`、`NOT_RUN`、`UNKNOWN`、`BLOCKED`（除 Q-06 指定的已裁定 typed outcome）單獨列在 residual ledger 後就停。  
- second-seat 仍有 missed bad／false reject 或模型不吻合，卻降標收尾。  
- hidden set 沒有直跑或 schema mismatch 仍宣稱 30/30。  
- G4 未經第二席逐機制核定，或未明列雙升格排除。  
- E1 以本地模擬、否認/略過真跑、或以 `NOT_RUN` 直接結案。  
- 47 件 raw 仍少於 74、effective_n 仍少於 74、句式外殼未清。  
- 術語仍有未裁定 pending、V5.5 缺口未對帳、VF 仍 0 且未凍結門檻。  
- shadow 只有 interface、沒有 v3 envelope／receiver／SOP／邊界。  
- S3 五件未齊、或任何合併正本／SUNF 初步實作被產出。  
- 外部 review 仍是同 session 子代理、或 blocking >0 卻寫 residual。  
- 未封存、未做 restore rerun、未 append 收據、未更新 HANDOFF。

---

## 11. 交付與後續

本檔及 `SCOPE-RECONCILIATION.json` 是本 scope-lane 的唯一產出。主控應在 `track2-closure-2026-12-29/control/` 據此釘版 closure-specific MUST-PASS／cost policy／E1 prerequisite DAG，並依 §7 補強 T02–T15；在那之前，本檔只代表範圍對帳，不代表任何 must-pass 已完成。
