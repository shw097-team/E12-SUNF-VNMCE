# JIT O4 Gap Closure Note v3

**Gap registered at O4**：`scope_class_separation_harness_scope_tags_mhc_mapping_crypto_boundary`

## Why it was a real gap in the first v3 synthesis
Even after merging AES functional evidence and V5.5 crosswalk, four defects remained:
1. An AES execution core could be misread as automatically authorizing both engineering build and runtime product effects; `ENGINEERING_BUILD` and `RUNTIME_EFFECT` scope classes were not separated enough.
2. "Harness" conflated four distinct concepts: V5.5 invisible governance (H-VNEH), local runtime guard (H-NATIVE-LOCAL), double CTFE assurance (H-ASSURANCE-DOUBLE), and this repo's verification scripts (H-AES-ENGINEERING).
3. V5.5 seven-field Cell and SUNF ten-field MHC were treated as if one schema, with no cross-version mapping CR.
4. Current AES RoundGuard effects table is partial versus the target readback-bound EffectReceipt schema; AES review/acceptance receipts are digest-sealed, not cryptographic signatures, and PA delivery LKG is InstallLKG, not SUNF RuntimeLKG.

## Targeted O1b re-read
Read `research/lanes/aes_equivalence/REPORT.md` blockers B-01..B-05; `research/lanes/ontology_lineage/REPORT.md` crosswalk and Harness scope distinctions; `research/lanes/upper_contracts/REPORT.md` §2–§3; `research/lanes/redteam_antianchoring/REPORT.md` RTA-06..RTA-13; local AES orchestrator/round_guard/stages_v1/v1_audit/PA assure.

## O3b repair applied
- Added scope-class hard rule in §4: same AES authority, separate grants/TTL/evidence/acceptance for ENGINEERING_BUILD vs RUNTIME_EFFECT; no cross-scope inference.
- Added four Harness scope tags and anti-misuse rules in §10.4/§12.4.
- Added CR-BP-15/16 for Cell↔MHC mapping and Harness scope classification.
- Explicitly marked RoundGuard partial schema, digest-seal vs cryptographic signature, InstallLKG vs RuntimeLKG in §6.6, §7, §8, §14.2.
- Added v3 schema/test support for `AES-EXECUTION-GRANT`..`AES-LKG-ROLLBACK`, legacy alias binding and clean-room WorkPackage ontology_phase.

## Recheck
The O4 recheck closes these as documented/challengable gaps for the candidate blueprint and schema. They do NOT close implementation CRs: RUNTIME_EFFECT adapter, readback-bound effect schema, cryptographic principal/signature, SUNF RuntimeLKG, actual product Runtime.

## Post-read source drift (Main integration note)

While the lanes were running, the separate AES workspace process updated
`AES/src/aes/v1_audit.py` from 44,180 bytes / 967 lines to 48,913 bytes /
1,083 lines (current SHA-256
`690610bf58de87f499108e98109b1c63b713f7735ffe11bff8c371125326d5cf`).
In the current file `final_gate` is at lines 988–1083 and calls
`stages_v1.verify_review_receipt` at lines 1062–1071. Main refreshed
`research/source-manifest.json`, and updated the canonical blueprint v3,
section sources 04/07, `research/research-report.md` and
`research/evidence-ledger.json` to the current line locators. Earlier
read-time `v1_audit.py:828-924` style locators in immutable lane snapshots
refer to the prior read snapshot and are superseded by the current manifest
entry; findings and claim ceilings are unchanged.
