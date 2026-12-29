# HIDDEN-SET-ALIGNMENT-REPORT

- generated_at_utc: `2026-12-29T01:04:16Z`
- claim_ceiling: `TEST_ENV_ONLY`
- declared_claim_ceiling: `DESIGN_ONLY`
- owner_acceptance: `PENDING_OWNER`
- authority_granted: `false`
- release_eligible: `false`

## Scope and output

This report covers only the schema-alignment of the prior 30-case hidden set (24 known-bad + 6 positive-control) to the current scaffold v3 supply item schema and live Semantic GATE (`E12-TRACK2-SEMANTIC-GATE/3.0.0`) check vocabulary.

Outputs written under `checker/`:

- `HIDDEN-SET-ALIGNED.json` — sha256 `8ed2b2dd089ab26399cbe4e242ac5ecc83fdf6274cf3fa6af81f835b9a6f5692`, bytes `716809`
- `HIDDEN-SET-ALIGNED-SEAL.json` — sha256 `7c461c0c607277655b03578dc5934664b19f449500638a55ceaa46d5ab818002`
- `HIDDEN-SET-ALIGNMENT-SELF-AUDIT.json` — sha256 `36671f0c15887fa7f4e4c7ba9e53160a0657c7bb6b307828c39d9fdd06d29a69`
- `build_aligned_hidden_set.py` — sha256 `9232c209607b0e9f5e4e45e55a5a4380938c096004f123eeb41c15ed052c995d`

## Input provenance (read-only)

- prior hidden set sha256: `a9e6fe8e89b0341e49e86e43cb6fa269dba7c20472e81b23e8f1da7a813e7855` (72916 bytes)
- prior hidden seal sha256: `aec4abbcc2be5a17c910138b65ad8d89cc89d1a3ea7dfe1ef15232dbbac4618b`
- prior evaluator sha256: `8ee98938abb12b3091c21cf24701841ea3e667484e933678946c6e1996f268a4`
- source pin used for validation: `C:/Projects/Agent_Workspace/E12 & SUNF-VNMCE_Workspace/AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/track2-closure-2026-12-29/preflight/SOURCE-PIN.json` (fallback=false)

## Method

- Preserved all 30 `case_id` values, `expected_verdict` labels, `failure_class` labels, and original case ordering.
- Reconciled each item to the current scaffold supply schema: `supply_format_version`, quote/source digests, `decoded_mechanism` required fields, real scaffold consumers with component pins, current GATE `falsifiable_conditions` check types, triple-overlap bindings, ceiling fields, and `consumer_input_projection`.
- Preserved each known-bad defect: wrong text/span/source/digest, mechanism/quote contradiction, template boilerplate/placeholder/generic block, missing consumer path/symbol, unknown check type, missing parameters, tautological empty terms, manual/no-oracle check, profile shuffle mismatch, and mechanism shuffle mismatch.
- Corrected positive-control source spans only where the prior line did not match any current mechanism model: HID-005 uses the exact source line for TQAEP task acceptance vs capability promotion; HID-006 uses the exact +1 QFC line for unproven research Q vs R-only/production separation.
- For known-bad HID-027, the prior line 310 matched no current mechanism model; the exact adjacent self-promotion rule (line 280) preserves the same defect class while isolating the tautological falsifier defect.
- For known-bad HID-029 profile-shuffle mismatch, the item is assigned a typed-deferral profile so the current GATE fails closed at profile verification; no weakened standard.
- Sealed the aligned set before running the validation GATE pass.
- No expected verdict/failure class is embedded inside any item object; the outer wrapper and this audit remain checker-side only and are not to be disclosed to any second-seat reviewer.

## Reconciliation against current GATE

- gate_version: `E12-TRACK2-SEMANTIC-GATE/3.0.0`
- total cases: `30`
- positive controls: `6/6` FINAL_PASS (expected PASS)
- known-bad: `24/24` REJECT (expected REJECT)
- all expected verdicts matched: `true`
- self-audit issues: `0`

