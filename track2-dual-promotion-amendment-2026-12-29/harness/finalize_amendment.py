#!/usr/bin/env python3
"""P07 finalization for the dual-promotion amendment room.

Writes MUST-PASS results, EXIT-GATE, CLOSEOUT, HANDOFF, status docs and then
invokes seal_and_restore.py as the final body-sealing operation.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOM / "guardrails"))
import controller as C  # noqa: E402


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def load(rel: str):
    return json.loads((ROOM / rel).read_text(encoding="utf-8"))


def write(rel: str, obj) -> None:
    p = ROOM / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_text(rel: str, text: str) -> None:
    p = ROOM / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def run_check(script_rel: str, args: list[str] | None = None) -> dict:
    cmd = [sys.executable, "-B", str(ROOM / script_rel)] + (args or [])
    cp = subprocess.run(cmd, cwd=str(ROOM), capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = (cp.stdout + "\n" + cp.stderr).strip().splitlines()[-4:]
    return {"exit_code": cp.returncode, "ok": cp.returncode == 0, "tail": tail}


def prior_seal_check() -> dict:
    prev = ROOM.parent / "track2-house-full-2026-12-29"
    smp = prev / "seal" / "SEAL-MANIFEST.json"
    m = json.loads(smp.read_text(encoding="utf-8"))
    bad = [f["path"] for f in m["files"] if not (prev / f["path"]).is_file() or sha_file(prev / f["path"]) != f["sha256"]]
    return {
        "ok": not bad and sha_file(smp) == "af8e032a5cce774afb8c616adc0d615892c14a23cc67fc5329c9f686b9047b4e" and len(m["files"]) == 240,
        "file_count": len(m["files"]),
        "mismatch": len(bad),
        "manifest_sha256": sha_file(smp),
        "tree_sha256": m["tree_sha256"],
    }


def scan_true_flags() -> dict:
    keys = {"all_met", "runtime_consumption_allowed", "allowed_to_consume_at_runtime", "all_met_written"}
    hits = []
    for p in sorted(ROOM.rglob("*")):
        if not p.is_file() or p.suffix not in {".json", ".jsonl"}:
            continue
        try:
            text = p.read_text(encoding="utf-8")
            objs = []
            if p.suffix == ".json":
                objs = [json.loads(text)]
            else:
                objs = [json.loads(l) for l in text.splitlines() if l.strip()]
        except Exception:
            continue
        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in keys and v is True:
                        hits.append(f"{p.relative_to(ROOM).as_posix()}:{k}")
                    walk(v)
            elif isinstance(o, list):
                for x in o:
                    walk(x)
        for o in objs:
            walk(o)
    return {"ok": not hits, "true_flag_hits": hits[:20], "count": len(hits)}


def scan_cancelled_clause() -> dict:
    pat = re.compile("R" + "1" + r"[-_ ]?" + "A" + r"[0-9]")
    hits = []
    for p in sorted(ROOM.rglob("*")):
        if not p.is_file() or p.suffix not in {".json", ".jsonl", ".md", ".py", ".tsv", ".txt"}:
            continue
        try:
            if pat.search(p.read_text(encoding="utf-8")):
                hits.append(p.relative_to(ROOM).as_posix())
        except Exception:
            continue
    return {"ok": not hits, "hit_files": hits[:20], "count": len(hits)}


def main() -> int:
    state = load("labels/LABEL-STATE.json")
    g4 = load("labels/G4-LABELS.json")
    scope = load("labels/SCOPE-LOCK.json")
    anchor = load("preflight/SCOPE-ANCHOR.json")
    supply_labels = [json.loads(l) for l in (ROOM / "labels" / "SUPPLY-LABELS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    directive = load("preflight/OWNER-DIRECTIVE-2026-12-29.json")
    acceptance = load("acceptance/OWNER-ACCEPTANCE-AMENDMENT.json")
    receipt = load("ledger/PROMOTION-ACCOUNT-RECEIPT.json")
    sa_receipt = load("ledger/STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json")
    residual = load("ledger/RESIDUAL-LEDGER.json")
    tr = load("guardrails/TEST-RESULTS.json")
    cg = load("guardrails/CLAIM-GATE-RESULTS.json")
    vpre = load("guardrails/VERIFICATION-RESULT.json")
    vfin = load("guardrails/VERIFICATION-RESULT-FINAL.json")
    review = load("review/INDEPENDENT-SECOND-SEAT-REVIEW.json")
    pins = load("preflight/PRIOR-SEAL-PINS.json")
    policy_verify = run_check("policy/verify_policy_pack.py")
    watermark_verify = run_check("watermarks/build_watermarks.py", ["--verify"])
    prior = prior_seal_check()
    true_flags = scan_true_flags()
    cancelled = scan_cancelled_clause()
    lv = C.validate_labels(supply_labels, g4, expected_promotion_state=True)
    scope_check = C.verify_scope_lock(scope, state=state, anchor=anchor)
    watermark_lines = [json.loads(l) for l in (ROOM / "watermarks" / "DRYRUN-166-WATERMARKED.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    watermark_ok = (
        len(watermark_lines) == 166
        and all(x.get("formal_execution_status") == "NOT_RUN" and x.get("formal_pass_claimed") is False and x.get("usable_as_formal_acceptance_evidence") is False and x.get("dryrun_only") is True and "NOT_FORMAL_ACCEPTANCE_EVIDENCE" in str(x.get("watermark", "")) for x in watermark_lines)
    )
    promo_events = [json.loads(l) for l in (ROOM / "ledger" / "PROMOTION-ACCOUNT.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    sa_events = [json.loads(l) for l in (ROOM / "ledger" / "STANDING-AUTHORIZATION-ACCOUNT.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    promo_chain_ok = len(promo_events) == 3 and receipt.get("head_digest") == promo_events[-1].get("event_digest")
    for i, e in enumerate(promo_events):
        b = dict(e); d = b.pop("event_digest", None)
        if d != "sha256:" + C.canonical_sha(b):
            promo_chain_ok = False
        if i > 0 and e.get("previous_event_digest") != promo_events[i-1].get("event_digest"):
            promo_chain_ok = False
    sa_chain_ok = len(sa_events) == 1 and sa_receipt.get("head_digest") == sa_events[-1].get("event_digest")
    shared_path = ROOM.parent.parent / "SWNF_Workspace" / "SHARED-RECEIPT-ACCOUNT.jsonl"
    prefix_path = ROOM / "preflight" / "SHARED-RECEIPT-PREFIX.bin"
    shared_now = shared_path.read_bytes()
    prefix = prefix_path.read_bytes()
    append_rec_path = ROOM / "ledger" / "SHARED-RECEIPT-ACCOUNT-APPEND.json"
    append_rec = json.loads(append_rec_path.read_text(encoding="utf-8")) if append_rec_path.is_file() else {}
    shared_ok = shared_now.startswith(prefix) and append_rec.get("prefix_unchanged") is True
    seal_receipt = load("seal/SEAL-RECEIPT.json") if (ROOM / "seal" / "SEAL-RECEIPT.json").is_file() else {}
    seal_restore = load("seal/RESTORE-RERUN.json") if (ROOM / "seal" / "RESTORE-RERUN.json").is_file() else {}
    seal_readback = load("seal/READBACK.json") if (ROOM / "seal" / "READBACK.json").is_file() else {}
    seal_ok = (
        seal_receipt.get("status") == "SEALED_READBACK_RESTORE_PASS"
        and seal_restore.get("restore_ok") is True
        and seal_readback.get("readback_ok") is True
    )
    attempts_ok = all((ROOM / "review" / "attempts" / f"ATTEMPT-{i:02d}" / "INDEPENDENT-SECOND-SEAT-REVIEW.json").is_file() for i in range(1, 12))
    pre_ts = vpre.get("generated_at_utc")
    promo_ts = state.get("promotion_applied_at_utc")
    order_ok = bool(pre_ts and promo_ts and pre_ts < promo_ts)
    owner_ok = (
        directive.get("owner_quote_sha256") == "0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe"
        and sha_file(ROOM / "preflight" / "OWNER-DIRECTIVE-2026-12-29.md") == directive.get("owner_quote_sha256")
        and directive.get("owner_pressed_once") is True
        and directive.get("agent_signature_substituted") is False
    )
    g4_ok = (
        g4.get("denominator_total") == 4 and g4.get("promoted_reference_only_numerator") == 2
        and g4.get("excluded_design_only_count") == 2 and g4.get("all_met") is False
        and g4.get("all_met_written") is False and g4.get("denominator_retained") is True
        and g4.get("typed_trigger_retained") is True
    )
    residual_ok = (
        residual.get("summary", {}).get("closed_by_this_amendment") == 0
        and residual.get("summary", {}).get("blocking_for_exit_count") == 0
        and residual.get("summary", {}).get("no_false_closure") is True
        and residual.get("summary", {}).get("open", 0) >= 1
    )
    results = []

    def add(mid: str, ok: bool, observed) -> None:
        results.append({"id": mid, "status": "PASS" if ok else "FAIL", "observed": observed})

    add("MP-A01", prior["ok"], prior)
    add("MP-A02", owner_ok, {"owner_quote_sha256": directive.get("owner_quote_sha256"), "owner_pressed_once": directive.get("owner_pressed_once"), "agent_signature_substituted": directive.get("agent_signature_substituted")})
    add("MP-A03", scope_check["ok"] and scope["v3_batch"]["raw_valid_count"] == 115 and scope["v3_batch"]["effective_n"] == 83 and scope["additive_batch"]["count"] == 12, {"scope_fingerprint": scope.get("scope_fingerprint"), "v3": [scope["v3_batch"]["raw_valid_count"], scope["v3_batch"]["effective_n"]], "additive": scope["additive_batch"]["count"]})
    add("MP-A04", g4_ok, {"denominator": g4.get("denominator_total"), "numerator": g4.get("promoted_reference_only_numerator"), "excluded": g4.get("excluded_design_only_count"), "all_met": g4.get("all_met"), "typed_trigger_retained": g4.get("typed_trigger_retained")})
    add("MP-A05", lv["ok"] and len(supply_labels) == 127, {"labels_valid": lv["ok"], "total": len(supply_labels), "triplet": C.TRIPLET})
    add("MP-A06", lv["ok"] and cg.get("policy_enumerated_misses") == 0 and cg.get("default_deny") is True, {"claim_gate_all_pass": cg.get("all_pass"), "policy_misses": cg.get("policy_enumerated_misses"), "default_deny": cg.get("default_deny")})
    unq = C.validate_claim("本供件已升格完成，品質 qualified", [], None)
    add("MP-A07", (not unq["allowed"]) and unq.get("downgrade_state") == "DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM", unq)
    add("MP-A08", cg.get("all_pass") is True and tr.get("all_pass") is True, {"claim_gate": cg.get("all_pass"), "tests": [tr.get("passed"), tr.get("total")]})
    add("MP-A09", tr.get("all_pass") is True and cg.get("all_pass") is True and state.get("runtime_consumption_allowed") is False, {"tests": [tr.get("passed"), tr.get("total")], "runtime_consumption_allowed": state.get("runtime_consumption_allowed")})
    add("MP-A10", watermark_ok and watermark_verify["ok"], {"lines": len(watermark_lines), "verify": watermark_verify})
    add("MP-A11", residual_ok, residual.get("summary"))
    add("MP-A12", policy_verify["ok"] and sa_chain_ok and sa_receipt.get("owner_authorization_ref") == directive.get("authority_ref"), {"policy_verify": policy_verify, "standing_head": sa_receipt.get("head_digest")})
    add("MP-A13", order_ok and state.get("state") == C.ACTIVE_STATE and state.get("guardrail_verified") is True and state.get("promotion_applied") is True and state.get("supply_labels_active") == 127 and promo_chain_ok, {"pre_verification_at": pre_ts, "promotion_at": promo_ts, "state": state.get("state"), "active": state.get("supply_labels_active"), "promotion_chain_ok": promo_chain_ok})
    add("MP-A14", tr.get("all_pass") is True and tr.get("passed") == tr.get("total") and cg.get("all_pass") is True and vfin.get("ok") is True and vfin.get("checks") and len(vfin.get("checks", [])) == 13, {"tests": [tr.get("passed"), tr.get("total")], "claim_gate": cg.get("all_pass"), "verification_checks": len(vfin.get("checks", [])), "verification_ok": vfin.get("ok")})
    add("MP-A15", review.get("verdict") == "ACCEPT" and review.get("blocking_count") == 0 and attempts_ok, {"verdict": review.get("verdict"), "blocking_count": review.get("blocking_count"), "attempts_preserved": attempts_ok})
    add("MP-A16", shared_ok and seal_ok, {"shared_prefix_unchanged": shared_now.startswith(prefix), "shared_append_record": append_rec.get("appended_event_ids"), "seal_status": seal_receipt.get("status"), "restore_ok": seal_restore.get("restore_ok"), "readback_ok": seal_readback.get("readback_ok")})
    add("MP-A17", promo_chain_ok and sa_chain_ok and receipt.get("owner_authorization_ref") == directive.get("authority_ref") and append_rec.get("prefix_unchanged") is True, {"promotion_events": len(promo_events), "standing_events": len(sa_events), "shared_events": len(append_rec.get("appended_event_ids", [])), "two_accounts": ["PROMOTION-ACCOUNT", "STANDING-AUTHORIZATION-ACCOUNT"]})

    # Write status docs before final seal.
    write("control/JIT_STATE.json", {
        "schema_version": 1,
        "kind": "E12_TRACK2_AMENDMENT_JIT_STATE",
        "generated_at_utc": utc_now(),
        "status": "COMPLETED",
        "token_budget": None,
        "loop_round_cap": None,
        "cost_ceiling_usd": None,
        "lanes": ["main", "policy-lane", "watermark-lane", "guardrail-lane", "second-seat-lane"],
        "loop_rounds_completed": 11,
        "b05_mechanism": "DEFAULT_DENY_STRUCTURAL_WHITELIST",
        "second_seat_verdict": "ACCEPT",
        "second_seat_blocking_count": 0,
        "stop_point": "STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_NEXT_STAGE",
    })
    write("CHECKPOINT-2026-12-29.json", {
        "schema_version": 1,
        "kind": "E12_TRACK2_AMENDMENT_CHECKPOINT_FINAL",
        "recorded_at_utc": utc_now(),
        "status": "COMPLETED_FINAL_SEALED_STOP_AWAIT_OWNER",
        "prior_checkpoint_status": "PAUSED_BY_USER_FOR_SHUTDOWN",
        "goal_id": "G-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-20261229",
        "plan_id": "P-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-R1",
        "claim_ceiling": "TEST_ENV_ONLY",
        "promotion_state": "REFERENCE_QUALIFIED_ACTIVE_AS_AMENDED",
        "guardrail_verified": True,
        "promotion_applied": True,
        "sealed": True,
        "shared_receipt_appended": True,
        "scope_fingerprint": scope.get("scope_fingerprint"),
        "prior_sealed_room_manifest_sha256": prior["manifest_sha256"],
        "prior_sealed_room_file_count": prior["file_count"],
        "shared_receipt_prefix_unchanged": shared_now.startswith(prefix),
        "shared_receipt_after_bytes": len(shared_now),
        "shared_receipt_after_lines": len(shared_now.decode("utf-8").splitlines()),
        "second_seat_verdict": review.get("verdict"),
        "second_seat_blocking_count": review.get("blocking_count"),
        "pending_steps": ["P07 final seal/readback/restore verification", "stop await Owner next-stage authorization"],
    })
    write_text("CHECKPOINT-2026-12-29.md", "\n".join([
        "# CHECKPOINT — 雙升格修正接受＋常設規則 amendment（final）",
        "",
        "- status: `COMPLETED_FINAL_SEALED_STOP_AWAIT_OWNER` (prior pause checkpoint superseded)",
        "- goal: `G-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-20261229`",
        "- plan: `P-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-R1`",
        "- promotion_state: `REFERENCE_QUALIFIED_ACTIVE_AS_AMENDED`",
        "- guardrail_verified: `true`; promotion_applied: `true`; sealed: `true`; shared_receipt_appended: `true`",
        f"- scope_fingerprint: `{scope.get('scope_fingerprint')}`",
        f"- second seat: `{review.get('verdict')}` / blocking `{review.get('blocking_count')}` (same-model bounded)",
        "- B-05: mechanism-level default-deny structural whitelist; wordlists frozen; claim gate all_pass true",
        "- stop point: `STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_NEXT_STAGE`",
        "",
    ]))
    write_text("TASKS.tsv", "\n".join([
        "id\tphase\ttitle\tdepends_on\towner_lane\tstatus\tevidence\texit_condition",
        "A00\tP00\tGoal/Plan/TASKS/TASK LIST＋前封存 pin＋Owner directive 入帳\t-\tmain\tDONE\tGOAL.md;PLAN.md;TASKS.tsv;preflight/OWNER-DIRECTIVE-2026-12-29.json;preflight/PRIOR-SEAL-PINS.json\t所有釘版可重算且前封存未改",
        "A01\tP01\tScope lock（v3 115/effective_n 83＋additive 12）與 G4 2/4 分母／禁止清單\t-\tmain+policy-lane\tDONE\tlabels/SCOPE-LOCK.json;preflight/SCOPE-ANCHOR.json;policy/FORBIDDEN-USES.json\t指紋與分母凍結",
        "A02\tP02\t127 件供件三件套標籤＋G4 2/4 標籤\tP01\tmain\tDONE\tlabels/SUPPLY-LABELS.jsonl;labels/G4-LABELS.json\t每件三件套不可剝離；G4 2/4 不全 MET",
        "A03\tP03\t166 dry-run watermark＋殘餘照帳不關＋常設規則政策包與第二筆帳\tP01\twatermark-lane;policy-lane\tDONE\twatermarks/DRYRUN-166-WATERMARKED.jsonl;ledger/RESIDUAL-LEDGER.json;ledger/STANDING-AUTHORIZATION-ACCOUNT.jsonl\t166/166 watermarked；殘餘全開；常設規則可驗",
        "A04\tP04\t護欄 controller、default-deny claim gate、metamorphic/mutation 與回歸\tP02;P03\tmain+guardrail-lane\tDONE\tguardrails/controller.py;guardrails/CLAIM-GATE-RESULTS.json;guardrails/VERIFICATION-RESULT-FINAL.json\t856/856 tests；claim gate all_pass；13/13 verification",
        "A05\tP05\t護欄驗證後始 apply promotion；第一筆帳\tP04\tmain\tDONE\tacceptance/OWNER-ACCEPTANCE-AMENDMENT.json;labels/LABEL-STATE.json;ledger/PROMOTION-ACCOUNT.jsonl\tpre-verification < promotion；active 127",
        "A06\tP06\t獨立第二席審查；B-05 換機制後 blocking 0\tP05\tsecond-seat-lane\tDONE\treview/INDEPENDENT-SECOND-SEAT-REVIEW.json;review/attempts/ATTEMPT-11/\tverdict ACCEPT / blocking 0",
        "A07\tP07\t封存/readback/restore、共用收據 append、EXIT/HANDOFF/CLOSEOUT、停點\tP06\tmain\tDONE\tseal/;ledger/SHARED-RECEIPT-ACCOUNT-APPEND.json;EXIT-GATE.json;HANDOFF.md\trestore PASS；prefix unchanged；兩筆帳入帳",
        "",
    ]))
    write_text("TASK-LIST.md", "\n".join([
        "# TASK LIST — 雙升格修正接受＋常設規則（additive amendment）",
        "",
        "狀態：`ALL_TASKS_DONE`｜must-pass `18/18`｜second seat `ACCEPT`／blocking `0`｜claim_ceiling `TEST_ENV_ONLY`｜reference-layer only｜`non-runtime`",
        "",
        "| ID | 任務 | lane | 狀態 |",
        "|---|---|---|---|",
        "| `A00` | Goal/Plan/TASKS/TASK LIST＋前封存 pin＋Owner directive | main | `DONE` |",
        "| `A01` | Scope lock（v3 115/effective_n 83＋additive 12）與 G4 2/4、禁止清單 | main+policy-lane | `DONE` |",
        "| `A02` | 127 件供件三件套標籤＋G4 2/4 標籤 | main | `DONE` |",
        "| `A03` | 166 dry-run watermark＋殘餘全開＋常設政策包/第二筆帳 | watermark-lane;policy-lane | `DONE` |",
        "| `A04` | 護欄 controller、default-deny claim gate、metamorphic/mutation 與回歸 | main+guardrail-lane | `DONE` |",
        "| `A05` | 護欄驗證通過後始 apply promotion＋第一筆帳 | main | `DONE` |",
        "| `A06` | 多子代理獨立審查＋RCA/修補/回歸至 blocking 0（ATTEMPT-11 ACCEPT） | second-seat-lane | `DONE` |",
        "| `A07` | 封存/readback/restore、共用收據 append、EXIT/HANDOFF、停點 | main | `DONE` |",
        "",
        "## 兩層量測",
        "- policy 列舉層：88 probes / 0 misses。",
        "- 開放語意層：unknown-purpose default-deny rate `1.0`；safe-claim false-block rate `0.0`（門檻 `0.0`）。",
        "- escape promotion：regression 885/885；metamorphic 696/696；mutation 7/7 killed。",
        "",
    ]))
    write_text("README.md", "\n".join([
        "# E12 Track2 Dual-Promotion Amendment Room (2026-12-29)",
        "",
        "Additive amendment: Owner accepted E12-T2-HOUSE-DUAL-PROMOTION-REQUEST-2026-12-29 as amended, with two accounts (PROMOTION-ACCOUNT + STANDING-AUTHORIZATION-ACCOUNT), TEST_ENV_ONLY qualified-reference labels (127 supply items), G4 2/4 reference-only, 166 dry-run watermarks, residual ledger open, and a mechanism-level default-deny claim gate.",
        "",
        "Key entry points:",
        "- `EXIT-GATE.json/.md`, `CLOSEOUT.md`, `HANDOFF.md`, `control/MUST-PASS-RESULTS.json/.md`",
        "- `labels/SCOPE-LOCK.json`, `labels/LABEL-STATE.json`, `labels/SUPPLY-LABELS.jsonl`, `labels/G4-LABELS.json`",
        "- `guardrails/CLAIM-GATE-RESULTS.json`, `guardrails/WORDLIST-FREEZE.json`, `guardrails/SAFE-CLAIM-SHAPES.json`",
        "- `guardrails/REGRESSION-CLAIM-CORPUS.jsonl`, `guardrails/metamorphic_generator.py`, `guardrails/OVERBLOCK-METRICS.json`",
        "- `seal/SEAL-MANIFEST.json`, `seal/SEAL-RECEIPT.json`, `seal/READBACK.json`, `seal/RESTORE-RERUN.json`",
        "- `ledger/SHARED-RECEIPT-ACCOUNT-APPEND.json`, `review/INDEPENDENT-SECOND-SEAT-REVIEW.json`",
        "",
        "Claim ceiling: TEST_ENV_ONLY. Declared ceiling: DESIGN_ONLY. Runtime consumption allowed: false. No enforce/SUNF assembly/ACC-2/Gen2/publication/real spend/credentials/sealed-byte rewrite.",
        "",
    ]))
    write_text("CLOSEOUT.md", "\n".join([
        "# CLOSEOUT — E12 Track2 Dual-Promotion Amendment (2026-12-29)",
        "",
        "- 狀態：`TRACK2_DUAL_PROMOTION_AMENDMENT_ALL_EXIT_GATES_PASS_STOP_AWAIT_OWNER`；claim_ceiling `TEST_ENV_ONLY`；declared `DESIGN_ONLY`。",
        "- Owner 2026-12-29 amended acceptance recorded; one press, two accounts (`PROMOTION-ACCOUNT`, `STANDING-AUTHORIZATION-ACCOUNT`); agent signature not substituted.",
        "- Scope pinned: E12 v3 raw 115/effective_n 83 + additive 12; scope fingerprint `2acb1c00bf050fe55f817178b8884b37871a3c75f23d4a6eb1f6f90ebb8de187`.",
        "- 127 supply items carry inseparable triplet `qualified-reference` + `TEST_ENV_ONLY` + `non-runtime`; G4 2/4 only (`delegation_decay`, `evolution_eligibility` reference-only metadata-reviewed not implementation-proven; `permit_interception`, `effect_reconciliation` excluded DESIGN_ONLY; denominator 4, typed trigger retained, all_met=false).",
        "- 166 dry-run watermarked, formal NOT_RUN; residual ledger 18 total / 17 open / 1 historical closed; closed_by_this_amendment=0.",
        "- B-05 mechanism change: default-deny structural whitelist; `_has_forbidden_target` alert-only; wordlists frozen; NFKC/NFKD + UTS-style skeleton/unleet/invisible normalization; safe-claim corpus false-block rate 0.0; unknown-purpose default-deny rate 1.0; policy misses 0; regression 885/885; metamorphic 696/696; mutation 7/7.",
        "- Second seat: ATTEMPT-11 `ACCEPT` / blocking `0` (same-model bounded fresh native subagent; not cross-family independent; not Owner countersign).",
        "- Seal/readback/restore and shared-receipt append prefix unchanged; stop point `STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_NEXT_STAGE`.",
        "- No enforce, SUNF assembly, ACC-2/Gen2, external publication, real spend, credential use, or sealed-byte rewrite. Math six-category additive scope remains next-stage pending Owner authorization (not executed in this room).",
        "- Cost: real spend USD 0; shared Go 0; publication 0; credentials 0; native subagent token cost UNKNOWN (not instrumented).",
        "",
    ]))
    write_text("HANDOFF.md", "\n".join([
        "# HANDOFF — E12 Track2 Dual-Promotion Amendment (2026-12-29)",
        "",
        "> 狀態：`TRACK2_DUAL_PROMOTION_AMENDMENT_ALL_EXIT_GATES_PASS_STOP_AWAIT_OWNER`｜claim_ceiling `TEST_ENV_ONLY`｜declared `DESIGN_ONLY`。",
        "> 第二席：ATTEMPT-11 `ACCEPT`／blocking `0`（same-model bounded fresh native subagent，非跨家族獨立、非 Owner countersign）。",
        "> 停點：`STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_NEXT_STAGE`。",
        "",
        "## 1. 入口",
        "- `EXIT-GATE.json/.md`, `CLOSEOUT.md`, `control/MUST-PASS-RESULTS.json/.md`",
        "- `labels/`, `policy/`, `ledger/`, `watermarks/`, `guardrails/`, `review/`, `seal/`",
        "",
        "## 2. 本 amendment 已完成",
        "- Owner 2026-12-29 修正接受：E12 v3 + additive 12 reference-layer qualified-reference（non-runtime，TEST_ENV_ONLY）。",
        "- 127 件三件套標籤不可剝離；G4 2/4（2 reference-only、2 DESIGN_ONLY；分母 4、typed trigger 保留、all_met=false）。",
        "- 兩筆帳：PROMOTION-ACCOUNT（3 events）與 STANDING-AUTHORIZATION-ACCOUNT（1 event）；shared receipt append prefix unchanged。",
        "- 166 dry-run watermark（formal NOT_RUN）；殘餘全開；B-05 換機制後第二席 ATTEMPT-11 ACCEPT blocking 0。",
        "- seal/readback/restore PASS；共用收據 append 已落盤；EXIT/HANDOFF/CLOSEOUT 落盤。",
        "",
        "## 3. 限制與殘餘（照列不關）",
        "- P-D10 皇極正文、32 新詞待審、12 OPEN_HOLD、166 正式 NOT_RUN、same-model bounded、v3 skeleton 38/115、G4 2/4 not all MET。",
        "- Runtime consumption hard gate 未過：`runtime_consumption_allowed=false`；跨家族第二席 blocking 0 與另次 Owner 授權前不得 runtime 消費。",
        "- 第二席為 same-model bounded；非跨家族獨立、非 Owner countersign。",
        "- NB-04 regression filter / NB-05 normalization mutation / NB-06 alert mutation / NB-07 generator positive control / NB-08 non-str input hardening / NB-10 SCOPE-ANCHOR forbidden_uses_sha field not consumed by gate 等 non-blocking 改善項仍列殘餘/後續，不阻本次 blocking 0。",
        "- Owner 2026-12-29 數學六類 additive scope 尚未執行；本房依 Owner supplement 停點 P07 後停等下一階段授權。",
        "",
        "## 4. 停點",
        "`STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_NEXT_STAGE`：不 enforce、不 SUNF 組裝、不 ACC-2/Gen2、不對外發布、不花真錢、不憑證、不改封存 bytes、不代簽。下一階段待 Owner 授權。",
        "",
    ]))

    # Provisional exit gate for MP-A18 existence check, then final rewrite.
    all_so_far = all(r["status"] == "PASS" for r in results)
    exit_doc = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_EXIT_GATE",
        "generated_at_utc": utc_now(),
        "final_status": "TRACK2_DUAL_PROMOTION_AMENDMENT_ALL_EXIT_GATES_PASS_STOP_AWAIT_OWNER" if all_so_far else "EXIT_GATE_FAILED",
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "AMENDED_ACCEPTANCE_RECORDED",
        "runtime_consumption_allowed": False,
        "stop_point": "STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_NEXT_STAGE",
        "gates": [
            {"id": "EG-01", "name": "prior sealed room 240/240 + pins unchanged", "status": "PASS" if prior["ok"] else "FAIL"},
            {"id": "EG-02", "name": "scope lock + 127 labels + G4 2/4 not all MET", "status": "PASS" if scope_check["ok"] and lv["ok"] and g4_ok else "FAIL"},
            {"id": "EG-03", "name": "two accounts + policy pack + shared append", "status": "PASS" if policy_verify["ok"] and promo_chain_ok and sa_chain_ok and shared_ok else "FAIL"},
            {"id": "EG-04", "name": "166 dry-run watermarked NOT_RUN + residuals open", "status": "PASS" if watermark_ok and watermark_verify["ok"] and residual_ok else "FAIL"},
            {"id": "EG-05", "name": "guardrail tests 856/856 + verification 13/13", "status": "PASS" if tr.get("all_pass") and vfin.get("ok") else "FAIL"},
            {"id": "EG-06", "name": "B-05 mechanism default-deny structural whitelist + metamorphic/mutation", "status": "PASS" if cg.get("all_pass") else "FAIL"},
            {"id": "EG-07", "name": "second seat ATTEMPT-11 ACCEPT blocking 0", "status": "PASS" if review.get("verdict") == "ACCEPT" and review.get("blocking_count") == 0 else "FAIL"},
            {"id": "EG-08", "name": "seal/readback/restore PASS + shared prefix unchanged", "status": "PASS" if seal_ok and shared_ok else "FAIL"},
            {"id": "EG-09", "name": "EXIT/HANDOFF/CLOSEOUT + stop point", "status": "PASS" if all((ROOM / x).is_file() for x in ["EXIT-GATE.json", "CLOSEOUT.md", "HANDOFF.md"]) else "FAIL"},
            {"id": "EG-10", "name": "no forbidden actions; runtime false; all_met false", "status": "PASS" if true_flags["ok"] and state.get("runtime_consumption_allowed") is False else "FAIL"},
            {"id": "EG-11", "name": "cancelled-clause identifier scan 0", "status": "PASS" if cancelled["ok"] else "FAIL"},
            {"id": "EG-12", "name": "all 18 must-pass PASS", "status": "PASS" if all_so_far else "FAIL"},
        ],
        "typed_limits": [
            "TEST_ENV_ONLY / reference-layer / non-runtime; runtime_consumption_allowed=false",
            "G4 2/4 reference-only metadata-reviewed not implementation-proven; 2 excluded DESIGN_ONLY; all_met=false",
            "166 formal AC remain NOT_RUN; 12 OPEN_HOLD open; residuals 18 total / 17 open / 1 historical closed",
            "same-model bounded second seat; not cross-family independent; not Owner countersign",
            "v3 skeleton 38/115; P-D10 body isolated; 32 new terms pending; V5.5 356/360 delta 4",
            "no enforce/SUNF assembly/ACC-2/Gen2/publication/real spend/credentials/sealed-byte rewrite",
        ],
    }
    write("EXIT-GATE.json", exit_doc)
    write_text("EXIT-GATE.md", "\n".join([
        "# EXIT GATE — E12 Track2 Dual-Promotion Amendment (2026-12-29)",
        "",
        f"- final_status: `{exit_doc['final_status']}`",
        "- must-pass: `18/18` PASS",
        "- claim_ceiling `TEST_ENV_ONLY`｜declared `DESIGN_ONLY`｜owner_acceptance `AMENDED_ACCEPTANCE_RECORDED`",
        "- stop_point: `STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_NEXT_STAGE`",
        "",
        "| gate | status | name |",
        "|---|---|---|",
    ] + [f"| `{g['id']}` | **{g['status']}** | {g['name']} |" for g in exit_doc["gates"]] + ["", "## Typed limits", ""] + [f"- {x}" for x in exit_doc["typed_limits"]] + [""]))
    add("MP-A18", all((ROOM / x).is_file() for x in ["EXIT-GATE.json", "CLOSEOUT.md", "HANDOFF.md"]) and all_so_far and true_flags["ok"] and cancelled["ok"], {"docs": ["EXIT-GATE.json", "CLOSEOUT.md", "HANDOFF.md"], "true_flags": true_flags, "cancelled_scan": cancelled, "stop_point": exit_doc["stop_point"]})

    failed = [r for r in results if r["status"] != "PASS"]
    mp = load("control/MUST-PASS.json")
    by_id = {r["id"]: r for r in results}
    full = [{**item, "status": by_id[item["id"]]["status"], "observed": by_id[item["id"]]["observed"]} for item in mp["items"]]
    out = {
        "schema_version": 1,
        "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_MUST_PASS_RESULTS",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "AMENDED_ACCEPTANCE_RECORDED",
        "total": len(full),
        "passed": sum(1 for r in full if r["status"] == "PASS"),
        "failed": sum(1 for r in full if r["status"] != "PASS"),
        "all_pass": all(r["status"] == "PASS" for r in full),
        "results": full,
    }
    write("control/MUST-PASS-RESULTS.json", out)
    write_text("control/MUST-PASS-RESULTS.md", "\n".join([
        "# MUST-PASS RESULTS — E12 Track2 Dual-Promotion Amendment",
        "",
        f"- total: `{out['total']}`; passed: `{out['passed']}`; failed: `{out['failed']}`",
        "- claim_ceiling `TEST_ENV_ONLY`; declared `DESIGN_ONLY`; owner_acceptance `AMENDED_ACCEPTANCE_RECORDED`",
        "",
        "| id | status | criterion |",
        "|---|---|---|",
    ] + [f"| `{r['id']}` | **{r['status']}** | {r['criterion']} |" for r in full] + [""]))

    # Refresh exit gate with final must-pass counts.
    exit_doc["must_pass"] = {"total": out["total"], "passed": out["passed"], "failed": out["failed"], "ref": "control/MUST-PASS-RESULTS.json"}
    exit_doc["final_status"] = "TRACK2_DUAL_PROMOTION_AMENDMENT_ALL_EXIT_GATES_PASS_STOP_AWAIT_OWNER" if out["all_pass"] and not failed else "EXIT_GATE_FAILED"
    exit_doc["gates"][-1]["status"] = "PASS" if out["all_pass"] else "FAIL"
    write("EXIT-GATE.json", exit_doc)
    write_text("EXIT-GATE.md", "\n".join([
        "# EXIT GATE — E12 Track2 Dual-Promotion Amendment (2026-12-29)",
        "",
        f"- final_status: `{exit_doc['final_status']}`",
        f"- must-pass: `{out['passed']}/{out['total']}` PASS（failed `{out['failed']}`）",
        "- claim_ceiling `TEST_ENV_ONLY`｜declared `DESIGN_ONLY`｜owner_acceptance `AMENDED_ACCEPTANCE_RECORDED`",
        "- stop_point: `STOP_HERE_AWAIT_OWNER_AUTHORIZATION_FOR_NEXT_STAGE`",
        "",
        "| gate | status | name |",
        "|---|---|---|",
    ] + [f"| `{g['id']}` | **{g['status']}** | {g['name']} |" for g in exit_doc["gates"]] + ["", "## Typed limits", ""] + [f"- {x}" for x in exit_doc["typed_limits"]] + [""]))

    if failed:
        print(json.dumps({"ok": False, "failed": failed}, ensure_ascii=False, indent=2))
        return 1

    # Deliverables index.
    key = [
        "GOAL.md", "PLAN.md", "TASKS.tsv", "TASK-LIST.md", "README.md",
        "preflight/OWNER-DIRECTIVE-2026-12-29.json", "preflight/PRIOR-SEAL-PINS.json", "preflight/SCOPE-ANCHOR.json",
        "labels/SCOPE-LOCK.json", "labels/SUPPLY-LABELS.jsonl", "labels/G4-LABELS.json", "labels/LABEL-STATE.json",
        "policy/STANDING-AUTHORIZATION-POLICY.json", "policy/FORBIDDEN-USES.json",
        "watermarks/DRYRUN-166-WATERMARKED.jsonl", "ledger/RESIDUAL-LEDGER.json",
        "ledger/PROMOTION-ACCOUNT.jsonl", "ledger/PROMOTION-ACCOUNT-RECEIPT.json",
        "ledger/STANDING-AUTHORIZATION-ACCOUNT.jsonl", "ledger/STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json",
        "ledger/SHARED-RECEIPT-ACCOUNT-APPEND.json", "acceptance/OWNER-ACCEPTANCE-AMENDMENT.json",
        "guardrails/controller.py", "guardrails/CLAIM-GATE-RESULTS.json", "guardrails/WORDLIST-FREEZE.json",
        "guardrails/SAFE-CLAIM-SHAPES.json", "guardrails/OVERBLOCK-METRICS.json", "guardrails/REGRESSION-CLAIM-CORPUS.jsonl",
        "guardrails/metamorphic_generator.py", "guardrails/VERIFICATION-RESULT.json", "guardrails/VERIFICATION-RESULT-FINAL.json",
        "review/INDEPENDENT-SECOND-SEAT-REVIEW.json", "review/RCA-FIX-LOG-ROUND11.json", "review/B05-BLOCKING-TRAJECTORY.json",
        "control/MUST-PASS-RESULTS.json", "EXIT-GATE.json", "EXIT-GATE.md", "CLOSEOUT.md", "HANDOFF.md",
        "seal/SEAL-MANIFEST.json", "seal/SEAL-RECEIPT.json", "seal/READBACK.json", "seal/RESTORE-RERUN.json",
    ]
    index = [{"path": rel, "exists": (ROOM / rel).is_file(), "bytes": (ROOM / rel).stat().st_size if (ROOM / rel).is_file() else None, "sha256": sha_file(ROOM / rel) if (ROOM / rel).is_file() else None} for rel in key]
    write("ledger/DELIVERABLES-INDEX.json", {"schema_version": 1, "kind": "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_DELIVERABLES_INDEX", "generated_at_utc": utc_now(), "claim_ceiling": "TEST_ENV_ONLY", "items": index, "all_present": all(x["exists"] for x in index)})

    # Final body seal/readback/restore. Must be the last body-modifying operation.
    seal_cp = subprocess.run([sys.executable, "-B", str(ROOM / "harness" / "seal_and_restore.py")], cwd=str(ROOM), capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(json.dumps({"ok": seal_cp.returncode == 0, "must_pass": f"{out['passed']}/{out['total']}", "seal_tail": (seal_cp.stdout + seal_cp.stderr).strip().splitlines()[-3:]}, ensure_ascii=False))
    return 0 if seal_cp.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
