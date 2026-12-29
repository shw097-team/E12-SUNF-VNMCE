# TASK LIST — 軌二 closure 收尾定案（2026-12-29）

| id | phase | 工作 | lane | 狀態 | 出口 |
|---|---|---|---|---|---|
| A00 | P0 | 建接受層 scaffold、釘版 closure 現況 | main | IN_PROGRESS | scaffold 齊、closure manifest/tree 已引用 |
| A01 | P0 | Owner 接受入帳與封存增補 | main | PLANNED | `owner_acceptance=ACCEPTED_2026-12-29`；原封存未變 |
| A02 | P0 | HANDOFF/CLOSEOUT/EXIT-GATE/README 狀態行同步副本 | main | PLANNED | 狀態行 accepted；typed 限制/上限不變 |
| A03 | P1 | 全量 pre-push secret scan 與內容邊界 | scan-lane | PLANNED | 0 secret；憑證/原文不入 push |
| A04 | P1 | 獨立讀取稽核接受層與封存不變 | audit-lane | PLANNED | 一致且無越權宣稱 |
| A05 | P2 | 建 staging + root README + PUSH-MANIFEST（不 push） | main | PLANNED | payload 釘版 |
| A03F | P1 | 最終 pre-push 掃描閘（scan staging 全部 payload，綁定 count/manifest/tree） | scan-lane | PLANNED | 掃描集合=推送集合、0 secret、digest 一致 |
| A05P | P2 | 公開 repo 建立／核對與 push | main | PLANNED | push 成功、public |
| A06 | P2 | 遠端公開 clone 讀回核對三項 + 指定交付物 | main | PLANNED | readback_ok=true |
| A07 | P2 | 收尾、成本記帳、封存增補、停點 | main | PLANNED | 全達即停 |

## 協作

- 原生多子代理：`scan-lane`（掃描/邊界，寫 `scan/`）與 `audit-lane`（獨立稽核，寫 `review/`）並行；main 負責接受入帳、狀態同步、憑證上推與讀回。
- JIT / 動態 DAG：見 `control/DAG.tsv`、`control/JIT_STATE.json`。
- 無 LOOP 輪次上限；無 token/時間/成本額度，成本只記帳。
