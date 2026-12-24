# TASKS｜SUNF-VNMCE V2.0-HMGF 整合藍圖

| ID | Lane | Depends | Status | Evidence |
|---|---|---|---|---|
| S00 | main-control | — | DONE | `control/`, `assurance/toolchain/` |
| S01 | main-inventory | S00 | DONE | `research/source-manifest.json`, `research/session-inventory.json`, `research/inheritance-ledger.json` |
| S02A | subagent-sunf-upper | S00 | DONE | `research/lanes/sunf_upper/REPORT.md`, `result.json` |
| S02B | subagent-e12-engineering | S00 | DONE | `research/lanes/e12_engineering/REPORT.md`, `result.json` |
| S02C | subagent-lower-profiles | S00 | DONE | `research/lanes/lower_profiles/REPORT.md`, `result.json` |
| S02D | subagent-assurance-redteam | S00 | DONE | `research/lanes/assurance_redteam/REPORT.md`, `result.json` |
| S03 | main-jit-research | S01,S02A–D | DONE | `research/jit-state.json` COMPLETE；O4 gap→O1b/O3b→O6 triggered；`research/report-audit.json` ok |
| S04 | main-blueprint | S03 | DONE | `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md`（16 章） |
| S05 | main-contracts | S04 | DONE | `deliverables/contracts/` schema v1.2 + examples；`bundle/` 六成員 strict bundle |
| S06 | main-harness | S04,S05 | DONE | `harness/`、`evidence/unit-tests.txt`（60 tests OK）、`assurance/sunf-verify.json` ok |
| S07 | fresh-reviewer | S04,S06 | DONE | v1 REJECT→repairs→v2 REJECT(hash)→repair→`assurance/fresh-review-v3.md` `ACCEPT_WITH_LIMITATIONS` |
| S08 | main-publish | S07 | DONE | 公開 GitHub repo `shw097-team/E12-SUNF-VNMCE`；remote readback 見 `assurance/github/` |
