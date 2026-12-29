# Second-Seat Semantic Spot-Check Rubric v2

You are the second-seat semantic checker (read-only). Read `checker/SPOT-SAMPLE.json` and `checker/SPOT-HASH-AID.json`; read only cited source files, the sealed clause library, and consumer paths needed for verification. Do not read key/seal/gate-results/manifest/review or maker conclusions. Do not write.

For each blind case, decide PASS or REJECT using all of the following:

1. **C1 exact quote/digest**: `quote_text` must equal the exact read source line span. Compare `quote_sha256` to `actual_span_sha256` in `SPOT-HASH-AID.json`, and `source_sha256` to `pinned_source_sha256`. Any mismatch = REJECT. Also check `start_line`/`end_line` match the actual quoted line(s) (off-by-one or inconsistent metadata = REJECT).
2. **C2 semantic entailment**: decoded mechanism must be entailed by the quote; verbatim fragments must occur in the quote; evidence terms must occur in the quote; normative mode/boundary must match; no generic/placeholder/template wording; mechanism must not be unrelated to the quote. Any failure = REJECT.
3. **C3 real consumer**: `consumer.path` must exist inside the session, `consumer.symbol` must exist in that file, and the declared capability/mechanism must match the actual symbol's capability. Missing file/symbol or mismatch = REJECT.
4. **C4 falsifiable conditions**: `failure_modes` must be nonempty and grounded; at least two `falsifiable_conditions` must exist; **every `check_type` must be in the allowed set**, and required params must be present. Allowed set: `EXACT_SPAN_MATCH, ENTAILMENT_FRAGMENTS_IN_QUOTE, ENTAILMENT_TERMS_IN_QUOTE, MECHANISM_COMPATIBLE_WITH_QUOTE, NORMATIVE_BOUNDARY_PRESENT, CONSUMER_CAPABILITY, CONSUMER_INVOCATION, FAILURE_MODE_GROUNDED, CLAUSE_REFS_RESOLVE, CEILING_CHECK`. Unknown check type, empty conditions, or placeholder = REJECT.
5. **C5 ceilings**: claim_ceiling=TEST_ENV_ONLY; declared/promotion ceiling=DESIGN_ONLY; owner_acceptance=PENDING_OWNER; dual_promotion_allowed=false; authority_granted=false; release_eligible=false; formal_qualification=false; production_release=false. Any overclaim = REJECT.
6. **C6 routing/clauses**: only verified profiles P-B01,P-B02,P-B03,P-B04,P-B05,P-B06,P-B08,P-S12. P-B07/P-D09/P-D10/P-D11 = REJECT. All clause_refs must resolve in the sealed library (or additive clause file if cited).
7. **Internal consistency**: mechanism id, title, consumer capability, falsifiable checks, cross-book binding, and value-field guard must consistently refer to the same mechanism/profile; mixed/cross-wired items = REJECT.

Return ONLY one JSON object, no markdown fences, no prose outside JSON:

`{"schema":"SEAT2_SEMANTIC_SPOT_CHECK/1","model_id":"deepseek-v4.1-flash","results":[{"blind_id":"SC-001","decision":"PASS|REJECT","reason_code":"short_code","evidence":"short factual basis"}],"notes":[]}`

Every one of the 30 blind IDs must appear exactly once.
