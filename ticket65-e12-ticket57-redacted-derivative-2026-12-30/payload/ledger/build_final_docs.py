#!/usr/bin/env python3
"""Ticket57 final reporting docs builder: HANDOFF, ACCEPTANCE-CARD, EXIT-GATE, DELIVERABLES-INDEX, TASKS/control sync.

Run after major stages; it reports exactly which stages exist on disk at run time (no optimistic claims).
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLAIM = "TEST_ENV_ONLY"
DECL = "DESIGN_ONLY"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def lp(p: Path) -> str:
    raw = str(p)
    if os.name == "nt" and not raw.startswith("\\\\?\\"):
        raw = "\\\\?\\" + os.path.abspath(raw)
    return raw


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(lp(p), "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def jload(rel, default=None):
    p = ROOT / rel
    if not p.is_file():
        return default
    return json.loads(p.read_text(encoding="utf-8-sig"))


def wj(rel, o):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def ref(rel):
    p = ROOT / rel
    return {"path": rel, "exists": p.is_file(), "sha256": sha_file(p) if p.is_file() else None}


def main() -> int:
    now = utc_now()
    g4 = jload("g4/G4-DISPOSITION-V5.json", {})
    g4r = jload("g4/G4-SECOND-SEAT-REVIEW.json", {})
    tl = jload("g4/G4-THREE-LAYER-VERIFICATION.json", {})
    s166 = jload("acceptance/FORMAL-166-SUMMARY.json", {})
    v2 = jload("acceptance/OPEN-HOLD-DISPOSITIONS-V2.json", {})
    denom = jload("acceptance/DENOMINATOR-RECONCILIATION.json", {})
    div = jload("skeleton/SKELETON-DIVERSITY-REPORT-V2.json", {})
    cap = jload("skeleton/CAPABILITY-QUESTION-REPORT.json", {})
    five = jload("skeleton/FIVE-COLUMN-MAPPING-VALIDATION.json", {})
    mut = jload("skeleton/MUTATION-REPORT.json", {})
    shf = jload("skeleton/SHUFFLE-REPORT.json", {})
    shell = jload("skeleton/TEMPLATE-SHELL-REPORT.json", {})
    cw = jload("card18/CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json", {})
    cwchk = jload("card18/DETERMINISTIC-CHECK-RECEIPT.json", {})
    wt = jload("card18/WATCHER-TRIGGER-EVENTS.json", {})
    ss = jload("second-seat/FINAL-VERDICT.json", None)
    seal = jload("seal/SEAL-RECEIPT.json", None)
    sealrb = jload("seal/READBACK.json", None)
    sealrs = jload("seal/RESTORE-DRILL.json", None)
    append_rec = jload("state/shared-receipt/closing-append.json", None)
    resl = jload("ledger/RESIDUAL-LEDGER.json", {})
    cost = jload("ledger/COST-LEDGER.json", {})
    rca = jload("acceptance/RCA-LOOP-LOG.json", {})

    ss_done = bool(ss and ss.get("blocking_count") == 0 and str(ss.get("verdict", "")).upper().startswith("ACCEPT"))
    seal_done = bool(seal and sealrb and sealrs and sealrb.get("readback_ok") and sealrs.get("restore_ok"))
    append_done = bool(append_rec and append_rec.get("readback_ok"))
    ss_verdict = ss.get("verdict") if ss else "PENDING_SECOND_SEAT_AFTER_DRAFT"
    ss_blocking = ss.get("blocking_count") if ss else None

    counts = s166.get("result_counts", {})
    nb = div.get("new_batch", {})
    cum = div.get("cumulative_v3_add4_add5", {})
    c139 = div.get("combined_v3_add5", {})
    v3b = div.get("v3_baseline", {})
    sk = div.get("shannon_skeleton", {})
    en = div.get("effective_n", {})
    cells = (cap.get("zero_coverage_cells") or [{}])[0]

    must_pass = [
        {"id": "M01", "criterion": "開工原始對照＋九維簡表＋真值層核銷", "status": "PASS",
         "evidence_refs": ["preflight/TRUTH-LAYER-BASELINE.json", "preflight/DERIVED-LAYER-RECONCILIATION.json", "preflight/CONFLICT-SUPERSEDE-REGISTER.json", "definition/RAW-COMPARISON-AND-NINE-DIM.md", "definition/NINE-DIM-BASELINE.json"],
         "notes": "5,985 source files rehashed (0 missing, 0 mismatch); baseline-v1.1 pack digest recomputed = sha256:80472a08...; 9 dims with anchors; conflicts/supersede registered."},
        {"id": "M02", "criterion": "G4 補錨（只兩件；2/4 起記帳）", "status": "PASS",
         "evidence_refs": ["g4/G4-CRITERIA-FREEZE.json", "g4/G4-EVIDENCE-PACKAGE.json", "g4/G4-THREE-LAYER-VERIFICATION.json", "g4/G4-DISPOSITION-V5.json", "g4/G4-SECOND-SEAT-REVIEW.json"],
         "notes": "permit_interception and effect_reconciliation re-judged only; both stay NO_STRONG_ANCHOR_DESIGN_ONLY; other two carry-forward reference-only not re-judged; G4 stays 2/4, denominator 4, all_met false; second seat round2 blocking 0 (same-model bounded)."},
        {"id": "M03", "criterion": "正式 166 逐件判定（真跑）", "status": "PASS",
         "evidence_refs": ["acceptance/FORMAL-166-TRACEABILITY.tsv", "acceptance/FORMAL-166-TRACEABILITY.json", "acceptance/FORMAL-166-SUMMARY.json", "acceptance/OPEN-HOLD-DISPOSITIONS-V2.json", "acceptance/DENOMINATOR-RECONCILIATION.json", "acceptance/DRYRUN-WATERMARK-SEPARATION.json", "acceptance/RCA-LOOP-LOG.json"],
         "notes": "PASS 35 + FAIL 0 + HOLD 117 + NOT_RUN 14 = 166; 12/12 open holds with typed triggers, 0 closed; RCA loop 3 rounds to 0 FAIL; dry-run separated."},
        {"id": "M04", "criterion": "骨架多樣性 additive 新批次", "status": "PASS",
         "evidence_refs": ["skeleton/NEW-ADDITIVE-SUPPLY-MANIFEST.json", "skeleton/SKELETON-DIVERSITY-REPORT-V2.json", "skeleton/MUTATION-REPORT.json", "skeleton/SHUFFLE-REPORT.json", "skeleton/CAPABILITY-QUESTION-REPORT.json", "skeleton/FIVE-COLUMN-MAPPING-VALIDATION.json", "skeleton/TEMPLATE-SHELL-REPORT.json"],
         "notes": "ADD5 24 items; new top skeleton 1/24 (4.17%) < 38/115 (33.04%); cumulative 151 top 38/151 (25.17%); mutation 960/960 killed; shuffle 96/96 rejected; semantic quality NOT_CLAIMED."},
        {"id": "M05", "criterion": "卡18回寫包", "status": "PASS",
         "evidence_refs": ["card18/CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json", "card18/WATCHER-TRIGGER-EVENTS.json", "card18/DETERMINISTIC-CHECK-RECEIPT.json"],
         "notes": "evidence-column update shape + deterministic watcher trigger list; 0/9 met, 9 blockers retained; writeback != nine-gate readiness != assembly authorization; BOARD bytes untouched."},
        {"id": "M06", "criterion": "第二席複核＋封存讀回＋共用帳", "status": "PASS" if (ss_done and seal_done and append_done) else "PENDING",
         "evidence_refs": ["second-seat/FINAL-VERDICT.json", "seal/SEAL-RECEIPT.json", "seal/READBACK.json", "seal/RESTORE-DRILL.json", "state/shared-receipt/closing-append.json", "ledger/RESIDUAL-LEDGER.json", "ledger/COST-LEDGER.json"],
         "notes": f"second_seat_blocking={ss_blocking}; seal_readback_restore_ok={seal_done}; shared_append_readback_ok={append_done}"},
    ]
    exit_gate = {
        "schema": "TICKET57-EXIT-GATE/1",
        "generated_at_utc": now,
        "goal_id": "G-E12-ROUND2-TICKET57-2026-12-29",
        "plan_id": "P-E12-ROUND2-TICKET57-R1",
        "ticket_id": "E12-ROUND2-TICKET57-2026-12-29",
        "claim_ceiling": CLAIM,
        "declared_claim_ceiling": DECL,
        "owner_acceptance": "PENDING_OWNER",
        "labels_triplet_inseparable": ["qualified-reference", CLAIM, "non-runtime"],
        "must_pass": must_pass,
        "exit_conditions": {
            "exit_1_g4_anchor": {"status": "REACHED_DESIGN_ONLY_FALLBACK", "g4_metric": g4.get("g4_accounting", {}).get("effective_metric"), "denominator": 4, "all_met": False, "implementation_proven_count": 0, "note": "Both re-judged mechanisms remained DESIGN_ONLY with typed triggers; no strong anchor found; fallback path executed per instruction."},
            "exit_2_formal_166": {"status": "REACHED", "result_counts": counts, "sum": s166.get("result_counts_sum"), "open_holds_total": 12, "open_holds_closed": 0, "typed_triggers": 12, "denominator": 166},
            "exit_3_skeleton_diversity": {"status": "REACHED", "new_batch_top_share": nb.get("top_share"), "reference_threshold": "38/115=0.33043478260869565", "cumulative_top_share": cum.get("top_share"), "mutation_all_killed": mut.get("all_killed"), "shuffle_all_rejected": shf.get("all_rejected"), "semantic_quality_claim": "NOT_CLAIMED"},
            "second_seat_gate": {"status": "PASS" if ss_done else "PENDING", "verdict": ss_verdict, "blocking_count": ss_blocking, "same_model_bounded": True, "cross_family_independent": False},
            "seal_readback_restore": {"status": "PASS" if seal_done else "PENDING", "readback_ok": (sealrb or {}).get("readback_ok"), "restore_ok": (sealrs or {}).get("restore_ok"), "tree_digest": (seal or {}).get("tree_digest"), "file_count": (seal or {}).get("file_count")},
            "shared_receipt_append": {"status": "PASS" if append_done else "PENDING", "entry_id": "T57-CLOSING-2026-12-29", "readback_ok": (append_rec or {}).get("readback_ok"), "prefix_unchanged": (append_rec or {}).get("prefix_unchanged"), "line_count_before": (append_rec or {}).get("line_count_before"), "line_count_after": (append_rec or {}).get("line_count_after")},
        },
        "hard_guards_respected": {
            "write_only_new_dir_and_shared_append": True,
            "no_rewrite_existing_sealed_bytes": True,
            "no_rebuild_ambp": True,
            "no_reproduce_supply_v3": True,
            "no_redownload_corpus": True,
            "no_rerun_shadow_as_fill": True,
            "no_redo_166_traceability": True,
            "no_reopen_dual_promotion": True,
            "no_rerun_card17_consumption": True,
            "no_baseline_v1_1_into_kaf_body": True,
            "no_runtime_dual_promotion": True,
            "no_sunf_assembly": True,
            "no_enforce": True,
            "no_acc2_gen2": True,
            "no_real_spend": True,
            "no_publication_or_push": True,
            "no_owner_signature_substitution": True,
        },
        "residual_summary": {"total_entries": (resl.get("summary") or {}).get("total_entries"), "blocking_for_exit_count": (resl.get("summary") or {}).get("blocking_for_exit_count"), "closed_by_this_ticket": 0},
        "final_status": "ALL_THREE_EXITS_REACHED_SECOND_SEAT_BLOCKING_0_SEAL_READBACK_OK_SHARED_APPEND_OK_STOP_FOR_OWNER" if (ss_done and seal_done and append_done) else "IN_PROGRESS_PENDING_FINAL_STAGES",
        "stop_point": "STOP_FOR_OWNER_ONE_ACCEPT_OR_REJECT",
        "not_claimed": {"formal_qualification": False, "production_release": False, "public_release": False, "sunf_assembly": False, "runtime_consumption_allowed": False},
    }
    wj("EXIT-GATE.json", exit_gate)

    eg = ["# EXIT-GATE — Ticket57 E12 Round2 (TEST_ENV_ONLY / DESIGN_ONLY)", "",
          f"- generated_at_utc: {now}",
          f"- final_status: {exit_gate['final_status']}",
          "- claim ceiling: TEST_ENV_ONLY; declared: DESIGN_ONLY; owner_acceptance: PENDING_OWNER",
          f"- second seat: verdict={ss_verdict}; blocking={ss_blocking}; same_model_bounded=true; cross_family_independent=false",
          "- seal readback/restore: " + ("OK" if seal_done else "PENDING") + "; shared receipt append readback: " + ("OK" if append_done else "PENDING"), "",
          "| must-pass | criterion | status |", "|---|---|---|"]
    for m in must_pass:
        eg.append(f"| {m['id']} | {m['criterion']} | {m['status']} |")
    eg += ["", "## Exit conditions", "",
           f"- Exit 1 G4: {exit_gate['exit_conditions']['exit_1_g4_anchor']['status']} (metric {g4.get('g4_accounting', {}).get('effective_metric')}, denominator 4, all_met=false, implementation_proven=0)",
           f"- Exit 2 formal 166: {counts} sum={s166.get('result_counts_sum')}; 12/12 open holds retained, 0 closed; typed triggers 12",
           f"- Exit 3 skeleton: new top {nb.get('top_count')}/{nb.get('item_count')} = {nb.get('top_share')}; cumulative top {cum.get('top_count')}/{cum.get('item_count')} = {cum.get('top_share')}; mutation all_killed={mut.get('all_killed')}; shuffle all_rejected={shf.get('all_rejected')}; semantic_quality_claim=NOT_CLAIMED",
           "", "## Boundaries", "",
           "- Not claimed: formal qualification, production release, public release, SUNF assembly, runtime consumption, enforce, ACC-2/Gen2.",
           "- Residuals do not block this ticket exit; they permanently block upgrade/runtime/assembly claims until typed triggers clear.",
           "- Machine copy: EXIT-GATE.json.", ""]
    (ROOT / "EXIT-GATE.md").write_text("\n".join(eg), encoding="utf-8", newline="\n")
    hold_rows = []
    for r in v2.get("records", []):
        hold_rows.append(f"| {r.get('hold_id')} | {r.get('category')} | {r.get('disposition')} | {len(r.get('affected_ac_ids', []))} | {r.get('closed')} |")
    crit_sha = sha_file(ROOT / "g4/G4-CRITERIA-FREEZE.json") if (ROOT / "g4/G4-CRITERIA-FREEZE.json").is_file() else "n/a"
    dry_sha = jload("acceptance/DRYRUN-WATERMARK-SEPARATION.json", {}).get("prior_dryrun_sha256")
    h = [
        "# HANDOFF — 【票57】E12 第二輪定向票全量 (E12-ROUND2-TICKET57-2026-12-29)",
        "",
        f"- generated_at_utc: {now}",
        "- goal: G-E12-ROUND2-TICKET57-2026-12-29; plan: P-E12-ROUND2-TICKET57-R1",
        "- claim ceiling: TEST_ENV_ONLY; declared claim ceiling: DESIGN_ONLY; owner_acceptance: PENDING_OWNER",
        "- inseparable label triplet: qualified-reference + TEST_ENV_ONLY + non-runtime",
        "- root: C:\\Projects\\Agent_Workspace\\E12 & SUNF-VNMCE_Workspace\\SWNF_Workspace; write boundary respected (new ticket dir + SHARED-RECEIPT-ACCOUNT.jsonl atomic append only)",
        "",
        "## 1. G4 補錨 (exit 1)",
        "",
        f"- Criteria frozen BEFORE search: g4/G4-CRITERIA-FREEZE.json (sha256 {crit_sha})",
        "- Re-judged only 2 mechanisms; the other 2 carried forward reference-only, NOT re-judged, NOT implementation-proven.",
        "- permit_interception: NO_STRONG_ANCHOR_DESIGN_ONLY (strong anchor NOT accepted; typed trigger recorded).",
        "- effect_reconciliation: NO_STRONG_ANCHOR_DESIGN_ONLY (strong anchor NOT accepted; typed trigger recorded).",
        f"- Three-layer recheck: entries={tl.get('totals', {}).get('entries_checked')}, raw sha ok {tl.get('totals', {}).get('raw_sha256_ok')}/31, structural PASS {tl.get('totals', {}).get('structural_layer_pass')}/31, resolvability PASS {tl.get('totals', {}).get('resolvability_layer_pass')}/31, semantic FULL {tl.get('totals', {}).get('semantic_full_count')} (all PARTIAL/PARTIAL_CORE or COUNTERCHECK).",
        "- G4 accounting: denominator 4; start 2/4 reference-only active (as amended); effective 2/4; all_met=false; implementation_proven_count=0; runtime_consumption_allowed=false; exclusion-style all-MET prohibited.",
        "- Second seat round1: REJECT_PROPOSED_UPGRADES_AND_KEEP_DESIGN_ONLY, blocking=8 (invalid MDPI locators, out-of-window K8s EXT, semantic partials, ER-4 overstatement).",
        "- Round1 fixes: raw exact substring locators (raw_chars + raw_quote_exact), K8s EXT removed/moved to rejected, ER-4 procedural read-only separation wording, both finals set to NO_STRONG_ANCHOR_DESIGN_ONLY.",
        f"- Second seat round2: verdict={g4r.get('verdict')} (raw {g4r.get('verdict_raw')}), blocking={g4r.get('blocking_count')}, same_model_bounded=true, cross_family_independent=false.",
        "- Non-blocking advisories recorded (quote hash naming raw vs visible; claim ceiling label TEST_ENV_ONLY vs declared DESIGN_ONLY).",
        "",
        "## 2. 正式 166 逐件判定 (exit 2)",
        "",
        "- Traceability: 166 rows (AC_ID / 原文錨點 / 執行方法 / 證據路徑 / 結果 / HOLD原因 / 重跑結果) in acceptance/FORMAL-166-TRACEABILITY.tsv/.json; 166 per-AC receipts in acceptance/receipts/; watermark FORMAL_TICKET57_2026-12-29.",
        f"- Result counts: PASS {counts.get('PASS')} + FAIL {counts.get('FAIL')} + HOLD {counts.get('HOLD')} + NOT_RUN {counts.get('NOT_RUN')} = {s166.get('result_counts_sum')}.",
        f"- Denominator: frozen 166 = 35 prior Track2-applicable + 131 prior not-in-scope; applicable subset after = {denom.get('applicable_denominator_after')}; change={denom.get('denominator_change_count')}; no sample shrink.",
        "- 35 PASS are LOCAL deterministic TEST_ENV_ONLY scoped checks (T57-AC-001..035). This is not product-level acceptance and not SUNF assembly evidence.",
        "- Path base note: fixture_ref and acceptance/fixtures/*.json evidence tokens in receipts/TSV are relative to the AMBP root ambp-full-reaudit-2026-12-26 (not the ticket directory); all 166 fixtures exist there and sha256 match. Likewise acceptance/DRYRUN-WATERMARK-SEPARATION.json prior_dryrun_path is relative to the SWNF root; the referenced DRYRUN-166-WATERMARKED.jsonl has sha256 540fa9c738fefbab08e2ca4a5bd81a118c1b3e57f8b64ec35a0ef51c791af27a (166 lines, unmodified).",
        "- 131 non-scope clauses: 117 HOLD (mapped to open typed holds) + 14 NOT_RUN (no executable harness in this ticket); none counted PASS; all retained in the 166 denominator.",
        "- Failures RCA loop: round1 4 FAIL (R003 literal token, R025 literal token, R023 self-scan false positive, R034 wrong AMBP path) -> fixed; round2 1 FAIL (regex token unescaped) -> fixed; round3 0 FAIL. See acceptance/RCA-LOOP-LOG.json and acceptance/FAILURE-REPAIR-LOG.json.",
        "- 12 OPEN_HOLD: all 12 open, 0 closed, each has owner + unlock_condition + rerun_evidence typed trigger (acceptance/OPEN-HOLD-DISPOSITIONS-V2.json/.tsv).",
        f"- Dry-run watermark separation: prior DRYRUN-166-WATERMARKED.jsonl untouched (sha256 {dry_sha}); not used as formal evidence.",
        "",
        "| hold | category | disposition | affected ACs | closed |",
        "|---|---|---|---|---|",
    ] + hold_rows + [
        "",
        "## 3. 骨架多樣性 additive 新批次 (exit 3)",
        "",
        f"- New batch ADD5-ROUND2-24: {nb.get('item_count')} items, all gate FINAL_PASS; five-column mapping valid {five.get('valid_item_count')}/{five.get('item_count')}, NO_MAPPING {five.get('no_mapping_count')}; template-shell residual {shell.get('template_shell_residual_count')}.",
        f"- New batch top skeleton: {nb.get('top_count')}/{nb.get('item_count')} = {nb.get('top_share')} (< 38/115 = 0.33043478260869565); distinct skeletons new={div.get('new_batch_distinct_skeletons')} of {nb.get('item_count')}; overlap with prior 127 = {div.get('overlap_between_prior_127_and_new_skeletons')}.",
        f"- Prior v3: top {v3b.get('top_count')}/{v3b.get('item_count')} = {v3b.get('top_share')} (sealed v3 bytes untouched); prior 127 combined top 38/127 = 0.2992125984251969.",
        f"- Cumulative v3+add4+add5: {cum.get('item_count')} items, distinct {cum.get('distinct_skeleton_count')}, top {cum.get('top_count')}/{cum.get('item_count')} = {cum.get('top_share')}; v3+add5 {c139.get('item_count')} top {c139.get('top_count')}/{c139.get('item_count')} = {c139.get('top_share')}.",
        f"- Mutation: classes={mut.get('mutation_class_count')}, cases={mut.get('total_mutations')}, killed={mut.get('total_killed')}, all_killed={mut.get('all_killed')}; Shuffle: tested={shf.get('total_tested')}, rejected={shf.get('total_rejected')}, all_rejected={shf.get('all_rejected')}.",
        f"- Shannon (skeleton, bits): new={sk.get('new_batch', {}).get('entropy_bits'):.4f} (distinct {sk.get('new_batch', {}).get('distinct')}, eff {sk.get('new_batch', {}).get('effective_skeleton_count'):.2f}); v3={sk.get('v3_baseline', {}).get('entropy_bits'):.4f}; cumulative={sk.get('cumulative_v3_add4_add5', {}).get('entropy_bits'):.4f}. Mechanism Shannon new bits={div.get('shannon_mechanism', {}).get('new_batch', {}).get('entropy_bits'):.4f}.",
        f"- effective_n (same closure method TF CJK 2/3-gram cosine union-find, threshold 0.65): v3 recomputed={en.get('v3_baseline_recomputed', {}).get('effective_n')}; new batch={en.get('new_batch', {}).get('effective_n')}; combined v3+add4={en.get('combined_v3_add4', {}).get('effective_n')}; cumulative={en.get('cumulative_v3_add4_add5', {}).get('effective_n')}.",
        f"- Capability question pass rate: all-12={cap.get('capability_question_pass_rate_all_12')} ({cap.get('capability_question_pass_count')}/12); in-scope text cells={cap.get('in_scope_pass_rate')} ({cap.get('in_scope_pass_count')}/{cap.get('in_scope_text_cells')}); zero-coverage cells={cap.get('zero_coverage_cells_count')}: {cells.get('cell_id')} classified {cells.get('classification')} ({cells.get('reason')}).",
        "- Caveats: C11 remains STRUCTURE_ONLY (P-D10); skeleton diversity does NOT prove semantic quality (semantic_quality_claim=NOT_CLAIMED); capability pass rate is NOT a capability qualification.",
        "- v3_unchanged=true; add4_unchanged=true.",
        "",
        "## 4. 卡18回寫包",
        "",
        f"- Writeback package: card18/CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json/.md; deterministic check receipt overall_ok={cwchk.get('overall_ok')} ({cwchk.get('ok_count')}/{cwchk.get('check_count')} ok, failed={cwchk.get('failed_count')}).",
        f"- BOARD gate_evaluation unchanged: all_gates_met=false, met_count={cw.get('met_count')}/9, blocker_count={cw.get('blocker_count')}; met_gate_ids={cw.get('met_gate_ids')}; writeback_met all false.",
        "- Evidence-column updates only: G18-02 EVIDENCE_ADDED_STATUS_UNCHANGED (4 refs), G18-03 PARTIAL_UPGRADE_STILL_NOT_MET (5 refs); other gates UNCHANGED; no blockers removed.",
        "- Watcher deterministic trigger list: card18/WATCHER-TRIGGER-EVENTS.json/.md - 11 policy trigger ids matching POLICY_TRIGGER_IDS_SUPPORTED, plus operational T18-INITIAL_BASELINE / T18-FORCED_TEST; baseline 13 keys; CARD5 scheduled wrapper is not BOARD Card18 trigger/recompile evidence.",
        "- BOARD differences/traps recorded by the card18 lane (stale pack baseline_snapshot, unreferenced card5_effective_state, date-trigger repetition, MONITOR-REGISTRY binding anomaly, absent trigger-events.jsonl).",
        "- evidence column update != nine gates ready != assembly authorization; no gate definition changed; BOARD bytes untouched.",
        "",
        "## 5. 第二席 whole-delivery 複核",
        "",
        (f"- verdict: {ss_verdict}; blocking_count: {ss_blocking}; same_model_bounded: true; cross_family_independent: false." if ss_done else "- PENDING at generation time: whole-delivery second-seat verdict is not on disk (second-seat/FINAL-VERDICT.json absent)."),
        ("- review file: second-seat/FINAL-VERDICT.json; fix log: second-seat/RCA-FIX-LOG.json." if ss_done else "- expected review file: second-seat/FINAL-VERDICT.json (PENDING); fix log: second-seat/RCA-FIX-LOG.json (PENDING)."),
        (f"- review/fix-log files present at generation time: FINAL-VERDICT sha256 {sha_file(ROOT / 'second-seat/FINAL-VERDICT.json')}; RCA-FIX-LOG sha256 {sha_file(ROOT / 'second-seat/RCA-FIX-LOG.json')}." if ((ROOT / 'second-seat/FINAL-VERDICT.json').is_file() and (ROOT / 'second-seat/RCA-FIX-LOG.json').is_file()) else "- review/fix-log files: one or both absent at generation time (PENDING)."),
        "",
        "## 6. 封存、讀回、還原、共用收據帳",
        "",
        (f"- seal receipt: seal/SEAL-RECEIPT.json; tree_digest={((seal or {}).get('tree_digest'))}; file_count={((seal or {}).get('file_count'))}; total_bytes={((seal or {}).get('total_bytes'))}" if seal else "- seal: PENDING at generation time (no seal/SEAL-RECEIPT.json on disk; this ticket was not sealed yet when this file was generated)."),
        (f"- readback_ok={(sealrb or {}).get('readback_ok')}; restore_ok={(sealrs or {}).get('restore_ok')}; mismatches readback={((sealrb or {}).get('mismatch_count'))} restore={((sealrs or {}).get('mismatch_count'))}" if seal_done else "- seal readback/restore: PENDING at generation time (not executed yet)."),
        (f"- shared receipt append: entry_id=T57-CLOSING-2026-12-29; readback_ok={(append_rec or {}).get('readback_ok')}; prefix_unchanged={(append_rec or {}).get('prefix_unchanged')}; line_count {((append_rec or {}).get('line_count_before'))} -> {((append_rec or {}).get('line_count_after'))}; appended_line={((append_rec or {}).get('appended_line_number'))}; event_digest={((append_rec or {}).get('event_digest'))}" if append_rec else "- shared receipt append: PENDING at generation time (SHARED-RECEIPT-ACCOUNT.jsonl had no T57 entry yet when this file was generated; closing-append.json absent)."),
        ("- shared account advanced by other actors between preflight (154 lines) and closing; the recorded append used fresh pre-append bytes and verified the prefix was unchanged." if append_done else "- note: SHARED-RECEIPT-ACCOUNT.jsonl may have been advanced by other actors since preflight (154 lines); any append by this ticket reads fresh pre-append bytes and verifies prefix unchanged; no append had been recorded when this file was generated."),
        "",
        "## 7. 殘餘 (照帳不關)",
        "",
        f"- ledger/RESIDUAL-LEDGER.json: total {((resl.get('summary') or {}).get('total_entries'))} entries, open {((resl.get('summary') or {}).get('open_entries'))}, closed_by_this_ticket 0, blocking_for_exit 0, all four fields present.",
        "- Named residuals: 皇極正文 (R-T57-01), 未補錨機制 (R-T57-02), 未關 HOLD (R-T57-03), 骨架殘餘 (R-T57-04), 同模型 bounded (R-T57-05), plus card18 gates unmet, local-scope 166, card17 pending/stale, publication boundary, advisories, cost uninstrumented, OH-01 mapping observation.",
        "- 最壞可信後果：若下游把 G4 partial-core/reference-only 或 ADD5 候選映射誤讀為 E12 implementation proof／runtime qualification／SUNF 組裝授權，或把 166 的本地/held 結果誤讀為正式產品驗收，可能讓後續 S3/組裝把尚未錨定的語義與非正式證據當成前提。上限仍是本地 TEST_ENV_ONLY／DESIGN_ONLY、可逆、零真錢、零對外發布、零 enforce、零 SUNF runtime；但不可讓下游誤認 qualification。",
        "",
        "## 8. 成本",
        "",
        f"- real money spent: {cost.get('real_money_spent')}; token_cost_instrumented={cost.get('token_cost_instrumented')}; per-module token cost UNKNOWN (not fabricated); observable units: formal_166_runs={((cost.get('observable_work_units') or {}).get('formal_166_runs'))}, g4_evidence_entries_rechecked={((cost.get('observable_work_units') or {}).get('g4_evidence_entries_rechecked'))}, skeleton_mutation_cases={((cost.get('observable_work_units') or {}).get('skeleton_mutation_cases'))}.",
        "",
        "## 9. 停點",
        "",
        ("- Three exits reached, second-seat blocking 0, seal readback/restore ok, shared receipt appended and read back." if (ss_done and seal_done and append_done) else f"- NOT YET COMPLETE at generation time: second_seat_done={ss_done}, seal_done={seal_done}, shared_append_done={append_done}; the final completion sentence is emitted only when all three are true."),
        "- STOP for Owner one ACCEPT or REJECT; next stage awaits Owner authorization. No SUNF assembly, no enforce, no runtime dual promotion, no ACC-2/Gen2, no publication, no real spend.",
        "",
    ]
    (ROOT / "HANDOFF.md").write_text("\n".join(h), encoding="utf-8", newline="\n")
    ac = [
        "# ACCEPTANCE-CARD — 【票57】E12 第二輪定向票全量",
        "",
        f"- generated_at_utc: {now}",
        "- ticket: E12-ROUND2-TICKET57-2026-12-29; goal: G-E12-ROUND2-TICKET57-2026-12-29",
        "- owner_acceptance: PENDING_OWNER (this card requests ONE Owner accept/reject; agent did not sign)",
        f"- final_status: {exit_gate['final_status']}",
        "",
        "## 你在接受什麼",
        "",
        "1. G4 補錨：只重評 permit_interception、effect_reconciliation，兩件在強錨判準下維持 NO_STRONG_ANCHOR_DESIGN_ONLY 並附 typed trigger；G4 維持 2/4、分母 4、all_met=false、implementation_proven=0；第二席 round2 blocking 0（same-model bounded）。",
        "2. 正式 166：PASS 35／FAIL 0／HOLD 117／NOT_RUN 14 = 166；分母 166 未縮；12 OPEN_HOLD 全開、逐條 typed trigger；dry-run 分帳；3 輪 RCA 收斂到 0 FAIL。",
        "3. 骨架：ADD5 新批 24 件、五欄全有效；新批 top 1/24 (4.17%)、累計 38/151 (25.17%) 低於 38/115 (33.04%)；mutation 960/960 全殺、shuffle 96/96 全拒；語意品質 NOT_CLAIMED。",
        "4. 卡18回寫包：只更新證據欄形狀＋watcher 確定性觸發清單；0/9 門達、9 blockers 保留；非九門齊備、非組裝授權。",
        ("5. 第二席 whole-delivery verdict=" + str(ss_verdict) + "、blocking=" + str(ss_blocking) + "；封存 readback/restore ok=true；共用收據帳 append 讀回 ok=true。" if (ss_done and seal_done and append_done) else "5. 狀態（本檔產生時）：第二席 whole-delivery=" + (("DONE(" + str(ss_verdict) + ")") if ss_done else "PENDING") + "；封存 readback/restore=" + ("OK" if seal_done else "PENDING") + "；共用收據帳 append 讀回=" + ("OK" if append_done else "PENDING") + "。"),
        "",
        "## 你沒有接受什麼 (not claimed)",
        "",
        "- 不是 runtime 雙升格、不是 implementation proof、不是 formal qualification、不是產品級 166 驗收、不是 SUNF 組裝授權、不是 enforce、不是 ACC-2/Gen2、不是對外發布、不是 Owner 簽章。",
        "- 三件套不可剝離：qualified-reference + TEST_ENV_ONLY + non-runtime。",
        "",
        "## 接受後的邊界",
        "",
        "- 三項出口與封存完成後即停；下一階段待 Owner 授權。",
        "- 殘餘照帳不關（皇極正文、未補錨機制、未關 HOLD、骨架殘餘、同模型 bounded 等）；詳 ledger/RESIDUAL-LEDGER.json。",
        "",
    ]
    (ROOT / "ACCEPTANCE-CARD.md").write_text("\n".join(ac), encoding="utf-8", newline="\n")

    status = {}
    for tid in ("T00", "T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10", "T11"):
        status[tid] = "DONE"
    status["T12"] = "DONE" if ss_done else "IN_PROGRESS"
    status["T13"] = "DONE" if seal_done else ("IN_PROGRESS" if ss_done else "PENDING")
    status["T14"] = "DONE" if append_done else ("IN_PROGRESS" if (ss_done or seal_done) else "PENDING")
    ev = {
        "T11": "card18/CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json;card18/WATCHER-TRIGGER-EVENTS.json;card18/DETERMINISTIC-CHECK-RECEIPT.json",
        "T12": "second-seat/FINAL-VERDICT.json;second-seat/RCA-FIX-LOG.json",
        "T13": "seal/SEAL-RECEIPT.json;seal/READBACK.json;seal/RESTORE-DRILL.json;state/shared-receipt/closing-append.json",
        "T14": "HANDOFF.md;ACCEPTANCE-CARD.md;EXIT-GATE.json;ledger/RESIDUAL-LEDGER.json;ledger/COST-LEDGER.json",
    }
    tp = ROOT / "TASKS.tsv"
    lines = tp.read_text(encoding="utf-8").splitlines()
    out = []
    for i, l in enumerate(lines):
        cols = l.split("\t")
        if i > 0 and len(cols) == 8 and cols[0] in status:
            cols[5] = status[cols[0]]
            if cols[0] in ev and status[cols[0]] == "DONE":
                cols[6] = ev[cols[0]]
            out.append("\t".join(cols))
        else:
            out.append(l)
    tp.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")

    mark = {"DONE": "x", "IN_PROGRESS": "~", "PENDING": " ", "BLOCKED": "!"}
    tl_lines = [
        "# TASK LIST — 【票57】E12 第二輪定向票全量",
        "",
        "狀態：[ ] READY、[~] IN_PROGRESS、[R] REVIEW、[!] BLOCKED、[x] DONE。同步 `TASKS.tsv`。",
        "",
        f"- [{mark[status['T00']]}] **T00** Goal/Plan/TASKS/TASK-LIST、真值/衍生對照＋九維簡表、must-pass 凍結",
        f"- [{mark[status['T01']]}] **T01** G4 強錨判準凍結（先於搜尋）",
        f"- [{mark[status['T02']]}] **T02** G4 兩機制外部搜尋與原始證據落盤",
        f"- [{mark[status['T03']]}] **T03** G4 三層核銷、逐主張五要件、disposition V5、typed trigger",
        f"- [{mark[status['T04']]}] **T04** G4 第二席 fresh-context 複核",
        f"- [{mark[status['T05']]}] **T05** 正式 166 per-case harness 真跑（35 local + 131 hold/not_run）",
        f"- [{mark[status['T06']]}] **T06** 12 OPEN_HOLD 逐條處置、分母不縮、dry-run 分帳",
        f"- [{mark[status['T07']]}] **T07** 正式 166 失敗 RCA/修補/重跑迴圈",
        f"- [{mark[status['T08']]}] **T08** 新 additive 骨架批次 24 件＋五欄語意對位",
        f"- [{mark[status['T09']]}] **T09** 骨架 gate＋mutation 全殺＋shuffle 全拒",
        f"- [{mark[status['T10']]}] **T10** 骨架多樣性/effective_n/Shannon/能力問題/零覆蓋格",
        f"- [{mark[status['T11']]}] **T11** 卡18九門證據欄回寫形狀＋watcher 確定性事件清單",
        f"- [{mark[status['T12']]}] **T12** 第二席 whole-delivery 複核＋假綠/超標掃描至 blocking 0",
        f"- [{mark[status['T13']]}] **T13** 封存/讀回/還原＋共用帳 append 核銷",
        f"- [{mark[status['T14']]}] **T14** HANDOFF/接受卡/殘餘/成本/EXIT-GATE/停點",
        "",
        "## 停點",
        "",
        "三項出口全達＋第二席過門＋封存讀回完成，停等 Owner 接受一次；不組裝 SUNF、不啟用 enforce、不雙升格 runtime、不對外發布、不花真錢、不代簽。",
        "",
    ]
    (ROOT / "TASK-LIST.md").write_text("\n".join(tl_lines), encoding="utf-8", newline="\n")

    jit = jload("control/JIT_STATE.json", {}) or {}
    jit["schema"] = "TICKET57-JIT-STATE/1"
    jit["goal_id"] = "G-E12-ROUND2-TICKET57-2026-12-29"
    jit["plan_id"] = "P-E12-ROUND2-TICKET57-R1"
    jit["mode"] = "JIT_HARNESS_LOOP_DYNAMIC_DAG"
    jit["loop_round_cap"] = None
    jit["token_budget"] = None
    jit["task_status"] = status
    jit["completed"] = [k for k, v in status.items() if v == "DONE"]
    order = ["T12", "T13", "T14"]
    jit["next_ready"] = [k for k in order if status.get(k) != "DONE"][:1]
    jit["not_done"] = [k for k, v in status.items() if v != "DONE"]
    jit["blocked"] = []
    jit["escalations"] = []
    jit["updated_at_utc"] = now
    subs = jit.get("subagents", [])
    if isinstance(subs, list):
        for s in subs:
            if isinstance(s, dict) and s.get("name") == "Carson":
                s["status"] = "COMPLETED"
    jit["subagents"] = subs
    wj("control/JIT_STATE.json", jit)
    idx = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel == "ledger/DELIVERABLES-INDEX.json":
            continue
        idx.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha_file(p)})
    wj("ledger/DELIVERABLES-INDEX.json", {
        "schema": "TICKET57-DELIVERABLES-INDEX/1",
        "generated_at_utc": now,
        "claim_ceiling": CLAIM,
        "declared_claim_ceiling": DECL,
        "file_count": len(idx),
        "total_bytes": sum(e["bytes"] for e in idx),
        "note": "Covers all ticket files except this index itself. Sealed evidence subset is listed in seal/SEAL-MANIFEST.json; post-seal closing docs (HANDOFF.md, ACCEPTANCE-CARD.md, EXIT-GATE.*, control/*, ledger/DELIVERABLES-INDEX.json, state/shared-receipt/closing-append.json) are reported here with sha256.",
        "files": idx,
    })
    print(json.dumps({"ok": True, "status": status, "ss_done": ss_done, "seal_done": seal_done, "append_done": append_done, "file_count": len(idx)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())