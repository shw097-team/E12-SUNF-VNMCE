# PLAN｜E12 & SUNF-VNMCE Master Research

> Machine canonical: `control/P1_EXECPLAN.json`, append-only `control/PLAN_REVISION_R1.json` → `PLAN_REVISION_R2.json`; CKRS dynamic DAG: `research/jit-state.json`.

## Phase A — O0/PLAN/TASKS（DONE）

- T01：掛載 AES 1.0.0 r14＋AES-CKRS 0.7.0，doctor、GoalCard、GoalBinding、LaneMatrix、M2 activation、source inventory。

## Phase B — 三 lane 並行研究（DONE）

- T02 lane-primary：SUNF V2.0-HMGF 討論、E12-CRE×E12-KAF 討論、v2-upgraded CANONICAL PLAN。
- T03 lane-blueprints：R3/R4/R5 及全部 29 檔（全域藍圖、字典、道德經、十冊教程）。
- T04 lane-legacy：HQMCF／HY-LTK／closeout 全部 34 檔。

## Phase C — 動態 gap closure（DONE）

- O4 真實 gap：65 physical/64 unique、legacy 測試分母、AIF 上位狀態。
- AES PlanRevision R2 新增 T09；T05 加依賴 T09；舊 activation stale；R2 activation M2。
- O1b/O3b：定向回讀 → `research/lane_blueprints/gap-closure.md`；O4 重檢 DONE。

## Phase D — 綜合、交付與保證（DONE；27/27 local harness PASS）

- T05：`research/research-report.md` 13 維度 + 65 file coverage + strict audit PASS。
- T06：`deliverables/00–11` + machine-readable contracts。
- T07：CKRS manifest、harness、fresh reviewer、secret-scan、AES/CKRS 收據。
- T08：goal completion、commit/tag、public GitHub push、remote readback（**DONE：已推送至原 `shw097-team/E12-SUNF-VNMCE` main 的 `master-research-2026-12-24/`，不覆寫原有內容；API readback confirmed**）。

## Stop / Claim Conditions

- 必須以 `research/jit-state.json` COMPLETE、`research/report-audit.json` ok=true、`assurance/final-verification.json` harness PASS、`assurance/fresh-review.md` 無 blocking、GitHub remote readback commit 一致為完成。
- 任何一項不成立，不得宣稱完成。
