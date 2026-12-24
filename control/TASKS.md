# TASKS｜SUNF-VNMCE V2.0-HMGF 藍圖 v3

| ID | Lane | Depends | Status | Evidence |
|---|---|---|---|---|
| V3-00 | main-control | — | DONE | control/, assurance/toolchain/ |
| V3-01 | main-inventory | V3-00 | DONE | research/source-manifest.json, research/session-inventory.json, research/inheritance-ledger.json |
| V3-02A | subagent-aes-equivalence | V3-00 | DONE | research/lanes/aes_equivalence/REPORT.md |
| V3-02B | subagent-ontology-lineage | V3-00 | DONE | research/lanes/ontology_lineage/REPORT.md |
| V3-02C | subagent-upper-contracts | V3-00 | DONE | research/lanes/upper_contracts/REPORT.md |
| V3-02D | subagent-redteam-antianchoring | V3-00 | DONE | research/lanes/redteam_antianchoring/REPORT.md |
| V3-03 | main-jit-research | V3-01,V3-02A,V3-02B,V3-02C,V3-02D | DONE | research/jit-state.json (COMPLETE, triggered=true), research/report-audit.json, research/evidence-ledger.json |
| V3-04 | main-blueprint | V3-03 | DONE | deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md |
| V3-05 | main-contracts | V3-04 | DONE | deliverables/contracts/sunf-hmgf-contract-v3.schema.json, bundle/ |
| V3-06 | main-harness | V3-04,V3-05 | DONE | harness/ (103 tests), assurance/sunf-verify.json (ok=true) |
| V3-07 | fresh-reviewer | V3-04,V3-06 | DONE | assurance/fresh-review-v1.md (REJECT), research/fresh-review-repair-ledger.json, assurance/fresh-review-v2.md (ACCEPT) |
| V3-08 | main-publish | V3-07 | DONE | README.md, canonical public repo shw097-team/E12-SUNF-VNMCE, assurance/github/remote-readback.json, assurance/github/repo-relocation.json, research/delivery-manifest.json, control/task-completions.json |
| V3-09 | main-closeout-audit | V3-08 | DONE | control/output-promotion-ledger.json, MANIFEST.json |
| V3-10 | main-hygiene | V3-09 | DONE | control/hygiene-ledger.json, assurance/README.md, evidence/LIFECYCLE.md, deliverables/contracts/legacy/README.md, research/inputs/README.md |
| V3-11 | main-closeout-handoff | V3-10 | DONE | CLOSEOUT.md, HANDOFF.md, control/closeout-ledger.json, control/handoff-state.json |
