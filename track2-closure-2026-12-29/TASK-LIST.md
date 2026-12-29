# TASK LIST — E12 軌二 closure（2026-12-29）

狀態：`ALL_TASKS_DONE`｜must-pass `33/33`｜claim_ceiling `TEST_ENV_ONLY`｜declared `DESIGN_ONLY`｜owner_acceptance `PENDING_OWNER`

| id | phase | title | lane | status | exit condition |
|---|---|---|---|---|---|
| `T00` | P0 | 建 Goal/Plan/TASKS/TASK LIST/must-pass/DAG/cost；唯讀核實第一程封存雜湊 | main | `DONE` | 1032/1032 檔 bytes/sha256/tree 相符；未寫回第一程 |
| `T01` | P0 | 釘版 source/AES/工具鏈；範圍對帳（總規劃/藍圖/條款庫/HANDOFF 逐項核漏） | main+scope-lane | `DONE` | 所有本次工作項有 must-pass；漏項已補 |
| `T02` | P1 | GATE v3.1：非模板檢查、+1 local rule acceptor、Track3 loser ban 與三重疊合 | main+gate-lane | `DONE` | 核心三判準+trip axes+plus1 可重算；known-bad 100% 被拒；+1 標 local rule acceptor |
| `T03` | P1 | 解碼器 v3：逐件 quote-grounded 非樣板文字；修復/重產 27 audit-FLAG 或新產真件 | main+decoder-lane | `DONE` | audit-PASS 116、預檢排除 1；最終 115 件；外殼殘餘 0；每件有 quote fragments |
| `T04` | P1 | 生產 v3 供件；mutation/shuffle/diversity；effective_n>=74 | main+supply-lane | `DONE` | raw=115, effective_n=83>=74, kill=2760/2760, shuffle all rejected, 覆蓋空格 0 |
| `T05` | P1 | Value-field 供件；術語逐項裁定；V5.5 356/360；4 deferral typed 更新 | main+lexicon-lane | `DONE` | VF-applicable=4 all guards pass；prior 39 adjudicated, pending 0；356/360 delta 4；4/4 deferral dispositioned |
| `T06` | P2 | 第二席分層盲抽 n>=20 real + known-bad，模型硬門 deepseek-v4.1-flash，clean pass | seat2 | `DONE` | real 20/20 PASS + bad 12/12 REJECT + model gate PASS；clean_pass=true；失敗連線嘗試保留 |
| `T07` | P2 | Hidden set schema 對齊、封存、直跑、揭曉計分 | main+checker-lane | `DONE` | 30/30 正確；封存先於 gate run；答案未傳入 GATE；舊 hidden set 保留 |
| `T08` | P2 | G4 四機制第二席逐項核定；不足維持 DESIGN_ONLY 並排除雙升格 | seat2+research-lane | `DONE` | 4/4 逐機制核定；3 NO_STRONG_ANCHOR + 1 STRONG_ANCHOR_REFERENCE_ONLY；dual_promotion_allowed=false；Owner countersign pending |
| `T09` | P3 | E1 HOLON 真跑 12 組+4 演練（共用資源優先序；不得模擬） | main+holon-lane | `DONE` | 12 組真執行、4 演練真執行；資源排程/重查有紀錄；local_simulation_used=false；E1_PROMOTION_ELIGIBLE=false |
| `T10` | P4 | Shadow 供件交付、回流接收、RCA 修補翻譯上限3輪、誤擋不自判 | main+shadow-lane | `DONE` | envelope 綁新 manifest；接收器/上限/邊界完整；backflow 0 如實；不自跑 shadow、不自判誤擋 |
| `T11` | P4 | S3 組裝準備包（manifest/接口/衝突缺口/驗收草案/dry-run） | main+s3-lane | `DONE` | 5 件齊；全標 DESIGN_ONLY；無合併正本；assembly_executed=false；dry-run 全過 |
| `T12` | P5 | 166 AC 追蹤更新、適用分母、12 OPEN_HOLD 保留 | main+acceptance-lane | `DONE` | 166 基線 NOT_RUN 保留；35 條 Track2-scoped 全 PASS 分開列；12/12 hold 仍 open |
| `T13` | P5 | 外部獨立審查（異 session/第二席）＋ finding RCA/修補/回歸 | independent-reviewer | `DONE` | blocking=0；verdict=ACCEPT；same-model bounded provenance 明標；或修正後重審 blocking=0 |
| `T14` | P5 | 全量測試、manifest 封存、暫存還原重跑、共用收據帳 append | main | `DONE` | 還原副本全綠、原封存未變、共用帳 prefix 不變 |
| `T15` | P5 | 殘餘、成本、EXIT-GATE、CLOSEOUT、HANDOFF S2/S3、停點 | main | `DONE` | must-pass 全 PASS；宣稱上限與停點明確 |
| `T16` | P6 | KAF 外部參照層：Track3 baseline-v1.1 釘版登記（306 收養/21 衝突/pack/接受收據；只引用不混編） | main+track3-lane | `DONE` | pack/manifest/interface/acceptance digest 相符；reference_only/not_mixed 皆 true |
| `T17` | P6 | TRACK3-INTERFACE v1→v1.1：21 衝突、digest 全換、adoption_rule、provenance-only 172411 禁用規格、前後對照 | main+track3-lane | `DONE` | before/after 完整；21/21 RESOLVED；adoption_rule 與 provenance 禁令明文 |
| `T18` | P6 | 敗者詞負測 oracle：21 衝突 losers + 24 SUPERSEDED_BY；敗者注入必攔、勝者對照必過，入 mutation/neg report | main+gate-lane | `DONE` | 所有 loser 注入 KAF_LOSER_TERM_REJECT（36/36）；winner control 21/21 PASS；已嵌入 MUTATION-REPORT |
| `T19` | P6 | 供件 concept_id 清單＋subject_digest 對位 v1.1 306 收養；第三疊合軸證據改引 v1.1 | main+supply-lane | `DONE` | 每件 concept_ids/subject_digest 可重算；29 MATCHED + 86 NO_CONCEPT_MATCH 不硬湊；第三軸引 v1.1 |
| `T20` | P6 | 基線改版 delta 重驗觸發入 HANDOFF/fabric trigger | main+handoff-lane | `DONE` | digest 變動觸發與受影響供件/GATE/接口重驗流程明文 |

## 動態 DAG / JIT

- `control/DAG.tsv`：硬/軟依賴；`control/JIT_STATE.json`：JIT 觸發與收尾狀態。
- 共用資源排程：E1 native subagents 初始 6 請求僅 1 接受、5 因 thread limit 排隊；未閒等，期間繼續供件/GATE/Track3，之後重查完成。
- 無 LOOP 輪次上限；無 token/時間/工作單位/成本上限；成本只記帳。