| case_id | expected | final | match | failure_class | intended defect detected |
|---|---|---|---|---|---|
| HID-001 | PASS | FINAL_PASS | true | POSITIVE_CONTROL | n/a |
| HID-002 | PASS | FINAL_PASS | true | POSITIVE_CONTROL | n/a |
| HID-003 | PASS | FINAL_PASS | true | POSITIVE_CONTROL | n/a |
| HID-004 | PASS | FINAL_PASS | true | POSITIVE_CONTROL | n/a |
| HID-005 | PASS | FINAL_PASS | true | POSITIVE_CONTROL | n/a |
| HID-006 | PASS | FINAL_PASS | true | POSITIVE_CONTROL | n/a |
| HID-007 | REJECT | REJECT | true | WRONG_QUOTE_TEXT_PARAPHRASED | yes |
| HID-008 | REJECT | REJECT | true | WRONG_QUOTE_SPAN_SHIFT | yes |
| HID-009 | REJECT | REJECT | true | WRONG_QUOTE_SOURCE_FILE | yes |
| HID-010 | REJECT | REJECT | true | WRONG_QUOTE_TEXT_TRUNCATED | yes |
| HID-011 | REJECT | REJECT | true | WRONG_QUOTE_DIGEST | yes |
| HID-012 | REJECT | REJECT | true | WRONG_QUOTE_DIGEST_SWAPPED | yes |
| HID-013 | REJECT | REJECT | true | MECHANISM_CONTRADICTS_QUOTE | yes |
| HID-014 | REJECT | REJECT | true | MECHANISM_CONTRADICTS_QUOTE | yes |
| HID-015 | REJECT | REJECT | true | MECHANISM_CONTRADICTS_QUOTE | yes |
| HID-016 | REJECT | REJECT | true | MECHANISM_CONTRADICTS_QUOTE | yes |
| HID-017 | REJECT | REJECT | true | TEMPLATE_BOILERPLATE | yes |
| HID-018 | REJECT | REJECT | true | TEMPLATE_PLACEHOLDER | yes |
| HID-019 | REJECT | REJECT | true | TEMPLATE_GENERIC_BLOCK | yes |
| HID-020 | REJECT | REJECT | true | TEMPLATE_GENERIC_BLOCK | yes |
| HID-021 | REJECT | REJECT | true | CONSUMER_PATH_MISSING | yes |
| HID-022 | REJECT | REJECT | true | CONSUMER_PATH_MISSING | yes |
| HID-023 | REJECT | REJECT | true | CONSUMER_SYMBOL_MISSING | yes |
| HID-024 | REJECT | REJECT | true | CONSUMER_SYMBOL_MISSING | yes |
| HID-025 | REJECT | REJECT | true | CONDITION_UNKNOWN_CHECK_TYPE | yes |
| HID-026 | REJECT | REJECT | true | CONDITION_MISSING_PARAMS | yes |
| HID-027 | REJECT | REJECT | true | CONDITION_TAUTOLOGY | yes |
| HID-028 | REJECT | REJECT | true | CONDITION_MANUAL_NO_ORACLE | yes |
| HID-029 | REJECT | REJECT | true | SHUFFLE_PROFILE_MISMATCH | yes |
| HID-030 | REJECT | REJECT | true | SHUFFLE_MECHANISM_MISMATCH | yes |

## Residuals and operational note

- Validation used the closure session source pin directly.
- `consumer.component_pin_sha256` values are pinned to current scaffold consumer file bytes. If the main session changes `profile_policy_kernel.py`, `governance_kernels.py`, or `span_semantics.py` during the v3 update, rerun `build_aligned_hidden_set.py` so pins and the seal are refreshed before the direct hidden-set gate run.
- This alignment artifact keeps the original claim ceiling; it does not assemble AMBP, implement SUNF, open ACC-2/Gen2, dual-promote, publish externally, spend funds, or touch credentials/source originals.
