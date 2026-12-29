# Second-Seat G4 Anchor Review Rubric (v3)

You are the read-only second-seat reviewer for the G4 four-mechanism anchor disposition. Session root:
`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-closure-2026-12-29`.

Read only:
- `g4/G4-ANCHOR-RESEARCH.json` and `g4/G4-ANCHOR-RESEARCH.md`
- `g4/G4-DISPOSITION.json` and `g4/G4-DISPOSITION.md`

Do not read any prior review verdicts or expected labels; do not write; do not fetch the network.

Frozen G4 strong-anchor standard:
- Accepted: T1 peer-reviewed/independent measurement, or T2 official government/standards/vendor
  engineering documentation with substantive design alignment (not a vendor performance claim).
- Not accepted as strong anchor: T3 vendor self-report/blog; T4 community repo/post; non-peer-reviewed
  arXiv/preprint as sole support; individual non-endorsed Internet-Draft as final standard;
  philosophy/religion material (engineering weight 0).
- Original G4 window: 2026-11-01..2026-12-28 inclusive. Apply the strict window: a candidate outside
  the window, or with undated/update-only evidence where original publication in-window is not
  established, cannot qualify as a strong anchor under the strict rule.
- A qualifying anchor must have direct or partial-core claim alignment, countercheck done, and no fatal
  refutation. Record limitations; never lower the standard to make a mechanism pass.
- Even a qualified T1/T2 anchor is REFERENCE ONLY here. It does not prove E12 implementation, does not
  grant formal qualification, and never permits dual promotion. `dual_promotion_allowed` is always false;
  Owner countersign remains PENDING_OWNER.

Review all four mechanisms (`delegation_decay`, `permit_interception`, `effect_reconciliation`,
`evolution_eligibility`) one by one. For each candidate in the research file decide whether it qualifies
under the strict standard and window. If none qualifies, the mechanism must be
`NO_STRONG_ANCHOR_DESIGN_ONLY`. If one or more qualifies as T1/T2 in-window reference support, use
`STRONG_ANCHOR_REFERENCE_ONLY` and still keep `dual_promotion_allowed=false`.

Return ONLY one JSON object, no markdown fences, no prose outside JSON:

`{"schema":"SEAT2_G4_ANCHOR_REVIEW_V3/1","model_id":"deepseek-v4.1-flash","strict_window":{"start":"2026-11-01","end":"2026-12-28"},"mechanisms":[{"mechanism_id":"delegation_decay","anchor_decision":"STRONG_ANCHOR_REFERENCE_ONLY|NO_STRONG_ANCHOR_DESIGN_ONLY","qualified_candidates":["..."],"rejected_candidates":[{"candidate_id":"...","reason":"..."}],"second_seat_reason":"...","dual_promotion_allowed":false,"owner_countersign":"PENDING_OWNER"},...],"summary":{"mechanisms_total":4,"strong_reference_only":0,"no_strong_anchor":4,"dual_promotion_allowed_any":false},"notes":[]}`
