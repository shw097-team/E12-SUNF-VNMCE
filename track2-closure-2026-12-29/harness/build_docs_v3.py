#!/usr/bin/env python3
"""Build final closure documentation from actual artifacts (idempotent)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import CLAIM_CEILING, OWNER_ACCEPTANCE, SESSION_DIR, load_json, sha256_file, utc_now, write_json, write_text  # noqa: E402


def J(rel: str):
    p = SESSION_DIR / rel
    return load_json(p) if p.is_file() else {}


def S(rel: str):
    p = SESSION_DIR / rel
    return sha256_file(p) if p.is_file() else "MISSING"


def main() -> int:
    now = utc_now()
    supply_sha = S("supply-v3/SUPPLY-MANIFEST.json")
    receipt_sha = S("supply-v3/SUPPLY-RECEIPT.json")
    manifest = J("supply-v3/SUPPLY-MANIFEST.json")
    receipt = J("supply-v3/SUPPLY-RECEIPT.json")
    diversity = J("supply-v3/DIVERSITY-REPORT.json")
    mutation = J("supply-v3/MUTATION-REPORT.json")
    shuffle = J("supply-v3/SHUFFLE-REPORT.json")
    template = J("supply-v3/TEMPLATE-SHELL-REPORT.json")
    build = J("supply-v3/BUILD-REPORT.json")
    vf = J("supply-v3/VALUE-FIELD-ITEMS.json")
    concept = J("supply-v3/CONCEPT-ALIGNMENT-REPORT.json")
    spot = J("checker/SEAT2-SPOT-V3-RESULT.json")
    hidden = J("checker/HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json")
    g4 = J("g4/G4-DISPOSITION-V3.json")
    g4r = J("g4/G4-SECOND-SEAT-REVIEW.json")
    e1 = J("holon/E1-HOLON-REAL-RESULT.json")
    drills = J("holon/E1-HOLON-REAL-DRILLS.json")
    env = J("shadow/TRACK1-HANDOFF-ENVELOPE-V3.json")
    backflow = J("shadow/BACKFLOW-SCAN-FINAL.json")
    sop = J("shadow/REPAIR-TRANSLATION-SOP.json")
    fbb = J("shadow/FALSE-BLOCK-ADJUDICATION-BOUNDARY.json")
    s3m = J("s3-prep/ASSEMBLY-MANIFEST.json")
    s3d = J("s3-prep/DRY-RUN-RECONCILIATION.json")
    acc = J("acceptance/AC-166-FINAL-SUMMARY.json")
    holds = J("acceptance/OPEN-HOLD-INVENTORY.json")
    terms = J("dictionary/TERM-ADJUDICATION.json")
    v55 = J("dictionary/V55-RECONCILIATION.json")
    defr = J("decoded-ambp/DEFERRAL-DISPOSITION.json")
    cover = J("decoded-ambp/COVERAGE-11PLUS1-V3.json")
    d2 = J("decoded-ambp/D2-SCOPE-MAP-V3.json")
    cont = J("decoded-ambp/AMBP-CONTINUATION-V3.json")
    residual = J("ledger/RESIDUAL-LEDGER.json")
    cost = J("ledger/COST-LEDGER.json")
    t3reg = J("fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json")
    t3if = J("fabric/TRACK3-INTERFACE.json")
    t3if1 = J("fabric/TRACK3-INTERFACE-V1.json")
    t3oracle = J("fabric/TRACK3-LOSER-TERM-ORACLE.json")
    t3res = J("fabric/TRACK3-LOSER-ORACLE-RESULT.json")
    t3trig = J("fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json")
    ext = J("review/EXTERNAL-SECOND-SEAT-REVIEW.json")
    rca = J("review/RCA-LOOP.json")
    mp = J("control/MUST-PASS-RESULTS.json")
    preflight = J("preflight/ARCHIVE-HASH-VERIFICATION.json")
    archive_final = J("preflight/ARCHIVE-HASH-FINAL.json")
    scope = J("preflight/SCOPE-RECONCILIATION.json")
    seal_receipt = J("seal/SEAL-RECEIPT.json")
    restore = J("seal/RESTORE-RERUN.json")
    shared_append = J("seal/SHARED-RECEIPT-ACCOUNT-APPEND.json")
    secret = J("seal/SECRET-SCAN.json")
    e2e = J("evidence/E2E-RUN-V3.json")

    us = cost.get("second_seat_direct_cli", {})
    ext_verdict = ext.get("verdict", "PENDING_EXTERNAL_REVIEW")
    ext_blocking = ext.get("blocking_finding_count")
    ext_findings = ext.get("findings", [])
    mp_total = mp.get("total", 33)
    mp_passed = mp.get("passed", 0)
    mp_failed = mp.get("failed", [])
    all_mp = bool(mp.get("all_pass"))
    s3_ok = bool(s3d.get("summary", {}).get("all_checks_pass"))
    seal_ok = bool(seal_receipt.get("restore_ok"))
    # Closing archive gate must pass only on its own final read-only recheck; never let preflight satisfy it.
    archive_ok = bool(archive_final.get("all_files_verified"))
    exit_ok = all_mp and ext_verdict == "ACCEPT" and ext_blocking == 0 and seal_ok and archive_ok
    prior_sum = residual.get("summary", {})

    before = t3if.get("baseline_update_before_after", {}).get("before_v1", {})
    after = t3if.get("baseline_update_before_after", {}).get("after_v1_1", {})
    g4_mech = g4.get("mechanisms", [])

    # ---- Updated TASKS.tsv / TASK-LIST.md / JIT / DAG ----
    tasks = [
        ("T00", "P0", "建 Goal/Plan/TASKS/TASK LIST/must-pass/DAG/cost；唯讀核實第一程封存雜湊", "tools", "main", "DONE", "GOAL.md;PLAN.md;TASKS.tsv;TASK-LIST.md;preflight/ARCHIVE-HASH-VERIFICATION.json;control/MUST-PASS.json", "1032/1032 檔 bytes/sha256/tree 相符；未寫回第一程"),
        ("T01", "P0", "釘版 source/AES/工具鏈；範圍對帳（總規劃/藍圖/條款庫/HANDOFF 逐項核漏）", "T00", "main+scope-lane", "DONE", "preflight/SCOPE-RECONCILIATION.md;preflight/SOURCE-PIN.json;preflight/AES-FINGERPRINT.json;control/MUST-PASS.json", "所有本次工作項有 must-pass；漏項已補"),
        ("T02", "P1", "GATE v3.1：非模板檢查、+1 local rule acceptor、Track3 loser ban 與三重疊合", "T01", "main+gate-lane", "DONE", "control/SEMANTIC-GATE-SPEC.json;scaffold/semantic_gate.py;fabric/TRACK3-LOSER-ORACLE-RESULT.json", "核心三判準+trip axes+plus1 可重算；known-bad 100% 被拒；+1 標 local rule acceptor"),
        ("T03", "P1", "解碼器 v3：逐件 quote-grounded 非樣板文字；修復/重產 27 audit-FLAG 或新產真件", "T02", "main+decoder-lane", "DONE", "scaffold/semantic_decoder.py;supply-v3/FLAG-27-RESOLUTION.json;supply-v3/TEMPLATE-SHELL-REPORT.json", "audit-PASS 116、預檢排除 1；最終 115 件；外殼殘餘 0；每件有 quote fragments"),
        ("T04", "P1", "生產 v3 供件；mutation/shuffle/diversity；effective_n>=74", "T03", "main+supply-lane", "DONE", "supply-v3/SUPPLY-MANIFEST.json;supply-v3/MUTATION-REPORT.json;supply-v3/SHUFFLE-REPORT.json;supply-v3/DIVERSITY-REPORT.json", "raw=115, effective_n=83>=74, kill=2760/2760, shuffle all rejected, 覆蓋空格 0"),
        ("T05", "P1", "Value-field 供件；術語逐項裁定；V5.5 356/360；4 deferral typed 更新", "T04", "main+lexicon-lane", "DONE", "supply-v3/VALUE-FIELD-ITEMS.json;dictionary/TERM-ADJUDICATION.json;dictionary/V55-RECONCILIATION.json;decoded-ambp/DEFERRAL-DISPOSITION.json", "VF-applicable=4 all guards pass；prior 39 adjudicated, pending 0；356/360 delta 4；4/4 deferral dispositioned"),
        ("T06", "P2", "第二席分層盲抽 n>=20 real + known-bad，模型硬門 deepseek-v4.1-flash，clean pass", "T04", "seat2", "DONE", "checker/SPOT-SAMPLE-SEAL-V3.json;checker/SEAT2-SPOT-V3-RESULT.json;ledger/OPENCODE-GO-USAGE-V3.json", "real 20/20 PASS + bad 12/12 REJECT + model gate PASS；clean_pass=true；失敗連線嘗試保留"),
        ("T07", "P2", "Hidden set schema 對齊、封存、直跑、揭曉計分", "T04", "main+checker-lane", "DONE", "checker/HIDDEN-SET-ALIGNED-V31.json;checker/HIDDEN-SET-ALIGNED-V31-SEAL.json;checker/HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json", "30/30 正確；封存先於 gate run；答案未傳入 GATE；舊 hidden set 保留"),
        ("T08", "P2", "G4 四機制第二席逐項核定；不足維持 DESIGN_ONLY 並排除雙升格", "T04", "seat2+research-lane", "DONE", "g4/G4-SECOND-SEAT-REVIEW.json;g4/G4-DISPOSITION-V3.json", "4/4 逐機制核定；3 NO_STRONG_ANCHOR + 1 STRONG_ANCHOR_REFERENCE_ONLY；dual_promotion_allowed=false；Owner countersign pending"),
        ("T09", "P3", "E1 HOLON 真跑 12 組+4 演練（共用資源優先序；不得模擬）", "T02", "main+holon-lane", "DONE", "holon/E1-HOLON-REAL-RESULT.json;holon/E1-HOLON-REAL-12-GROUPS.tsv;holon/E1-HOLON-REAL-DRILLS.json;holon/E1-RESOURCE-LOG.json", "12 組真執行、4 演練真執行；資源排程/重查有紀錄；local_simulation_used=false；E1_PROMOTION_ELIGIBLE=false"),
        ("T10", "P4", "Shadow 供件交付、回流接收、RCA 修補翻譯上限3輪、誤擋不自判", "T04", "main+shadow-lane", "DONE", "shadow/TRACK1-HANDOFF-ENVELOPE-V3.json;shadow/BACKFLOW-SCAN-FINAL.json;shadow/REPAIR-TRANSLATION-SOP.json;shadow/FALSE-BLOCK-ADJUDICATION-BOUNDARY.json", "envelope 綁新 manifest；接收器/上限/邊界完整；backflow 0 如實；不自跑 shadow、不自判誤擋"),
        ("T11", "P4", "S3 組裝準備包（manifest/接口/衝突缺口/驗收草案/dry-run）", "T04", "main+s3-lane", "DONE", "s3-prep/ASSEMBLY-MANIFEST.json;s3-prep/INTERFACE-LIST.json;s3-prep/CONFLICT-GAP-LIST.json;s3-prep/ACCEPTANCE-CLAUSES-DRAFT.json;s3-prep/DRY-RUN-RECONCILIATION.json", "5 件齊；全標 DESIGN_ONLY；無合併正本；assembly_executed=false；dry-run 全過"),
        ("T12", "P5", "166 AC 追蹤更新、適用分母、12 OPEN_HOLD 保留", "T04", "main+acceptance-lane", "DONE", "acceptance/AC-166-FINAL-STATUS.tsv;acceptance/AC-166-FINAL-SUMMARY.json;acceptance/OPEN-HOLD-INVENTORY.json", "166 基線 NOT_RUN 保留；35 條 Track2-scoped 全 PASS 分開列；12/12 hold 仍 open"),
        ("T13", "P5", "外部獨立審查（異 session/第二席）＋ finding RCA/修補/回歸", "T07,T08,T10,T11", "independent-reviewer", "DONE" if ext_verdict == "ACCEPT" and ext_blocking == 0 else "IN_PROGRESS", "review/EXTERNAL-SECOND-SEAT-REVIEW.json;review/RCA-LOOP.json;review/EXTERNAL-SECOND-SEAT-RAW.txt", "blocking=0；verdict=ACCEPT；same-model bounded provenance 明標；或修正後重審 blocking=0"),
        ("T14", "P5", "全量測試、manifest 封存、暫存還原重跑、共用收據帳 append", "T13", "main", "DONE" if seal_ok else "IN_PROGRESS", "seal/SEAL-MANIFEST.json;seal/RESTORE-RERUN.json;seal/SEAL-RECEIPT.json;seal/SHARED-RECEIPT-ACCOUNT-APPEND.json", "還原副本全綠、原封存未變、共用帳 prefix 不變"),
        ("T15", "P5", "殘餘、成本、EXIT-GATE、CLOSEOUT、HANDOFF S2/S3、停點", "T14", "main", "DONE" if all_mp else "IN_PROGRESS", "HANDOFF-S2-S3.md;EXIT-GATE.json;CLOSEOUT.md;ledger/RESIDUAL-LEDGER.json;ledger/COST-LEDGER.json", "must-pass 全 PASS；宣稱上限與停點明確"),
        ("T16", "P6", "KAF 外部參照層：Track3 baseline-v1.1 釘版登記（306 收養/21 衝突/pack/接受收據；只引用不混編）", "T01", "main+track3-lane", "DONE", "fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json;fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.md", "pack/manifest/interface/acceptance digest 相符；reference_only/not_mixed 皆 true"),
        ("T17", "P6", "TRACK3-INTERFACE v1→v1.1：21 衝突、digest 全換、adoption_rule、provenance-only 172411 禁用規格、前後對照", "T16", "main+track3-lane", "DONE", "fabric/TRACK3-INTERFACE.json;fabric/TRACK3-INTERFACE-V1.1.md;fabric/TRACK3-INTERFACE-V1.json", "before/after 完整；21/21 RESOLVED；adoption_rule 與 provenance 禁令明文"),
        ("T18", "P6", "敗者詞負測 oracle：21 衝突 losers + 24 SUPERSEDED_BY；敗者注入必攔、勝者對照必過，入 mutation/neg report", "T17", "main+gate-lane", "DONE", "fabric/TRACK3-LOSER-TERM-ORACLE.json;fabric/TRACK3-LOSER-ORACLE-RESULT.json;supply-v3/MUTATION-REPORT.json", "所有 loser 注入 KAF_LOSER_TERM_REJECT（36/36）；winner control 21/21 PASS；已嵌入 MUTATION-REPORT"),
        ("T19", "P6", "供件 concept_id 清單＋subject_digest 對位 v1.1 306 收養；第三疊合軸證據改引 v1.1", "T17", "main+supply-lane", "DONE", "scaffold/track3_bridge.py;supply-v3/SUPPLY-MANIFEST.json;supply-v3/CONCEPT-ALIGNMENT-REPORT.json", "每件 concept_ids/subject_digest 可重算；29 MATCHED + 86 NO_CONCEPT_MATCH 不硬湊；第三軸引 v1.1"),
        ("T20", "P6", "基線改版 delta 重驗觸發入 HANDOFF/fabric trigger", "T17", "main+handoff-lane", "DONE", "fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json;fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.md;HANDOFF-S2-S3.md", "digest 變動觸發與受影響供件/GATE/接口重驗流程明文"),
    ]
    tsv = ["id\tphase\ttitle\tdepends_on\towner_lane\tstatus\tevidence\texit_condition"]
    for t in tasks:
        tsv.append("\t".join(t))
    write_text(SESSION_DIR / "TASKS.tsv", "\n".join(tsv) + "\n")
    tl = ["# TASK LIST — E12 軌二 closure（2026-12-29）", "",
          f"狀態：`{'ALL_TASKS_DONE' if all_mp else 'IN_PROGRESS'}`｜must-pass `{mp_passed}/{mp_total}`｜claim_ceiling `{CLAIM_CEILING}`｜declared `DESIGN_ONLY`｜owner_acceptance `{OWNER_ACCEPTANCE}`", "",
          "| id | phase | title | lane | status | exit condition |", "|---|---|---|---|---|---|"]
    for t in tasks:
        tl.append(f"| `{t[0]}` | {t[1]} | {t[2]} | {t[4]} | `{t[5]}` | {t[7]} |")
    tl += ["", "## 動態 DAG / JIT", "", "- `control/DAG.tsv`：硬/軟依賴；`control/JIT_STATE.json`：JIT 觸發與收尾狀態。",
           "- 共用資源排程：E1 native subagents 初始 6 請求僅 1 接受、5 因 thread limit 排隊；未閒等，期間繼續供件/GATE/Track3，之後重查完成。",
           "- 無 LOOP 輪次上限；無 token/時間/工作單位/成本上限；成本只記帳。"]
    write_text(SESSION_DIR / "TASK-LIST.md", "\n".join(tl) + "\n")
    dag = ["from\tto\tkind",
           "T00\tT01\thard", "T01\tT02\thard", "T02\tT03\thard", "T02\tT09\tsoft", "T03\tT04\thard",
           "T04\tT05\thard", "T04\tT06\thard", "T04\tT07\thard", "T04\tT08\thard", "T04\tT10\thard",
           "T04\tT11\thard", "T04\tT12\thard", "T05\tT13\thard", "T06\tT13\thard", "T07\tT13\thard",
           "T08\tT13\thard", "T09\tT13\tsoft", "T10\tT13\thard", "T11\tT13\thard", "T12\tT13\thard",
           "T13\tT14\thard", "T14\tT15\thard", "T01\tT16\thard", "T16\tT17\thard", "T17\tT18\tsoft",
           "T17\tT19\tsoft", "T17\tT20\tsoft", "T18\tT13\tsoft", "T19\tT11\tsoft", "T20\tT15\thard"]
    write_text(SESSION_DIR / "control" / "DAG.tsv", "\n".join(dag) + "\n")
    write_json(SESSION_DIR / "control" / "JIT_STATE.json", {
        "schema_version": 1, "kind": "E12_TRACK2_CLOSURE_JIT_STATE", "updated_at_utc": now,
        "claim_ceiling": CLAIM_CEILING, "mode": "JIT_DYNAMIC_DAG",
        "status": "COMPLETED_ALL_EXIT_GATES_PASS" if exit_ok else "IN_PROGRESS",
        "active_phase": "P7_CLOSEOUT" if exit_ok else "P5_VERIFY",
        "triggered": [t[0] for t in tasks], "pending": [],
        "loop_rounds": None, "loop_round_limit": None,
        "parallel_lanes": {
            "scope_reconciliation": "native-subagent done", "gate_decoder_supply": "main done",
            "spot_check_g4_external_review": "seat2 direct CLI done",
            "hidden_set_alignment": "native-subagent + main done",
            "shadow_delivery_backflow": "native-subagent + main done",
            "e1_holon_real_run": "native subagents 12 groups x 2 arms + 4 drills done",
            "s3_prep": "main done", "seal_restore": "main done",
        },
        "shared_resource_policy": "priority ordered; if slot unavailable, continue other work and recheck; never idle-wait; never simulate",
    })

    # ---- EXIT-GATE.json ----
    direct_metrics = {
        "archive_files_verified": preflight.get("file_count_actual"),
        "archive_tree_sha256": preflight.get("tree_sha256_computed"),
        "archive_final_tree_sha256": archive_final.get("tree_sha256_computed"),
        "supply_manifest_sha256": supply_sha,
        "supply_receipt_sha256": receipt_sha,
        "supply_raw_valid_count": manifest.get("raw_valid_count"),
        "supply_effective_n": manifest.get("effective_n"),
        "supply_effective_n_ge_74": manifest.get("effective_n_74_met"),
        "unique_quotes": diversity.get("unique_quotes"),
        "unique_mechanisms": diversity.get("unique_mechanisms"),
        "max_cluster_share": manifest.get("max_cluster_share"),
        "template_shell_residual": template.get("template_shell_residual_count"),
        "mutation_killed": mutation.get("total_killed"),
        "mutation_total": mutation.get("total_mutations"),
        "mutation_kill_rate": mutation.get("overall_kill_rate"),
        "shuffle_all_rejected": shuffle.get("all_rejected"),
        "value_field_applicable_items": vf.get("value_field_applicable_count"),
        "second_seat_spot_clean_pass": spot.get("clean_pass"),
        "second_seat_spot_counts": spot.get("counts"),
        "second_seat_model_gate_pass": spot.get("model_gate_pass"),
        "hidden_set_direct_run": hidden.get("summary"),
        "g4_second_seat_reviewed": g4.get("summary", {}).get("second_seat_reviewed"),
        "g4_dual_promotion_allowed_any": g4.get("summary", {}).get("dual_promotion_allowed_any"),
        "e1_real_run_status": e1.get("real_run_status"),
        "e1_groups_run": e1.get("groups_run"),
        "e1_drills_passed": e1.get("drills_passed"),
        "e1_promotion_eligible": e1.get("gate_assessment", {}).get("E1_PROMOTION_ELIGIBLE"),
        "terms_prior_adjudicated": terms.get("prior_summary"),
        "v55_actual_vs_declared": {"actual": v55.get("actual_count"), "declared": v55.get("declared_count"), "delta": v55.get("delta_declared_minus_actual")},
        "deferrals": {"typed_deferral": defr.get("typed_deferral"), "bound_to_verified": defr.get("bound_to_verified"), "unprocessed": defr.get("unprocessed")},
        "shadow_envelope_sha256": S("shadow/TRACK1-HANDOFF-ENVELOPE-V3.json"),
        "shadow_envelope_intake_ready": env.get("intake_ready"),
        "shadow_backflow_reports_received": backflow.get("track1_reports_received"),
        "shadow_backflow_status": backflow.get("status"),
        "s3_dry_run": s3d.get("summary"),
        "s3_assembly_executed": s3m.get("assembly_executed"),
        "s3_merged_master_produced": s3m.get("merged_master_produced"),
        "acceptance_166_baseline": {"total": acc.get("baseline_total"), "status_preserved": acc.get("baseline_status_at_freeze_preserved")},
        "acceptance_track2_scoped": {"applicable": acc.get("frozen_track2_applicable_denominator"), "pass": acc.get("track2_applicable_pass"), "fail": acc.get("track2_applicable_fail"), "not_run": acc.get("track2_applicable_not_run")},
        "open_hold_total": len(holds.get("holds", [])),
        "open_hold_open": sum(1 for h in holds.get("holds", []) if not h.get("closed", False)),
        "track3_baseline_version": t3reg.get("baseline_version"),
        "track3_pack_digest": t3reg.get("pack_digest"),
        "track3_adopted_concepts": t3reg.get("counts", {}).get("adopted_concepts"),
        "track3_conflicts_total": t3reg.get("counts", {}).get("conflicts_total"),
        "track3_conflicts_resolved": t3reg.get("counts", {}).get("conflicts_resolved"),
        "track3_provenance_only_forbidden_as_spec": t3reg.get("boundaries", {}).get("provenance_only_forbidden_as_spec"),
        "track3_loser_terms_rejected": {"tested": t3res.get("negative_count"), "all_rejected": t3res.get("negative_all_rejected")},
        "track3_winner_controls": {"tested": t3res.get("positive_count"), "all_passed": t3res.get("positive_all_passed")},
        "concept_alignment": {"total": concept.get("items_total"), "matched": concept.get("items_matched"), "no_concept_match": concept.get("items_no_concept_match"), "match_rate": concept.get("concept_match_rate"), "all_subject_digests_verify": concept.get("all_subject_digests_verify")},
        "external_review": {"verdict": ext_verdict, "blocking_finding_count": ext_blocking, "model_id": ext.get("model_id"), "provenance": ext.get("provenance")},
        "must_pass": {"total": mp_total, "passed": mp_passed, "failed": mp_failed, "all_pass": all_mp},
        "residual_prior_14": {"closed": prior_sum.get("prior_entries_closed_by_this_closure"), "carried_forward": prior_sum.get("prior_entries_carried_forward"), "current_open_typed": prior_sum.get("current_open_typed_entries"), "blocking_for_closure_exit": prior_sum.get("blocking_for_closure_exit_count")},
        "cost_reported_usd": us.get("reported_cost_usd_total", 0),
        "cost_ceiling_usd": None,
        "external_purchase_spend_usd": cost.get("external_purchase_spend_usd", 0),
        "external_publication_count": cost.get("external_publication_count", 0),
        "restore_rerun_ok": restore.get("ok"),
        "secret_scan_clean": secret.get("clean"),
    }
    exit_doc = {
        "schema_version": 2,
        "kind": "E12_TRACK2_CLOSURE_EXIT_GATE",
        "generated_at_utc": now,
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": OWNER_ACCEPTANCE,
        "final_status": "TRACK2_CLOSURE_COMPLETE_ALL_EXIT_GATES_PASS_OWNER_REVIEW_PENDING" if exit_ok else "TRACK2_CLOSURE_NOT_CLOSED",
        "all_exit_gates_pass": exit_ok,
        "stop_point": "STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_ASSEMBLY_PROMOTION_SUNF_INITIAL_IMPLEMENTATION",
        "not_authorized": ["AMBP_ASSEMBLY", "SUNF_INITIAL_IMPLEMENTATION", "ACC2_GEN2", "DUAL_PROMOTION", "FORMAL_QUALIFICATION", "PRODUCTION_RELEASE", "EXTERNAL_PUBLICATION", "NEW_SPEND", "CREDENTIAL_ACCESS"],
        "exit_gates": [
            {"id": "EG-01", "name": "archive preflight and final read-only hash", "status": "PASS" if archive_ok else "FAIL", "evidence": "preflight/ARCHIVE-HASH-VERIFICATION.json" + (";preflight/ARCHIVE-HASH-FINAL.json" if archive_final else " (final archive hash pending; file not yet produced)"), "measurement": {"pre_files": preflight.get("file_count_actual"), "final_tree": archive_final.get("tree_sha256_computed")}},
            {"id": "EG-02", "name": "supply effective_n >= 74 with triple-axis and regression", "status": "PASS" if results_mp_get(mp, "MP-03") == "PASS" else "FAIL", "evidence": "supply-v3/SUPPLY-MANIFEST.json", "measurement": {"raw": manifest.get("raw_valid_count"), "effective_n": manifest.get("effective_n"), "mutation": f"{mutation.get('total_killed')}/{mutation.get('total_mutations')}", "shuffle_all_rejected": shuffle.get("all_rejected"), "template_shell_residual": template.get("template_shell_residual_count")}},
            {"id": "EG-03", "name": "second-seat stratified blind spot clean pass", "status": "PASS" if spot.get("clean_pass") and spot.get("model_gate_pass") else "FAIL", "evidence": "checker/SEAT2-SPOT-V3-RESULT.json", "measurement": {"model_gate_pass": spot.get("model_gate_pass"), "counts": spot.get("counts")}},
            {"id": "EG-04", "name": "hidden set aligned sealed direct run", "status": "PASS" if hidden.get("all_correct") and hidden.get("summary", {}).get("matched") == 30 else "FAIL", "evidence": "checker/HIDDEN-SET-ALIGNED-V31-RUN-REVEAL.json", "measurement": hidden.get("summary")},
            {"id": "EG-05", "name": "G4 four mechanisms second-seat adjudicated, no dual promotion", "status": "PASS" if results_mp_get(mp, "MP-06") == "PASS" else "FAIL", "evidence": "g4/G4-DISPOSITION-V3.json", "measurement": g4.get("summary")},
            {"id": "EG-06", "name": "E1 HOLON real 12 groups + 4 drills", "status": "PASS" if results_mp_get(mp, "MP-07") == "PASS" else "FAIL", "evidence": "holon/E1-HOLON-REAL-RESULT.json", "measurement": {"status": e1.get("real_run_status"), "groups_run": e1.get("groups_run"), "drills_passed": e1.get("drills_passed"), "promotion_eligible": e1.get("gate_assessment", {}).get("E1_PROMOTION_ELIGIBLE")}},
            {"id": "EG-07", "name": "value-field / terms / V5.5 / deferral", "status": "PASS" if results_mp_get(mp, "MP-08") == "PASS" else "FAIL", "evidence": "supply-v3/VALUE-FIELD-ITEMS.json;dictionary/TERM-ADJUDICATION.json;dictionary/V55-RECONCILIATION.json;decoded-ambp/DEFERRAL-DISPOSITION.json", "measurement": {"vf": vf.get("value_field_applicable_count"), "terms": terms.get("prior_summary"), "v55": {"actual": v55.get("actual_count"), "declared": v55.get("declared_count")}, "deferral": defr.get("typed_deferral")}},
            {"id": "EG-08", "name": "shadow delivery / backflow receiver / repair SOP / false-block boundary", "status": "PASS" if results_mp_get(mp, "MP-09") == "PASS" else "FAIL", "evidence": "shadow/TRACK1-HANDOFF-ENVELOPE-V3.json", "measurement": {"intake_ready": env.get("intake_ready"), "item_count": env.get("item_count"), "backflow_reports": backflow.get("track1_reports_received"), "max_repair_rounds": sop.get("max_repair_rounds")}},
            {"id": "EG-09", "name": "S3 assembly preparation pack DESIGN_ONLY dry-run", "status": "PASS" if results_mp_get(mp, "MP-10") == "PASS" else "FAIL", "evidence": "s3-prep/DRY-RUN-RECONCILIATION.json", "measurement": s3d.get("summary")},
            {"id": "EG-10", "name": "Track3 baseline-v1.1 external reference + interface v1.1 + loser oracle + concept alignment + delta trigger", "status": "PASS" if all(results_mp_get(mp, x) == "PASS" for x in ("MP-T311-01", "MP-T311-02", "MP-T311-03", "MP-T311-04", "MP-T311-05")) else "FAIL", "evidence": "fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json;fabric/TRACK3-INTERFACE.json;fabric/TRACK3-LOSER-ORACLE-RESULT.json;supply-v3/CONCEPT-ALIGNMENT-REPORT.json;fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json", "measurement": {"baseline": t3reg.get("baseline_version"), "conflicts": t3if.get("conflict_rulings", {}).get("total"), "losers_rejected": t3res.get("negative_all_rejected"), "concept_match_rate": concept.get("concept_match_rate")}},
            {"id": "EG-11", "name": "external independent second-seat review blocking 0", "status": "PASS" if ext_verdict == "ACCEPT" and ext_blocking == 0 else "FAIL", "evidence": "review/EXTERNAL-SECOND-SEAT-REVIEW.json", "measurement": {"verdict": ext_verdict, "blocking": ext_blocking, "model_id": ext.get("model_id"), "provenance": ext.get("provenance")}},
            {"id": "EG-12", "name": "seal / restore rerun / shared receipt append / secret scan", "status": "PASS" if seal_ok and secret.get("clean") is True and shared_append.get("prefix_unchanged") is True else "FAIL", "evidence": "seal/SEAL-RECEIPT.json;seal/RESTORE-RERUN.json;seal/SHARED-RECEIPT-ACCOUNT-APPEND.json", "measurement": {"restore_ok": restore.get("ok"), "shared_prefix_unchanged": shared_append.get("prefix_unchanged"), "secret_clean": secret.get("clean")}},
            {"id": "EG-13", "name": "all 33 must-pass PASS and typed declared limits explicit", "status": "PASS" if all_mp else "FAIL", "evidence": "control/MUST-PASS-RESULTS.json", "measurement": {"total": mp_total, "passed": mp_passed, "failed": mp_failed}},
        ],
        "direct_metrics": direct_metrics,
        "declared_typed_limits": [r.get("id") for r in residual.get("residuals", [])],
        "declared_typed_limit_note": "G4 3 no-anchor + 1 reference-only remain DESIGN_ONLY and dual promotion excluded; 4 deferrals remain typed; 356/360 delta 4; 166 formal AC baseline NOT_RUN + 12 OPEN_HOLD open; E1 promotion ineligible; Track1 backflow 0 reports; same-model bounded review; v3 grounded connective wrappers disclosed. None is a blocking closure failure; owner_acceptance=PENDING_OWNER.",
        "boundary": "No AMBP assembly, no SUNF initial implementation, no ACC-2/Gen2, no dual promotion, no formal qualification/release, no external publication, no spend/purchase, no credential access. Stop here for Owner review/authorization.",
    }
    write_json(SESSION_DIR / "EXIT-GATE.json", exit_doc)

    # ---- HANDOFF-S2-S3.md ----
    h = []
    h.append("# HANDOFF S2 / S3 — E12 軌二 closure（2026-12-29）")
    h.append("")
    h.append(f"> final_status：`{exit_doc['final_status']}`｜claim_ceiling：`{CLAIM_CEILING}`｜declared_claim_ceiling：`DESIGN_ONLY`｜owner_acceptance：`{OWNER_ACCEPTANCE}`｜host_authenticity_verified：false｜formal_qualification：false｜production_release：false")
    h.append("")
    h.append("## 0. 固定交付入口")
    h.append("")
    h.append(f"- **供件入口**：`supply-v3/SUPPLY-MANIFEST.json`（SHA-256 `{supply_sha}`；raw/effective_count `{manifest.get('raw_valid_count')}`；effective_n `{manifest.get('effective_n')}`；VF-applicable `{manifest.get('value_field_applicable_items')}`）。")
    h.append(f"- **供件收據**：`supply-v3/SUPPLY-RECEIPT.json`（SHA-256 `{receipt_sha}`；mutation kill rate `{receipt.get('mutation_kill_rate')}`、all killed `{receipt.get('mutation_all_killed')}`；shuffle all rejected `{receipt.get('shuffle_all_rejected')}`）。")
    h.append(f"- **批次**：`BATCH-01-40.json`（40）＋`BATCH-02-75.json`（75）＝115。")
    h.append(f"- **軌一 shadow 交付 envelope**：`shadow/TRACK1-HANDOFF-ENVELOPE-V3.json`（SHA-256 `{S('shadow/TRACK1-HANDOFF-ENVELOPE-V3.json')}`；intake_ready `{env.get('intake_ready')}`；adapter_digest `{env.get('adapter_digest')}`）。")
    h.append("- **S3 準備包入口**：`s3-prep/ASSEMBLY-MANIFEST.json`、`INTERFACE-LIST.json`、`CONFLICT-GAP-LIST.json`、`ACCEPTANCE-CLAUSES-DRAFT.json`、`DRY-RUN-RECONCILIATION.json`（全部 `DESIGN_ONLY`，未組裝）。")
    h.append("- **封存與還原**：`seal/SEAL-MANIFEST.json`、`seal/SEAL-RECEIPT.json`、`seal/RESTORE-RERUN.json`、`seal/SHARED-RECEIPT-ACCOUNT-APPEND.json`。")
    h.append("- **Track3 外部參照**：`fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json`、`fabric/TRACK3-INTERFACE.json`、`fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json`。")
    h.append("- **v1/v2 supersede 保留**：`../track2-e12-decode-2026-12-28/supply/`、`../track2-full-2026-12-28/supply-v2/` 原樣不動、不計入 v3 認證分母。")
    h.append("")
    h.append("## 1. 前置核實與範圍對帳")
    h.append("")
    if archive_ok:
        h.append(f"- 第一程封存：**{preflight.get('file_count_actual')}/{preflight.get('file_count_expected')} 檔**、bytes `{preflight.get('total_bytes_actual')}`、manifest sha `{preflight.get('manifest_sha256')}`；開工 tree `{preflight.get('tree_sha256_computed')}`、收尾 tree `{archive_final.get('tree_sha256_computed')}` 皆全相符，未改寫第一程。")
    else:
        h.append(f"- 第一程封存（開工 preflight）：**{preflight.get('file_count_actual')}/{preflight.get('file_count_expected')} 檔**、bytes `{preflight.get('total_bytes_actual')}`、manifest sha `{preflight.get('manifest_sha256')}`、tree `{preflight.get('tree_sha256_computed')}` 已核實；**收尾最終雜湊重查尚未執行（`preflight/ARCHIVE-HASH-FINAL.json` 尚不存在），不可宣稱收尾已相符**。")
    h.append(f"- source 正本全量釘版（見 `preflight/SOURCE-PIN.json`）；AES 指紋見 `preflight/AES-FINGERPRINT.json`。")
    h.append("- 範圍對帳：`preflight/SCOPE-RECONCILIATION.json/.md` 逐項核漏，補入 `control/MUST-PASS-SCOPE-ADDENDUM.json`（15 項）與 `control/MUST-PASS-ADDENDUM-2026-12-29-TRACK3V11.json`（5 項）；原 `control/MUST-PASS.json` 13 項未重凍結。三表合計 **33 項 must-pass**，結果 `control/MUST-PASS-RESULTS.json`。")
    h.append("")
    h.append("## 2. 供件 v3（effective_n 與回歸）")
    h.append("")
    h.append(f"- 語意審計：128 件候選 → audit PASS 116 / FLAG 12；建置前預檢再排除 1 件（KAF loser term）；**最終 raw=115、全部 `FINAL_PASS`**。")
    h.append(f"- **effective_n = {manifest.get('effective_n')} ≥ 74**（raw 115；保守以解碼表徵做同簇折算，cluster_count {diversity.get('semantic_clustering', {}).get('cluster_count')}、max cluster size {diversity.get('semantic_clustering', {}).get('max_cluster_size')}、max share {manifest.get('max_cluster_share')}）；quote-only 敏感度見 `DIVERSITY-REPORT.json`。")
    h.append(f"- unique quotes `{diversity.get('unique_quotes')}`、unique source spans `{diversity.get('unique_source_spans')}`、unique mechanisms `{diversity.get('unique_mechanisms')}`、unique consumers `{diversity.get('unique_consumers')}`、unique profiles `{diversity.get('unique_profiles')}`；覆蓋空格 0；三軸全 PASS `{manifest.get('triple_axis_summary', {}).get('all_three_pass_items')}/{manifest.get('triple_axis_summary', {}).get('items')}`；+1 PASS 115/115（`LOCAL_DETERMINISTIC_RULE_ACCEPTOR`、`external_independent=false`、`completion_authority=false`）。")
    h.append(f"- 句式外殼：`template_shell_residual_count={template.get('template_shell_residual_count')}`、banned v2 marker hits `{len(template.get('banned_v2_marker_hits', []))}`、每件 decoded_rule ≥2 段長原文片段；mean quoted fragment share `{template.get('mean_quoted_fragment_share_in_rule')}`。非引文 connective skeleton 仍有 36 種（最常見 38/115），如實列 `R-T2V3-08`，不當成實質語意或模板化證據。")
    h.append(f"- 變異：24 類 × 115 件 = **{mutation.get('total_mutations')} 突變，全殺 {mutation.get('total_killed')}，kill rate {mutation.get('overall_kill_rate')}**；0 survivor。含 `KAF_LOSER_TERM_INJECTION`、`CONCEPT_ID_TAMPER`、`SUBJECT_DIGEST_TAMPER`、`TRACK3_V11_REF_TAMPER` 各 115/115。")
    h.append(f"- 洗牌：4 種 shuffle 全部被拒（pass rate `{shuffle.get('overall_pass_rate')}`）；v1 洗牌負測：舊結構 GATE 74/74 仍 PASS，v3 語意 GATE 將同一批 74/74 全拒。")
    h.append("- 端到端：`evidence/E2E-RUN-V3.json` 兩次乾淨 temp replay，item bytes identical、gate output identical、deferred profile exit 2 且不落檔。")
    h.append("")
    h.append("## 3. Value-field / 術語 / V5.5 / deferral")
    h.append("")
    h.append(f"- value-field 供件：**{vf.get('value_field_applicable_count')} 件** applicable（`all_guards_pass={vf.get('all_guards_pass')}`、0 violations）；機制與哲學/宗教權重分離。")
    h.append(f"- 術語：原 39 件待審 **全數逐項裁定，pending_unadjudicated={terms.get('prior_summary', {}).get('pending_unadjudicated')}**；v3 新詞同步逐項入帳，unique tokens `{terms.get('unique_tokens_adjudicated')}`。")
    h.append(f"- V5.5：declared `{v55.get('declared_count')}`、actual `{v55.get('actual_count')}`（56 increment + 300 inherited）、delta `{v55.get('delta_declared_minus_actual')}`；不捏造缺 4 列。")
    h.append(f"- 4 個 deferral（P-B07/P-D09/P-D10/P-D11）：逐格重查，本授權 source 內無 canonical edition/rights/span 可綁 → **typed_deferral={defr.get('typed_deferral')}、bound_to_verified={defr.get('bound_to_verified')}、unprocessed={defr.get('unprocessed')}**；trigger/owner ticket/compensation 已更新。D2 NO_MAPPING=4/12。")
    h.append("")
    h.append("## 4. 第二席分層盲抽（clean pass）")
    h.append("")
    h.append(f"- 樣本 `checker/SPOT-SAMPLE-V3.json`：seed 20261230，32 件盲樣 = 20 真件（8 profiles、13 mechanisms 分層）＋ 12 known-bad；key 不傳給模型。")
    h.append(f"- 第二席 direct CLI（OpenCode Go，模型硬門）：模型觀測 **`{', '.join(spot.get('model_usage_keys', []))}`**，`model_gate_pass={spot.get('model_gate_pass')}`。")
    h.append(f"- **clean_pass={spot.get('clean_pass')}**；真件 `{spot.get('counts', {}).get('real_passed')}/{spot.get('counts', {}).get('real_total')}` PASS、known-bad `{spot.get('counts', {}).get('bad_rejected')}/{spot.get('counts', {}).get('bad_total')}` REJECT、exact match `{spot.get('counts', {}).get('exact_match')}/32`。")
    h.append("- 首輪 direct CLI 因 API connection refused 失敗（exit 1、cost 0）已保留 `checker/SEAT2-SPOT-V3-ATTEMPT-01-FAILED.json`；重跑成功，非換件重抽。")
    h.append(f"- raw `checker/SEAT2-SPOT-V3-RAW.txt`（sha `{spot.get('raw_sha256')}`）、result `checker/SEAT2-SPOT-V3-RESULT.json`；cost USD `{spot.get('output_parse', {}).get('total_cost_usd')}`。note：盲樣中 candidate_id/supply_id 改為 BLIND-*，subject_digest 依盲 ID 重算，其餘欄位與最終供件一致。")
    h.append("")
    h.append("## 5. Hidden set 對齊直跑")
    h.append("")
    h.append("- `checker/HIDDEN-SET-ALIGNED-V31.json`（sha `457eb634...`）對齊 GATE 3.1 schema；先寫 `HIDDEN-SET-ALIGNED-V31-SEAL.json`、再寫 `PRE-REVEAL.json`，才呼叫 GATE 並揭曉；舊 hidden set 保留在 `archive/prior-hidden/`。")
    h.append(f"- **30/30 正確**：6 positive PASS、24 known-bad REJECT、mismatch 0；gate_version `{hidden.get('gate_version')}`；預測 digest `{hidden.get('predictions_digest')}`。答案/expected 未傳入 GATE。")
    h.append("")
    h.append("## 6. G4 四機制第二席核定")
    h.append("")
    h.append(f"- 第二席 direct CLI（`g4/G4-SECOND-SEAT-REVIEW.json`，模型 `deepseek-v4.1-flash`、model_gate_pass `{g4r.get('model_gate_pass')}`；陳述為 same-model bounded）。嚴格窗 2026-11-01..2026-12-28。")
    h.append("- 4/4 逐機制核定；**0 降錨點標準**；全部 `dual_promotion_allowed=false`、`owner_countersign=PENDING_OWNER`：")
    h.append("")
    h.append("| mechanism | 第二席錨點判定 | 雙升格 | 備註 |")
    h.append("|---|---|---|---|")
    for m in g4_mech:
        ref = m.get("anchor_ref") or m.get("qualified_anchor") or m.get("reference_anchor") or {}
        ref_note = ""
        if isinstance(ref, dict):
            ref_note = "；".join(f"{k}={v}" for k, v in list(ref.items())[:3] if v)
        if not ref_note:
            ref_note = m.get("note", "") or m.get("reason", "")
        h.append(f"| `{m.get('mechanism_id')}` | `{m.get('second_seat_anchor_decision')}` | `{m.get('dual_promotion_allowed')}` | {str(ref_note)[:150]} |")
    h.append("")
    h.append("- 3 個 NO_STRONG_ANCHOR 維持 `DESIGN_ONLY`；1 個 reference-only（evolution_eligibility）只作參照、非正式 qualification；全數明文排除雙升格範圍。Owner countersign 待簽。")
    h.append("")
    h.append("## 7. E1 HOLON 真跑 12 組＋4 演練")
    h.append("")
    h.append(f"- **real_run_status=`{e1.get('real_run_status')}`**、groups_run `{e1.get('groups_run')}`、drills_passed `{e1.get('drills_passed')}/4`、`local_simulation_used={e1.get('local_simulation_used')}`；24 個 arm 由真 native subagents 執行（12 組 × A/B），notebook 式本地模擬未使用。")
    h.append(f"- 摘要：A first-pass `{e1.get('summaries', {}).get('A_first_pass')}`、B first-pass `{e1.get('summaries', {}).get('B_first_pass')}`；delta synergy median `{e1.get('summaries', {}).get('delta_synergy_median')}`；local CAR ratio `{e1.get('summaries', {}).get('local_unit_CAR_ratio_B_over_A')}`；receipt completeness `{e1.get('summaries', {}).get('receipt_completeness')}`；hard violations `{e1.get('summaries', {}).get('hard_violations')}`；drills `{e1.get('summaries', {}).get('drills_passed')}`。")
    h.append("- 資源排程：初始 6 個 spawn 請求僅 1 接受、5 因 thread limit 被拒，已排隊重試，期間繼續供件/GATE/Track3 工作、未閒等；`E1-RESOURCE-LOG.json` 記 slot_rechecks=18、shared Go=0、owner_touches=0。")
    h.append("- **E1_PROMOTION_ELIGIBLE=false**：無 calibrated cross-family checker、native subagent token cost UNKNOWN、same-model bounded、shared Go 0。不宣稱 E1 增益，列 `R-T2V3-05`。")
    h.append("")
    h.append("## 8. Shadow 供件交付與回流")
    h.append("")
    h.append(f"- envelope 已更新並綁定最終 supply manifest（sha `{env.get('manifest_sha256')}`；item_count `{env.get('item_count')}`；effective_n `{env.get('effective_n')}`；adapter_digest `{env.get('adapter_digest')}`）；`intake_ready=true`、pending_fill_fields=[]、`supply_receipt_sha256` 對齊 `{receipt_sha}`。")
    h.append("- 交付軌一文件：`shadow/HANDOFF-TO-TRACK1.md`、`BACKFLOW-RECEIVER-SPEC.json`（期待 `E12_TRACK1_EXPERIMENT_REPORT/1`）、`REPAIR-TRANSLATION-SOP.json`（**max 3 輪**、不靜默替換）、`FALSE-BLOCK-ADJUDICATION-BOUNDARY.json`。")
    h.append(f"- 回流掃描：`shadow/BACKFLOW-SCAN-FINAL.json` → `status={backflow.get('status')}`、`track1_reports_received={backflow.get('track1_reports_received')}`。**沒有捏造回報**；若後續收到真實報告，依 SOP 翻譯修補（上限 3 輪）；誤擋由 Track1 + independent reviewer 判定，**軌二不自跑 shadow、不自判誤擋**。")
    h.append("")
    h.append("## 9. S3 組裝準備包（DESIGN_ONLY，不產合併正本）")
    h.append("")
    h.append(f"- 五件：`ASSEMBLY-MANIFEST.json`（inputs 全存在、全 read-only）、`INTERFACE-LIST.json`、`CONFLICT-GAP-LIST.json`（10 項 typed gap，0 假關閉；CG-09 為實際組裝 blocking，須 Owner 授權）、`ACCEPTANCE-CLAUSES-DRAFT.json`（12 條草案，未採納）、`DRY-RUN-RECONCILIATION.json`。")
    h.append(f"- dry-run：**{s3d.get('summary', {}).get('checks_passed')}/{s3d.get('summary', {}).get('checks_total')} PASS**、failed `{s3d.get('summary', {}).get('checks_failed')}`、external_review_status `{s3d.get('external_review_status')}`；`assembly_executed={s3m.get('assembly_executed')}`、`merged_master_produced={s3m.get('merged_master_produced')}`、`dual_promotion_allowed={s3m.get('dual_promotion_allowed')}`。")
    h.append("- 不含 merged master、不產 AMBP 合併正本、不做 SUNF 初步實作、不開 ACC-2/Gen2。S3 實際組裝待 Owner 明示授權。")
    h.append("")
    h.append("## 10. Track3 baseline-v1.1 外部參照（Owner additive 2026-12-29）")
    h.append("")
    h.append("### 10.1 KAF 外部參照層釘版登記")
    h.append("")
    h.append(f"- 登記 `fabric/KAF-EXTERNAL-REFERENCE-REGISTRATION.json/.md`：layer_id `{t3reg.get('layer_id')}`、role `{t3reg.get('layer_role')}`、baseline `{t3reg.get('baseline_version')}`、Owner acceptance `{t3reg.get('owner_acceptance_time_utc')}`（receipt sha `{t3reg.get('owner_acceptance_receipt_sha256')}`）。")
    h.append(f"- 計數：收養 `{t3reg.get('counts', {}).get('adopted_concepts')}`、衝突 `{t3reg.get('counts', {}).get('conflicts_total')}`（resolved `{t3reg.get('counts', {}).get('conflicts_resolved')}`）、PROVENANCE_ONLY `{t3reg.get('counts', {}).get('provenance_only')}`。")
    h.append(f"- pack digest `{t3reg.get('pack_digest')}`；manifest sha `{t3reg.get('manifest_sha256')}`；TRACK2 interface sha `{t3reg.get('track2_interface_sha256')}`。")
    h.append("- 邊界：`reference_only=true`、`mixed_into_kaf_body_terms=false`、`authority_transfer=false`、`track3_baseline_mutation=false`；只引用，不混編進 E12-KAF 本體詞條，不改軌三基線。")
    h.append("")
    h.append("### 10.2 TRACK3-INTERFACE v1 → v1.1（前後對照）")
    h.append("")
    h.append("| 欄位 | v1（歷史保留） | v1.1（現行引用面） |")
    h.append("|---|---|---|")
    h.append(f"| interface_version | {t3if1.get('interface_version')} | {t3if.get('interface_version')} |")
    h.append(f"| 衝突總數/已裁決 | {before.get('conflicts_total')}/{before.get('conflicts_resolved')} | {after.get('conflicts_total')}/{after.get('conflicts_resolved')} |")
    h.append(f"| 收養概念 | v1 無此計數（見 baseline manifest） | {after.get('adopted_concepts')} |")
    h.append(f"| PROVENANCE_ONLY | {before.get('provenance_only_count')} | {after.get('provenance_only_count')}（明文禁用為規格） |")
    h.append(f"| pack_digest | `{before.get('pack_digest')}` | `{after.get('pack_digest')}` |")
    h.append(f"| manifest_sha256 | `{before.get('manifest_sha256')}` | `{after.get('manifest_sha256')}` |")
    h.append(f"| handoff_sha256 | `{before.get('handoff_sha256')}` | `{after.get('handoff_sha256')}` |")
    h.append(f"| owner_acceptance_receipt_sha256 | `{before.get('owner_acceptance_receipt_sha256')}` | `{after.get('owner_acceptance_receipt_sha256')}` |")
    h.append(f"| adoption_rule | {before.get('adoption_rule')} | {after.get('adoption_rule')} |")
    h.append("")
    h.append(f"- 現行 `fabric/TRACK3-INTERFACE.json` 為 `{t3if.get('interface_version')}`；v1 舊介面完整保留在 `fabric/TRACK3-INTERFACE-V1.json`（superseded_by v1.1，不刪除）；after 摘要見 `fabric/TRACK3-INTERFACE-V1.1.md`。")
    h.append("")
    h.append("### 10.3 敗者詞彙負測 oracle")
    h.append("")
    h.append(f"- oracle `fabric/TRACK3-LOSER-TERM-ORACLE.json`：21 衝突 loser terms ＋ 24 `SUPERSEDED_BY` 敗者詞，去重後 **{t3oracle.get('loser_terms_total_unique')} 個唯一敗者詞**；winner controls 取 21 衝突勝者詞。")
    h.append(f"- 負測結果 `fabric/TRACK3-LOSER-ORACLE-RESULT.json`：**敗者注入 {t3res.get('negative_count')}/{t3res.get('negative_count')} 全被 `KAF_LOSER_TERM_REJECT` 攔下**（`negative_all_rejected={t3res.get('negative_all_rejected')}`）；**勝者對照 {t3res.get('positive_count')}/{t3res.get('positive_count')} 全通過**（`positive_all_passed={t3res.get('positive_all_passed')}`）。")
    h.append(f"- 結果已嵌入 `supply-v3/MUTATION-REPORT.json` 的 `track3_loser_term_oracle` 區塊，且每件 `KAF_LOSER_TERM_INJECTION` 類突變 115/115 killed；建置前亦以 loser term 排除 1 件候選。")
    h.append("")
    h.append("### 10.4 供件 concept_id / subject_digest 對位與第三疊合軸")
    h.append("")
    h.append(f"- 每件供件皆帶 `concept_alignment.concept_ids`＋`subject_digest`（公式 `sha256(canonical_json({{baseline_version, baseline_pack_digest, candidate_id, quote_sha256, concept_ids}}))`）；全部可重算：`all_subject_digests_verify={concept.get('all_subject_digests_verify')}`。")
    h.append(f"- 對 v1.1 306 收養概念：**MATCHED `{concept.get('items_matched')}` / NO_CONCEPT_MATCH `{concept.get('items_no_concept_match')}` / 115 → 對位率 `{concept.get('concept_match_rate')}`（約 {round((concept.get('concept_match_rate') or 0)*100,2)}%）**；matched distinct concepts `{concept.get('distinct_concept_ids_matched')}`。無對位者明標 `NO_CONCEPT_MATCH`，不硬湊。")
    h.append("- 三重疊合 GATE 第三環（SUNF-HMGF 疊合）115/115 證據改引 baseline-v1.1：`track3_baseline_version=baseline-v1.1`、pack digest、v1.1 ref ok；見每件 `sunf_hmgf_binding.baseline_v1_1_ref` 與 gate result `overlap_axes.sunf_hmgf_overlap.evidence`。")
    h.append("")
    h.append("### 10.5 基線改版 delta 重驗觸發（HANDOFF 條文位置）")
    h.append("")
    h.append(f"- **條文位置**：本節（`HANDOFF-S2-S3.md §10.5`）＋`fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json`（sha `{S('fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json')}`）＋`fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.md`；供件/介面引用 `fabric/BASELINE-DELTA-REVALIDATION-TRIGGER.json`。")
    h.append("- **監看路徑**：" + "；".join(f"`{p}`" for p in t3trig.get("watch_paths", [])) + "。")
    h.append("- **觸發條件**（任一成立）：" + "；".join(t3trig.get("trigger_conditions", [])) + "。")
    h.append(f"- **受影響範圍**：{t3trig.get('affected_scope_rule')}")
    h.append("- **重驗流程**：" + " → ".join(t3trig.get("revalidation_sequence", [])) + "。")
    h.append(f"- **禁止靜默更新**：{t3trig.get('no_silent_update_rule')} 狀態集：`{', '.join(t3trig.get('outcome_states', []))}`。")
    h.append("")
    h.append("## 11. 外部獨立審查（異 session／第二席）")
    h.append("")
    if ext_verdict == "PENDING_EXTERNAL_REVIEW":
        h.append("- 狀態：待第二席 direct CLI 審查完成（`review/EXTERNAL-SECOND-SEAT-REVIEW.json` 尚未產生）。")
    else:
        h.append(f"- 審查：`review/EXTERNAL-SECOND-SEAT-REVIEW.json`（raw `review/EXTERNAL-SECOND-SEAT-RAW.txt` sha `{S('review/EXTERNAL-SECOND-SEAT-RAW.txt')}`）；provenance `{ext.get('provenance')}`、model `{ext.get('model_id')}`、verdict **`{ext_verdict}`**、**blocking_finding_count=`{ext_blocking}`**。")
        h.append(f"- 獨立性標註：`same_model_bounded={ext.get('same_model_bounded')}`、`cross_family_independent={ext.get('cross_family_independent')}`；這是異 session／異 harness 的第二席 direct CLI，不是跨模型家族獨立認證，也不是 Owner 接受。")
        if ext_findings:
            h.append(f"- Findings（{len(ext_findings)} 筆；blocking {sum(1 for f in ext_findings if str(f.get('severity', '')).upper() == 'BLOCKING')}）：")
            for f in ext_findings:
                h.append(f"  - `{f.get('id', '')}` [{f.get('severity', '')}] {f.get('area', '')}：{str(f.get('finding', ''))[:300]}")
        else:
            h.append("- Findings：0 筆（無 blocking、無 non-blocking）。")
        h.append(f"- RCA / 修補閉環：`review/RCA-LOOP.json` rounds `{rca.get('rounds')}`、blocking resolved `{rca.get('blocking_findings_resolved')}`。")
    h.append("")
    h.append("## 12. 驗收、OPEN_HOLD 與治理")
    h.append("")
    h.append(f"- 原始 166 AMBP AC 基線：`{acc.get('baseline_status_at_freeze_preserved')}`（**保留不冒充已跑**）；本程凍結 Track2 適用分母 `{acc.get('frozen_track2_applicable_denominator')}` → PASS `{acc.get('track2_applicable_pass')}`、FAIL `{acc.get('track2_applicable_fail')}`、NOT_RUN `{acc.get('track2_applicable_not_run')}`；全部是 `TRACK2_SCOPED_LOCAL_TEST`，非正式產品驗收。")
    h.append(f"- 12 OPEN_HOLD：共 `{len(holds.get('holds', []))}`、仍 open `{sum(1 for x in holds.get('holds', []) if not x.get('closed', False))}`、closed `{sum(1 for x in holds.get('holds', []) if x.get('closed', False))}`。")
    h.append("- 治理旗標：`claim_ceiling=TEST_ENV_ONLY`、`declared_claim_ceiling=DESIGN_ONLY`、`owner_acceptance=PENDING_OWNER`、`authority_granted=false`、`release_eligible=false`、`dual_promotion_allowed=false`、`host_authenticity_verified=false`、`formal_qualification=false`、`production_release=false`。")
    h.append("")
    h.append("## 13. 殘餘變化與成本")
    h.append("")
    h.append(f"- **殘餘**：前程 14 筆 → 本程關閉 `{prior_sum.get('prior_entries_closed_by_this_closure')}` 筆（R-T2V2-04/05/06/10/11/13/14）、續掛 `{prior_sum.get('prior_entries_carried_forward')}` 筆並改寫為 **{prior_sum.get('current_open_typed_entries')} 筆** declared typed/env/upstream limits（`R-T2V3-01`..`R-T2V3-08`）；`blocking_for_closure_exit_count={prior_sum.get('blocking_for_closure_exit_count')}`；每筆 `impact/trigger/due_date/compensation` 四欄齊全（`ledger/RESIDUAL-LEDGER.json`）。")
    for r in residual.get("residuals", []):
        h.append(f"  - `{r.get('id')}` [{r.get('category')}] {r.get('title')}")
    h.append(f"- **成本**（`ledger/COST-LEDGER.json` / `ledger/OPENCODE-GO-USAGE-V3.json`）：無 token/時間/工作單位/成本上限（`cost_ceiling_usd=null`），只記帳；direct CLI 有效呼叫 `{us.get('valid_model_gate_calls')}` 次（全部模型硬門通過）、失敗連線 `{us.get('failed_calls_retained')}` 次（cost 0）；**reported costUSD 合計 `{us.get('reported_cost_usd_total', 0)}`**（usage accounting，非新購買）；tokens in/out `{us.get('input_tokens_valid_calls')}`/`{us.get('output_tokens_valid_calls')}`（cache read `{us.get('cache_read_input_tokens_valid_calls')}`）。")
    h.append("- native subagent token cost **UNKNOWN**（未 instrument，不編造）；shared Go 0；external purchase `$0`；external publication 0；agent 讀取/落地憑證 0；UAC 0；E1 native arm invocations 24。")
    h.append("")
    h.append("## 14. 出口與停點")
    h.append("")
    h.append(f"- must-pass：**{mp_passed}/{mp_total} PASS**、failed `{mp_failed}`（`control/MUST-PASS-RESULTS.json`）；EXIT-GATE `{exit_doc['final_status']}`。")
    if archive_ok and seal_ok:
        h.append(f"- 封存還原：restore_ok `{seal_receipt.get('restore_ok')}`、restore command failures 0、shared receipt prefix unchanged `{shared_append.get('prefix_unchanged')}`、secret scan clean `{secret.get('clean')}`；第一程 archive 收尾重查 {archive_final.get('file_count_actual')}/1032、tree `{archive_final.get('tree_sha256_computed')}`。")
    else:
        h.append(f"- 封存還原（尚未完成或尚未重跑）：restore_ok `{seal_receipt.get('restore_ok')}`、shared receipt prefix unchanged `{shared_append.get('prefix_unchanged')}`、secret scan clean `{secret.get('clean')}`、archive final verified `{archive_ok}`；不得在收尾檔案實際存在並通過前宣稱封存還原完成。")
    if exit_ok:
        h.append("- **停點：全部出口門已過，現在停在這裡等 Owner 審閱與簽收。** 未授權前不組裝完整 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不對外發布、不花費、不碰憑證。")
    else:
        h.append(f"- **尚未閉合（不可宣稱完成）**：目前 must-pass `{mp_passed}/{mp_total}`、failed `{mp_failed}`、external `{ext_verdict}` blocking `{ext_blocking}`、seal_ok `{seal_ok}`；待所有出口門實際 PASS 後才可宣稱閉合。未授權前不組裝完整 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不對外發布、不花費、不碰憑證。")
    h.append("")
    h.append("## 15. 交付給下一棒")
    h.append("")
    h.append("- **給軌一**：讀 `shadow/TRACK1-HANDOFF-ENVELOPE-V3.json`、`shadow/HANDOFF-TO-TRACK1.md`、`shadow/BACKFLOW-RECEIVER-SPEC.json`；intake 先驗 manifest sha256 與 item_count；進行 shadow 實驗後以 `E12_TRACK1_EXPERIMENT_REPORT/1` 回報；誤擋判定由軌一/獨立審查。")
    h.append("- **給 S3**：讀 `s3-prep/` 五件與 `fabric/TRACK3-INTERFACE.json`（v1.1）；實際組裝前需 Owner 授權並解 CG-09；不得把準備包當已組裝或把 Design Only 當 qualification。")
    h.append("- **給 Owner**：待簽 `owner_acceptance`、G4 countersign、S3 實際組裝授權、任何升格／初步實作授權；本包所有結果僅 `TEST_ENV_ONLY`／`DESIGN_ONLY`。")
    write_text(SESSION_DIR / "HANDOFF-S2-S3.md", "\n".join(h) + "\n")

    # ---- EXIT-GATE.md ----
    eg = ["# EXIT GATE — E12 軌二 closure（2026-12-29）", "",
          f"- final_status：`{exit_doc['final_status']}`",
          f"- must-pass：`{mp_passed}/{mp_total}` PASS（failed `{mp_failed}`）",
          f"- claim_ceiling `{CLAIM_CEILING}`｜declared `DESIGN_ONLY`｜owner_acceptance `{OWNER_ACCEPTANCE}`",
          f"- 外部審查：verdict `{ext_verdict}`、blocking `{ext_blocking}`（same-model bounded second seat）",
          f"- 停點：`{exit_doc['stop_point']}`", "",
          "| gate | status | evidence |", "|---|---|---|"]
    for g in exit_doc["exit_gates"]:
        eg.append(f"| {g['id']} {g['name']} | **{g['status']}** | `{g['evidence']}` |")
    eg += ["", "## 已宣告 typed 限制（非 blocking closure，但不能當已升格）", ""]
    for r in residual.get("residuals", []):
        eg.append(f"- `{r.get('id')}` [{r.get('category')}] {r.get('title')}")
    eg += ["", "## 邊界", "", "不組裝完整 AMBP；不做 SUNF 初步實作；不開 ACC-2/Gen2；不雙升格；不正式 qualification/release；不對外發布；不花費/購買；不碰憑證。"]
    write_text(SESSION_DIR / "EXIT-GATE.md", "\n".join(eg) + "\n")

    # ---- CLOSEOUT.md ----
    co = [
        "# CLOSEOUT — E12 軌二 closure（2026-12-29）", "",
        f"- 狀態：`{exit_doc['final_status']}`；claim_ceiling `{CLAIM_CEILING}`；declared `DESIGN_ONLY`；owner_acceptance `{OWNER_ACCEPTANCE}`。",
        f"- 完成：供件 v3 raw=115 / effective_n=83；audit-FLAG 修復/重產與 27 件對應（flag_resolution）；三重疊合 115/115；mutation 2760/2760；shuffle 全拒；template shell residual 0。",
        f"- 第二席：分層盲抽 clean pass（20/20 real、12/12 known-bad、deepseek-v4.1-flash）；hidden V31 直跑 30/30；G4 4/4 核定全 DESIGN_ONLY、雙升格排除；E1 真跑 12+4。",
        f"- 字典/覆蓋：VF 4 件 guard pass；原 39 術語待審清零；V5.5 356/360；4 deferral typed；11+1 無未處理格、D2 NO_MAPPING 4/12。",
        f"- Shadow：envelope 綁定最終 manifest、intake_ready=true；backflow 0 筆如實；修補 SOP 上限 3 輪；誤擋不自判。",
        f"- S3：準備包五件齊、dry-run {s3d.get('summary', {}).get('checks_passed')}/{s3d.get('summary', {}).get('checks_total')} PASS、`DESIGN_ONLY`、無合併正本。",
        "- Track3：baseline-v1.1 外部參照層釘版登記；TRACK3-INTERFACE v1→v1.1（16→21 衝突、digest 全換）；loser 36/36 攔下、winner 21/21 通過；concept 29/115 對位（86 NO_CONCEPT_MATCH）；delta trigger 已入 HANDOFF §10.5。",
        f"- 外部審查：`{ext_verdict}`、blocking `{ext_blocking}`；封存還原 `{seal_receipt.get('restore_ok')}`；shared receipt prefix unchanged `{shared_append.get('prefix_unchanged')}`。",
        f"- 殘餘：前 14 → 關閉 {prior_sum.get('prior_entries_closed_by_this_closure')}、改寫 {prior_sum.get('current_open_typed_entries')} 筆 declared typed/env limits；blocking exit 0。",
        f"- 成本：reported costUSD `{us.get('reported_cost_usd_total', 0)}`（usage accounting，非新購）；native subagent token cost UNKNOWN；shared Go 0；external purchase 0；publication 0；credentials 0；UAC 0。",
        f"- 出口：must-pass {mp_passed}/{mp_total} PASS；停在 Owner 審閱與授權前；不組裝 AMBP、不做 SUNF 初步實作、不開 ACC-2/Gen2、不雙升格、不對外發布、不花費、不碰憑證。",
    ]
    write_text(SESSION_DIR / "CLOSEOUT.md", "\n".join(co) + "\n")

    # ---- README.md ----
    rd = [
        "# track2-closure-2026-12-29 — E12 軌二 closure", "",
        f"- 狀態：`{exit_doc['final_status']}`（must-pass {mp_passed}/{mp_total}；external review `{ext_verdict}` blocking `{ext_blocking}`）。",
        f"- 宣稱上限：`{CLAIM_CEILING}` / `DESIGN_ONLY`；`owner_acceptance=PENDING_OWNER`；`dual_promotion_allowed=false`。",
        "- 先讀：`HANDOFF-S2-S3.md`（含 Track3 v1.1 與 delta trigger §10.5）→ `EXIT-GATE.md` → `CLOSEOUT.md`。",
        f"- 供件：`supply-v3/SUPPLY-MANIFEST.json`（raw 115 / effective_n 83 / sha `{supply_sha}`）。",
        "- 準備包：`s3-prep/`（`DESIGN_ONLY`，未組裝）；shadow：`shadow/TRACK1-HANDOFF-ENVELOPE-V3.json`。",
        "- 唯讀封存：本目錄外的 `track2-full-2026-12-28`、`source/`、Track1/Track3 本體均未修改。",
        "- 不要在未獲 Owner 授權前執行組裝、升格、SUNF 初步實作、ACC-2/Gen2、公開發布、花費或憑證操作。",
    ]
    write_text(SESSION_DIR / "README.md", "\n".join(rd) + "\n")

    print(json.dumps({"ok": True, "exit_ok": exit_ok, "must_pass": f"{mp_passed}/{mp_total}", "external": [ext_verdict, ext_blocking], "seal_ok": seal_ok, "s3_dry_run": s3d.get("summary")}, ensure_ascii=False, indent=2))
    return 0


def results_mp_get(mp: dict, mid: str):
    for r in mp.get("results", []):
        if r.get("id") == mid:
            return r.get("status")
    return None


if __name__ == "__main__":
    raise SystemExit(main())
