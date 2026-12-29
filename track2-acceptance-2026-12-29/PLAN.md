# PLAN — 收尾定案（2026-12-29）

1. **A00（main）**：建接受層 scaffold（Goal/Plan/TASKS/TASK LIST/DAG/JIT/Must-pass/Cost 上限），釘版 closure 現況（manifest sha/tree/檔案數/狀態行）與 Owner 接受日期。
2. **A01（main）**：產 `OWNER-ACCEPTANCE-RECEIPT.json`、`ACCEPTANCE-ADDENDUM.md`；核對原 closure 封存清單與檔案未變。
3. **A02（main + status-sync）**：產 `status-sync/` 副本：HANDOFF-S2-S3.md、CLOSEOUT.md、EXIT-GATE.json/.md、README.md 只改狀態行；原封存本體不動；`STATUS-SYNC.json` 記錄前後 sha 與替換。
4. **A03（scan-lane subagent，與 A02 並行）**：對即將上推的全部內容（track2-full、closure、acceptance、README）做全量 secret scan、檔名/容量/商業原文邊界檢查，落盤 `scan/PRE-PUSH-SECRET-SCAN.json` 與 `scan/PUSH-CONTENT-BOUNDARY.json`。
5. **A04（audit-lane subagent，與 A02/A03 並行）**：獨立讀取稽核接受層是否維持 typed 限制與原始封存不變，落盤 `review/ACCEPTANCE-INDEPENDENT-CHECK.md` 與 JSON。
6. **A05（main）**：建乾淨 staging、root README、`PUSH-MANIFEST.json`（本步不 push）。
7. **A03F（scan-lane，修訂 AIC-02）**：最終 pre-push 掃描閘，對 staging 全部 payload（含 root README 與 `PUSH-MANIFEST.json`）全量 secret scan，綁定 payload_file_count / repo_tracked_file_count / manifest_sha256 / tree_sha256；掃描集合須等於推送集合且 0 secret。此閘通過前不得 push。
8. **A05P（main）**：建 GitHub repo `E12-SUNF-VNMCE`（不存在則建立公開 repo；存在則核對 public 與內容）＋ commit／push；根 README 明標 TEST_ENV_ONLY/DESIGN_ONLY/Owner accepted/typed limits。
9. **A06（main）**：遠端公開 clone 讀回核對檔案數、payload manifest digest、README 狀態行與指定交付物存在；落盤 `PUSH-READBACK-RECEIPT.json`。
10. **A07（main）**：更新 TASKS/JIT/cost，最終 must-pass、封存增補 receipt 與停點；全達即停。

LOOP：無輪次上限；若 scan、push 或 readback 未收斂，執行 RCA→修補→回歸→再試。成本只記帳，不設 token/時間/成本上限。
