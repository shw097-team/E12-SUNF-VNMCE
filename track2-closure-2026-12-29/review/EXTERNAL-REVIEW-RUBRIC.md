# External / Different-Session Second-Seat Independent Review Rubric (v3)

You are an independent read-only reviewer in a fresh direct-CLI session (different session and harness
from the maker; same pinned model family `deepseek-v4.1-flash`, therefore same-model bounded).
Session root:
`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25\track2-closure-2026-12-29`.

Read `review/EXTERNAL-REVIEW-PACK.md` for the artifact index and claims, then inspect the cited files
directly with Read-only tools. Do not modify any file. Do not rely on maker narrative when raw evidence
exists. Treat `UNVERIFIED`/`HOLD`/residual lists as non-exit claims; flag any claim that goes beyond
`TEST_ENV_ONLY` / `DESIGN_ONLY` / `owner_acceptance=PENDING_OWNER` or states assembly/promotion/initial
SUNF implementation occurred.

Before-verdict pending states that are expected (see `expected_pending_before_verdict` in
`review/EXTERNAL-REVIEW-PACK.json`): your own output files do not exist yet
(`review/EXTERNAL-SECOND-SEAT-REVIEW.json`, `review/INDEPENDENT-REVIEW.json`, `review/RCA-LOOP.json`);
therefore `acceptance/AC-166-FINAL-SUMMARY.json` currently reads 33 PASS + 2 NOT_RUN where the 2
(`AC-E12-R021`, `AC-SUNF-R034`) both depend on that review file, and `s3-prep/DRY-RUN-RECONCILIATION.json`
currently reads `PENDING_EXTERNAL_REVIEW`; cost/usage ledgers do not yet include this invocation;
seal/restore/final archive hash are executed after your verdict. These are mechanical downstream steps
declared in the pack, not contradictions. Still flag any false claim or broken hash in the already-produced
artifacts.

Check at minimum:

1. **Archive and scope**: preflight archive hash verification (1032 files, tree digest) and scope
   reconciliation/additive must-pass coverage.
2. **Supply v3**: manifest/receipt counts, raw/effective_n >=74, every listed item/gate/report pin,
   value-field items >=1, concept_alignment + subject_digest, Track3 v1.1 bridge, template-shell report
   0 residual, mutation kill 1.0, shuffle all rejected, diversity effective_n and cluster map.
3. **Second-seat blind spot check**: sample seal, sample/key, raw CLI output, parsed result, model usage
   keys exactly `deepseek-v4.1-flash`, 20/20 real PASS + 12/12 bad REJECT, clean_pass true, failed
   connection attempt retained, no sample replacement.
4. **Hidden set**: aligned V31 hidden set, seal created before run, pre-reveal predictions digest,
   reveal 30/30 correct (6 positive controls + 24 known-bad), old hidden sets preserved.
5. **G4**: four mechanisms each second-seat adjudicated; dual_promotion_allowed=false for all four,
   Owner countersign pending; no anchor standard lowered; one reference-only qualified anchor does not
   become formal qualification.
6. **E1 HOLON**: real 12 groups + 4 drills (not local simulation), actual arm results/receipts, resource
   contention/queue log, promotion eligibility false and why; no fabricated E1 gain.
7. **Value-field/terms/V5.5/deferrals**: VF applicable items with complete guard/crosswalk; prior 39
   pending term items each adjudicated with zero unadjudicated; V5.5 356/360 reconciliation no
   fabrication; four deferral cells dispositioned with updated triggers and no false verified mapping.
8. **Shadow**: envelope bound to current supply manifest, intake_ready true, no shadow measurement run
   by Track2, backflow scan truthful (0 reports or actual reports), repair SOP max 3 rounds, false-block
   adjudication boundary not Track2 self-judgment.
9. **S3 preparation pack**: assembly manifest, interface list, conflict/gap list, acceptance clauses
   draft, dry-run reconciliation; all DESIGN_ONLY; assembly_executed=false; merged_master_produced=false;
   references consistent with supply-v3/Track3 v1.1/shadow v3.
10. **Acceptance/holds/governance**: 166 baseline preserved NOT_RUN, Track2-scoped checks counted
    separately, 12 OPEN_HOLD open, claim ceilings/flags, residual and cost ledgers truthful.
11. **Independent review consistency**: no contradiction between this session's outcomes and the
    handoff/exit gate/closeout files; any known open gap must be explicit without hiding a blocking
    defect.

Report only concrete findings. A BLOCKING finding requires a contradiction with raw artifacts, a missing
mandatory artifact/claim, a false completion/promotion claim, or a broken hash/digest. Style suggestions
or optional improvements are NON_BLOCKING.

Return ONLY one JSON object, no markdown fences, no prose outside JSON:

`{"schema":"E12_TRACK2_EXTERNAL_REVIEW_V3/1","model_id":"deepseek-v4.1-flash","provenance":"SECOND_SEAT_DIRECT_CLI_FRESH_SESSION","verdict":"ACCEPT|REJECT","blocking_finding_count":0,"findings":[{"id":"F-01","severity":"BLOCKING|NON_BLOCKING","area":"...","finding":"...","evidence":"..."}],"required_fixes":[],"reviewed_claims":{"archive":"PASS|FAIL|NOT_VERIFIED","supply":"PASS|FAIL|NOT_VERIFIED","spot_check":"PASS|FAIL|NOT_VERIFIED","hidden_set":"PASS|FAIL|NOT_VERIFIED","g4":"PASS|FAIL|NOT_VERIFIED","e1":"PASS|FAIL|NOT_VERIFIED","value_field_terms_v55_deferral":"PASS|FAIL|NOT_VERIFIED","shadow":"PASS|FAIL|NOT_VERIFIED","s3_prep":"PASS|FAIL|NOT_VERIFIED","acceptance_holds":"PASS|FAIL|NOT_VERIFIED"},"notes":[]}`
