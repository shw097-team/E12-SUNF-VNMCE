# PLAN｜AMBP 全量編譯、檢測、修補、回歸與驗收

**Goal**：G-E12-SUNF-AMBP-FULL-20261226｜**Plan**：P-AMBP-FULL-COMPILATION-R1｜**Loop**：JIT orchestration × HARNESS × LOOP × dynamic DAG

| Task | 內容 | 狀態 | 證據 |
|---|---|---|---|
| A01 | Goal/Plan/TASKS/session 建立 | DONE | GOAL.md、PLAN.md、TASKS.md、control/* |
| A02 | 新版工具鏈掛載/回讀 | DONE | assurance/toolchain/* |
| A03 | 讀 HANDOFF、v4/v2、annex、CANONICAL PLAN、holds/gaps/tools | DONE | sources/ambp_source_manifest.json、evidence/agent-lanes/* |
| A04 | 建立兩份全量 AMBP 主文與 requirements/acceptance | DONE | deliverables/*AMBP*.md、*REQUIREMENTS*.json、*ACCEPTANCE*.json |
| A05 | 建立 P0–P7 施工階段、24/20 WPs、DAG、write_scope、rollback | DONE | deliverables/*WORK_PACKAGES*.json、bundle/*/dag.tsv |
| A06 | 全量工具 167 具名防降級、holds 12、gaps 98、traceability 16/24/12、20 ADR | DONE | deliverables/AMBP_* |
| A07 | Blueprint Compiler 0.6.0 編譯兩組六成員 bundle 與 official cmp receipt | DONE | bundle/*、evidence/compiler* |
| A08 | 實作 gate、90 unit tests、86 destructive negative mutations | DONE | harness/*、evidence/unit-tests.txt、assurance/redteam-negative-runner.json |
| A09 | CKRS brief/JIT/report strict audit 與 manifest | DONE | research/* |
| A10 | Secret scan、來源反向、漂移/來源 hash 重算、工具鏈 receipts | DONE | assurance/secret-scan.json、sources/*、assurance/toolchain/* |
| A11 | 完整自審、v1 REJECT 3 blocking 修補與回歸 | DONE | deliverables/AMBP_SELF_AUDIT.md、control/REPAIR_LEDGER.json、deliverables/AMBP_INDEPENDENT_REVIEW_v1.md |
| A12 | Fresh-context independent review v2：ACCEPT 0 blocking | DONE | deliverables/AMBP_INDEPENDENT_REVIEW.md、assurance/independent-review-receipt.json |
| A13 | Final AMBP verify、JIT COMPLETE、CKRS manifest verify | DONE | assurance/ambp-verify.json、research/jit-state.json、research/delivery-manifest.json |
| A14 | 更新 README/GOAL/PLAN/TASKS/root manifests、Git push/readback、closeout/handoff | DONE | MANIFEST.json、assurance/github/*、CLOSEOUT.md、HANDOFF.md |
