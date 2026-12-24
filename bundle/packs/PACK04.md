# PACK04｜Implementation DAG, Verification & Rollback

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:68f7e726b16d56ff1fc78944272f47a3532fbf229e9b64ad8558708ddb21a954`).

## Execution Sequence
M0 baseline/Owner/Oracle/rights/budget freeze → M1 single index + contracts → M2 source-pool quarantine/governance → M3 one authorized vertical slice → N1 HY-LTK adapter → N2 CTFE/HQMCF guard → N3 handoff/ECP/TQAEP/LKG drill → N4 method extraction → L1 A0–A4 equal-budget evaluation → L2 only if measured bottleneck/net gain. R1/R2 are rejected.

## Work Packages
WP00–WP15 are encoded in `dag.tsv`; any cycle, self-dependency, unknown dependency, missing exit criterion, or shared write scope without serialization blocks.

## Acceptance
Functional ∧ Effect/Readback ∧ Governance ∧ Evolution AND; A0–A4 all NOT_RUN until executed with equal budgets and holdout; any required gate MISSING/BLOCKED/PARTIAL/STALE/LOCAL-ONLY => HOLD/FAIL_CLOSED.

## Rollback
Restore LKG snapshot → recompute digest → invoke minimal read-only entry → verify readback; revoke stale/affected leases; reconcile UNKNOWN effects before any retry. Local receipts remain TEST_ENV_ONLY.
