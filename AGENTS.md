# AGENTS.md｜E12 × SUNF-VNMCE Repo Operating Contract

This file applies to every automation, coding agent, and human collaborator working in this repository. Read it together with [`README.md`](README.md) before reading or modifying any file.

## 1. Current canonical state

- **Repo**：`shw097-team/E12-SUNF-VNMCE`，canonical branch `main`，public。
- **Admission status**：`OWNER_AUTHORIZED_ADMISSION_FOR_AMBP_COMPILATION`（中文：**授權准入 AMBP 編製**），授權日 2026-12-25。
- **Current primary blueprints**（已通過 fresh review v3 `ACCEPT`、0 blocking，reviewed bytes 不可改寫）：
  - `global-integration-audit-2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md`（175,833 bytes；SHA-256 `34cfc046ba6e929f91c2e5633efbfbaac78c94114573c3b9f87a2a6350e8bffb`）
  - `global-integration-audit-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md`（133,899 bytes；SHA-256 `2041061eaaa14c9e2591cee386943d68191d8a80fbb475f9e6d9a79f8cf14f7e`）
- **Admission authority record**：`ambp-compilation-admission-2026-12-25/control/OWNER_AUTHORIZATION.json`
- **Placement/promotion audit**：`ambp-compilation-admission-2026-12-25/control/PROMOTION_AUDIT.json`
- **Admission verification**：`ambp-compilation-admission-2026-12-25/assurance/admission-verify.json`
- **Current closeout / handoff**：`ambp-compilation-admission-2026-12-25/CLOSEOUT.md`、`ambp-compilation-admission-2026-12-25/HANDOFF.md`
- **Root main manifest**：`MANIFEST.json`

### What admission means

The two v4/v2 blueprints, normative annexes, contract v2, examples, fresh review and related verification evidence are admitted as **Owner-authorized inputs for compiling the next AMBP revision**.

### What admission does not mean

- No formal product qualification, Owner ACK for product release, J5, host attestation or production release.
- No `RUNTIME_EFFECT` authority; `ASC-SUNF-E12-001` remains `CANDIDATE_OWNER_HOLD`.
- No SUNF product Runtime, provider effect/readback, production RuntimeLKG, E12-KAF product Registry/store, HY/HQMCF qualification, AAT-07/08 behavioral acceptance, external tool qualification or cryptographic signing authority.
- The words `CANDIDATE / HOLD / FAIL-CLOSED` inside the blueprints are the claim ceiling for **formal product qualification and release**, not an indication that admitted files are sitting in a discard/candidate folder.

All local receipts are `TEST_ENV_ONLY`; `host_authenticity_verified=false`, `formal_qualification=false`, `production_release=false`.

## 2. Read order before acting

1. This `AGENTS.md`
2. `README.md`
3. `ambp-compilation-admission-2026-12-25/HANDOFF.md`
4. `ambp-compilation-admission-2026-12-25/CLOSEOUT.md`
5. `ambp-compilation-admission-2026-12-25/control/OWNER_AUTHORIZATION.json`
6. `ambp-compilation-admission-2026-12-25/control/PROMOTION_AUDIT.json`
7. `ambp-compilation-admission-2026-12-25/assurance/admission-verify.json`
8. `global-integration-audit-2026-12-25/README.md` and the two blueprints listed above
9. `global-integration-audit-2026-12-25/deliverables/remediation/OPEN_HOLD_REGISTER.json`
10. `global-integration-audit-2026-12-25/deliverables/GAP_REMEDIATION_LEDGER.json`

Do not rely on old conversation memory or on the old v3 root README. Use `README.md` + `MANIFEST.json` + current session docs as authority.

## 3. Authority and responsibility boundaries

- **Owner**：final authority for scope, K0, Oracle, rights, admission and release.
- **AES 1.0.0 / AMBP r14**：single executable engineering control and assurance core; do not create a second ECP/TQAEP, Runtime, Registry, grant, lease, ledger, terminal writer or issuer.
- **AES-CKRS 0.7.0**：single research/evidence service; does not grant execution authority or promote claims.
- **SUNF-VNMCE V2.0-HMGF**：single target product-domain semantic/Runtime authority.
- **PA-ASES / FDE Stack**：construction, oracle and canonical writer role under explicit scope.
- **Six-document hierarchy** only resolves document legal position; it never transfers Owner power across authority domains.
- **Main is the only canonical writer**. Subagents/lanes, when used, are read-only or write disjoint scoped paths; never write the same canonical file in parallel.

Hard authority red lines:

- Never create parallel authority or a second runtime/registry.
- Never convert a local test, schema PASS, review ACCEPT or Git readback into Owner ACK, qualification, J5, host attestation or production release.
- Never execute or import programs under `source/`, `資料庫/`, `E12-CRE_Workspace/HY-LTK_Workspace/` or other unauthorized source/private workspaces.
- Never read or write `.pem` / credentials into the repo, logs, stdout/stderr, argv, commit messages or prompts.
- Never silently change reviewed blueprint bytes. If change is needed, create a new revision and a new fresh-context review.
- Never rewrite historical v3/E12 v1 artifacts, historical tags/ZIPs, prior run receipts or fresh review v1/v2 `REJECT` files.

## 4. Toolchain expectations

The current accepted local toolchain baseline is:

