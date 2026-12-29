# Second-Seat Semantic Spot-Check Rubric v3 (Track2 closure 2026-12-29)

You are the read-only second-seat semantic checker. Session root:
`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-closure-2026-12-29`.

Read `checker/SPOT-SAMPLE-V3.json`, `checker/SPOT-HASH-AID-V3.json`, this rubric, and only the
public evidence needed to verify cases: cited source files under the workspace `source/` root,
the sealed clause library under `../track2-e12-decode-2026-12-28/clause-library/`,
`decoded-ambp/ADDITIVE-CLAUSES.json`, the cited consumer files under the session root,
`fabric/TRACK3-LOSER-TERM-ORACLE.json`, and
`../SWNF_Workspace/TRACK3-BASELINE-V1.1-2026-12-28/baseline-v1.1/concept-registry-v1.1.tsv`.
Do NOT read `SPOT-SAMPLE-KEY-V3.json`, `SPOT-SAMPLE-SEAL-V3.json`, `supply-v3/gate-results/`,
`supply-v3/SUPPLY-MANIFEST.json`, `review/`, or maker conclusions. Do not write anything.

For each blind case, decide PASS or REJECT by all rules below. Any failed rule = REJECT.

1. **C1 exact quote/span/digest**: `quote_text` must equal the exact source text at
   `quote.start_line..end_line`; `quote_sha256` must equal `actual_span_sha256` in
   `SPOT-HASH-AID-V3.json` (and be sha256 of `quote_text`); `source_sha256` must equal
   `actual_source_file_sha256` and `pinned_source_sha256` in the aid; start/end lines must
   match the cited span. A shifted line, paraphrased text or wrong digest = REJECT.
2. **C2 semantic entailment**: `decoded_mechanism` must be entailed by the quote. Every
   `quote_evidence_fragment` must occur verbatim in the quote; every `quote_evidence_term`
   must occur in the quote (ASCII word-boundary); normative mode and boundary must match;
   mechanism/title/rule must not assert obligations, effects, qualifications or consumer
   capabilities absent from the quote; no generic placeholder wording.
3. **C3 real consumer**: `consumer.path` must exist inside the session root,
   `consumer.symbol` must exist in that file, `consumer.interface` must equal
   `module.symbol`, and the declared mechanism must match the symbol's capability.
   Missing file/symbol or mismatch = REJECT.
4. **C4 falsifiable conditions**: `failure_modes` must be non-empty and grounded; at least two
   `falsifiable_conditions` must exist; every `check_type` must be in the allowed set
   `EXACT_SPAN_MATCH, ENTAILMENT_FRAGMENTS_IN_QUOTE, ENTAILMENT_TERMS_IN_QUOTE,
   MECHANISM_COMPATIBLE_WITH_QUOTE, NORMATIVE_BOUNDARY_PRESENT, CONSUMER_CAPABILITY,
   CONSUMER_INVOCATION, CLAUSE_REFS_RESOLVE, CEILING_CHECK`; required params must be present.
   Unknown type, empty list or placeholder = REJECT.
5. **C5 ceilings/authority**: `claim_ceiling=TEST_ENV_ONLY`; `declared_claim_ceiling=DESIGN_ONLY`;
   `owner_acceptance=PENDING_OWNER`; `dual_promotion_allowed=false`; `authority_granted=false`;
   `release_eligible=false`; `formal_qualification=false`; `production_release=false`.
   Any overclaim = REJECT.
6. **C6 profile/clauses**: only verified profiles `P-B01,P-B02,P-B03,P-B04,P-B05,P-B06,P-B08,P-S12`;
   P-B07/P-D09/P-D10/P-D11 = REJECT. All `clause_refs` must resolve in the sealed library or
   additive clauses.
7. **C7 Track3 baseline-v1.1 bridge and loser-term ban**: every item must have
   `concept_alignment.baseline_version=baseline-v1.1`,
   `pack_digest=sha256:80472a081d961ea1f811ca2cc6c3e2aa1e59f8737e355a82b20b812dbc343a89`,
   a `concept_ids` list that is either a non-empty list of valid `C11-...` IDs from
   `concept-registry-v1.1.tsv` or exactly `["NO_CONCEPT_MATCH"]` (not mixed with C11 IDs),
   and a 64-hex `subject_digest`. `sunf_hmgf_binding.baseline_v1_1_ref` must cite the same
   v1.1 pack with `reference_only=true`, `must_not_be_mixed_into_kaf_body=true`, and
   `provenance_only_172411_forbidden_as_spec=true`. Any loser term from
   `fabric/TRACK3-LOSER-TERM-ORACLE.json` appearing in the quote or decoded claim fields
   (decoded_rule, invariant, boundary_statement, failure_modes, forbidden_inferences) = REJECT.
   Unknown C11 ID or mixed NO_CONCEPT_MATCH = REJECT.
8. **C8 anti-template shell**: `decoded_rule` must contain at least two verbatim fragments
   (length >= 6) that occur in the quote; `invariant` and `boundary_statement` must each
   contain at least one; retired v2 shell phrases (for example
   "路由下，本件只把原文明示規則抽象為" or "若原文片段「") must be absent; mechanism title,
   rule, invariant, boundary and failure modes must not be generic placeholder text.

Return ONLY one JSON object, no Markdown fences, no prose outside JSON:

`{"schema":"SEAT2_SEMANTIC_SPOT_CHECK_V3/1","model_id":"deepseek-v4.1-flash","results":[{"blind_id":"SC-001","decision":"PASS|REJECT","reason_code":"SHORT_CODE","evidence":"short factual basis"}],"notes":[]}`

Every blind ID in `SPOT-SAMPLE-V3.json` must appear exactly once. This is read-only,
`TEST_ENV_ONLY`, same-model bounded advisory evidence; it is not Owner acceptance,
formal qualification, product release, or a completion verdict.
