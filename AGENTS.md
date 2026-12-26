# AGENTS.md｜E12 × SUNF-VNMCE Repo Operating Contract

This file applies to every automation, coding agent, and human collaborator working in this repository. Read it together with [`README.md`](README.md) before reading or modifying any file.

## 1. Current canonical state

- **Repo**：`shw097-team/E12-SUNF-VNMCE`，canonical branch `main`，public。
- **Current AMBP status**：`MAIN_EXECUTABLE_CONSTRUCTION_BASELINE`（中文：**新版 AMBP 主用 + 可執行施工**），Owner 直接指示日 2026-12-26；fresh-context review v2 `ACCEPT`、0 blocking。
- **Current primary executable AMBPs**（fresh-context review v2 `ACCEPT`、0 blocking；維持主用 + 可執行施工）：
  - `ambp-compilation-full-2026-12-26/deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md`（98,977 bytes；SHA-256 `5005c683216dc627e9e69ac2399995448ff1624c0571032bb7a41127bbd77452`；62 reqs／24 WPs）
  - `ambp-compilation-full-2026-12-26/deliverables/E12-CRE × E12-KAF_AMBP_v1.0.md`（75,555 bytes；SHA-256 `25e25f05141a94b3cf618717f42245df7cfb6b5f06228340242822fc5528288e`；50 reqs／20 WPs）
- **Current session**：`ambp-compilation-full-2026-12-26/`；**closeout/handoff**：`ambp-compilation-full-2026-12-26/CLOSEOUT.md`、`HANDOFF.md`
- **Independent review**：`ambp-compilation-full-2026-12-26/deliverables/AMBP_INDEPENDENT_REVIEW.md`、`assurance/independent-review-receipt.json`（v2 ACCEPT；v1 REJECT 歷史保留）
- **Final verification**：`ambp-compilation-full-2026-12-26/assurance/ambp-verify.json`；**review subject**：`control/REVIEW_SUBJECT_MANIFEST.json`（digest `96ee918b…09b1a4`）
- **Admitted upper blueprints**（位元組未改寫）：
  - `global-integration-audit-2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md`（175,833 bytes；SHA-256 `34cfc046…8bffb`）
  - `global-integration-audit-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md`（133,899 bytes；SHA-256 `2041061e…f14f7e`）
- **Admission authority record**：`ambp-compilation-admission-2026-12-25/control/OWNER_AUTHORIZATION.json`
- **Root main manifest**：`MANIFEST.json`
- **Promotion/hygiene/closeout audit**：`ambp-compilation-full-2026-12-26/CLOSEOUT.md` §6–§8 與 `control/HYGIENE_LEDGER.json` 已確認 reviewed AMBPs 為 `PRIMARY_EXECUTABLE_CONSTRUCTION_AMBP`、在 root/session manifest 與 GitHub main，候選/可棄層 0 誤放，repo/session cache/temp 0 殘留。

### What current AMBP status means

The two v4/v2 blueprints remain admitted upper inputs. The compiled full-scope AMBPs in `ambp-compilation-full-2026-12-26/` are **Main executable construction baselines** after detection, repair, v1-v2 fresh-context review and publication. `RUNTIME_EFFECT`, product qualification and production release are still not granted.

### What AMBP main executable construction does not mean

- No formal product qualification, Owner ACK for product release, J5, host attestation or production release.
- No `RUNTIME_EFFECT` authority; `ASC-SUNF-E12-001` remains `CANDIDATE_OWNER_HOLD`.
- No SUNF product Runtime, provider effect/readback, production RuntimeLKG, E12-KAF product Registry/store, HY/HQMCF qualification, AAT-07/08 behavioral acceptance, external tool qualification or cryptographic signing authority.
- The words `CANDIDATE / HOLD / FAIL-CLOSED` inside the blueprints are the claim ceiling for **formal product qualification and release**, not an indication that admitted files are sitting in a discard/candidate folder.

All local receipts are `TEST_ENV_ONLY`; `host_authenticity_verified=false`, `formal_qualification=false`, `production_release=false`.

## 2. Read order before acting

1. This `AGENTS.md`
2. `README.md`
3. `ambp-compilation-full-2026-12-26/README.md`
4. `ambp-compilation-full-2026-12-26/CLOSEOUT.md`
5. `ambp-compilation-full-2026-12-26/HANDOFF.md`
6. `ambp-compilation-full-2026-12-26/GOAL.md` / `PLAN.md` / `TASKS.md`
7. `ambp-compilation-full-2026-12-26/deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md` and `E12-CRE × E12-KAF_AMBP_v1.0.md`
8. `ambp-compilation-full-2026-12-26/deliverables/AMBP_SELF_AUDIT.md` and `AMBP_INDEPENDENT_REVIEW.md`
9. `ambp-compilation-full-2026-12-26/assurance/ambp-verify.json` and `independent-review-receipt.json`
10. `ambp-compilation-full-2026-12-26/assurance/github/final-readback.json` (dynamic) and root `MANIFEST.json`
11. `global-integration-audit-2026-12-25/deliverables/remediation/OPEN_HOLD_REGISTER.json`
12. `global-integration-audit-2026-12-25/deliverables/GAP_REMEDIATION_LEDGER.json`

Do not rely on old conversation memory or on the old v3 root README. Use `README.md` + `MANIFEST.json` + current session docs as authority.

## 3. Authority and responsibility boundaries

- **Owner**：final authority for scope, K0, Oracle, rights, admission and release.
- **AES 1.1.0 / AMBP r18**：single executable engineering control and assurance core; do not create a second ECP/TQAEP, Runtime, Registry, grant, lease, ledger, terminal writer or issuer.
- **AES-CKRS 0.8.0**：single research/evidence service; does not grant execution authority or promote claims.
- **Current AMBPs**：`ambp-compilation-full-2026-12-26/` are authorized main executable construction baselines, not formal product qualification or release.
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

- AES `1.1.0` / AMBP `2026.12.25-r18-fullstack-construction-closure`
- AES-CKRS `0.8.0`
- PA-ASES Blueprint Compiler `0.6.0`
- PA-ASES FDE Stack `0.5.0`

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

For the current AMBP compilation/construction baseline verification:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
Set-Location ambp-compilation-full-2026-12-26
python -B -m unittest discover -s harness -p "test_ambp_gate.py" -v
python -B harness/redteam_negative_runner.py
python -B harness/ambp_verify.py --stage final
python -B harness/secret_scan.py
```

For the previous admission-only baseline:

```powershell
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
  - a lifecycle reflecting its status (for current AMBPs: `PRIMARY_EXECUTABLE_CONSTRUCTION_AMBP`; upper blueprints remain `ADMITTED_FOR_AMBP_COMPILATION_PRIMARY`).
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

## 10. Immediate next step after current AMBP compilation

Follow `ambp-compilation-full-2026-12-26/deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md` and `E12-CRE × E12-KAF_AMBP_v1.0.md` P0–P7 DAGs under the current main executable construction baseline. Preserve reviewed subject digest `96ee918b…09b1a4` until a new revision/review; do not close 12 OPEN_HOLD, do not attempt `RUNTIME_EFFECT` or production release without a new Owner scope/ADR, and never create a second Runtime/Registry/authority.