- AES `1.0.0` / AMBP `2026.12.23-r14`
- AES-CKRS `0.7.0`
- PA-ASES Blueprint Compiler `0.5.0`
- PA-ASES FDE Stack `0.4.0`

Record actual local versions/receipts when a session requires toolchain evidence. Do not claim host authenticity from local doctor receipts; they are `TEST_ENV_ONLY`.

## 5. Change workflow for a new session

1. Check `git status --short --branch`, `git log -5 --oneline`, `git remote -v`.
2. Create a new session folder at repo root, e.g. `ambp-compilation-<date>/`; do not edit or overwrite a closed session.
3. Record Goal/Mission/Plan/TASKS and evidence sources with hashes.
4. Work through: inspect → research → gap/RCA → repair → regression → verification → closeout/handoff.
5. Keep a single canonical writer; keep intermediate/raw evidence only where the session lifecycle requires it.
6. After any change to manifest-bound files, rebuild session manifest, then root `MANIFEST.json`, then run the relevant verifier.
7. Do not use old receipts after modifying inputs; regenerate them.
8. Update `README.md` / `MANIFEST.json` only through a deliberate lifecycle change; never leave admitted deliverables only in `tmp/` or scratch.

For this session's admission verification:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
Set-Location ambp-compilation-admission-2026-12-25
python -B harness/admission_verify.py --check-only
```

For the accepted global audit baseline:

```powershell
Set-Location global-integration-audit-2026-12-25
python -B -m unittest discover -s harness -p 'test_global_audit_gate.py' -v
python -B harness/redteam_negative_runner.py
python -B harness/global_audit_verify.py
python -B harness/secret_scan.py
```

Expected baseline: 23 tests OK, 47/47 mutations caught, 19/19 verifier checks, secret scan 0 findings, CKRS manifest verify ok, contract 18 definitions/18 examples, 98 gaps, 12 holds, 167 tools, 16/24/12 traceability.

## 6. Manifest and lifecycle rules

- Root `MANIFEST.json` is the current repo main manifest; session `MANIFEST.json` is each session's own manifest.
- Every admitted deliverable must have:
  - an entry in its session manifest;
  - an entry in root `MANIFEST.json`;
  - actual SHA-256/bytes matching the manifest;
  - a lifecycle reflecting its status (for current blueprints: `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY`).
- Dynamic post-push receipts (`assurance/github/remote-readback.json`, `final-readback.json` at root or session level) are intentionally excluded from static manifest file lists and listed in `dynamic_receipts`.
- After modifying any file: rebuild session manifest first, then root manifest; validate all hashes.
- Never delete accepted deliverables as "hygiene". Move legacy/historical items only with a recorded reason in a hygiene ledger and preserve original bytes/hashes.

## 7. Publication and credentials

- Only non-force fast-forward push to `https://github.com/shw097-team/E12-SUNF-VNMCE.git` `main`, or another explicitly authorized exact destination.
- Use the authorized credential only in process memory / a temporary askpass helper outside tracked files; delete helper after use; never print the secret or place it in command arguments/logs.
- After push, perform a live readback (`git ls-remote origin refs/heads/main`, `git ls-tree`/`git diff` against `origin/main`) and write `assurance/github/remote-readback.json` and `final-readback.json` in the session folder; then commit/push the receipt as a metadata follow-up if required.
- Publication is not product qualification; readback receipts have claim ceiling `REMOTE_OBJECT_READBACK_ONLY_NOT_HOST_ATTESTATION`.

## 8. Open issues that must remain HOLD unless separately authorized

See `global-integration-audit-2026-12-25/deliverables/remediation/OPEN_HOLD_REGISTER.json` for the authoritative 12 holds. Key items:

- Owner/K0/Oracle/rights and source edition licenses;
- `ASC-SUNF-E12-001` authority supersession clause still `CANDIDATE_OWNER_HOLD`;
- SUNF product Runtime, actual provider effect/readback, RUNTIME_EFFECT adapter, production RuntimeLKG;
- E12-KAF product Registry/store/migration/typed-edge implementation;
- HY-LTK/HQMCF qualification, L3–L5, IR4 proof;
- A0–A4/B0–B4 evaluation, AAT-07/08 behavioral acceptance;
- external tool installation/TRC/Lean/pytest at full scale, cryptographic principal/COI/trust anchor;
- formal qualification, J5, host attestation and production release.

## 9. Hygiene and handoff

- Remove only empty scratch directories or clearly disposable intermediate files created by the current session; record every action in a hygiene ledger.
- Do not leave `__pycache__`, `.pyc`, `.pytest_cache`, temporary askpass helpers, credentials, displaced briefs or ambiguous duplicate receipts in repo.
- Preserve `REJECT` reviews, raw evidence needed for audit and original accepted bytes.
- End each session with a complete `CLOSEOUT.md`, `HANDOFF.md`, manifest update, verification receipt and readback receipt; next session must be able to continue without reading prior chat logs.

## 10. Immediate next step after this admission

Use the admitted v4/v2 blueprints and annexes as the canonical source baseline for the next AMBP compilation session. Preserve the current hashes; map every new AMBP requirement to a source locator and verification oracle; keep every residual hold explicit. Do not start product-runtime implementation or production release under this admission alone.
