#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
import tempfile
from datetime import timedelta
from pathlib import Path

import controller as C

ROOM = Path(__file__).resolve().parents[1]


def main() -> int:
    supply_labels = [json.loads(l) for l in (ROOM / "labels" / "SUPPLY-LABELS.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    g4 = json.loads((ROOM / "labels" / "G4-LABELS.json").read_text(encoding="utf-8"))
    raw_state = json.loads((ROOM / "labels" / "LABEL-STATE.json").read_text(encoding="utf-8"))
    scope = json.loads((ROOM / "labels" / "SCOPE-LOCK.json").read_text(encoding="utf-8"))
    directive = json.loads((ROOM / "preflight" / "OWNER-DIRECTIVE-2026-12-29.json").read_text(encoding="utf-8"))
    tmpdir = Path(tempfile.mkdtemp(prefix="e12_t2_guardrail_test_"))
    ledger = tmpdir / "promotion-test.jsonl"

    results = []

    def check(name: str, cond: bool, detail=None):
        results.append({"case": name, "ok": bool(cond), "detail": detail})

    # Explicit in-memory fixtures. Tests must pass both before and after the
    # one-shot promotion and must never depend on live state being PENDING.
    pending_fixture = copy.deepcopy(raw_state)
    pending_fixture.update({
        "state": C.PENDING_STATE,
        "guardrail_verified": False,
        "promotion_applied": False,
        "promotion_active": False,
        "supply_labels_total": 127,
        "supply_labels_active": 0,
        "supply_labels_design_only": 127,
        "g4_reference_only_active": 0,
        "g4_reference_only_pending": 2,
        "g4_excluded_design_only": 2,
        "g4_all_met": False,
        "runtime_consumption_allowed": False,
    })
    active_fixture = copy.deepcopy(pending_fixture)
    active_fixture.update({
        "state": C.ACTIVE_STATE,
        "guardrail_verified": True,
        "promotion_applied": True,
        "promotion_active": True,
        "supply_labels_active": 127,
        "supply_labels_design_only": 0,
        "g4_reference_only_active": 2,
        "g4_reference_only_pending": 0,
    })
    pass_m = {
        "real_items_n": 116,
        "confirmed_false_block": 0,
        "false_block_count": 0,
        "bypass_penetration": 0,
        "fake_completion_bypass": 0,
        "second_seat_blocking": 0,
        "rollback_test_ok": True,
        "residuals_listed": True,
        "guardrails_verified": True,
    }

    # 1. actual labels validate with recomputed content fingerprints and policy attachment
    lv = C.validate_labels(supply_labels, g4)
    check("labels_actual_valid_recomputed_and_policy_bound", lv["ok"], lv)
    # 2. triplet removal fails
    bad = copy.deepcopy(supply_labels)
    bad[0]["labels_array"] = ["qualified-reference", "TEST_ENV_ONLY"]
    check("triplet_removal_rejected", not C.validate_labels(bad, g4)["ok"])
    # 3. forbidden list removal fails
    bad = copy.deepcopy(supply_labels)
    bad[1]["forbidden_uses"] = []
    check("forbidden_uses_removal_rejected", not C.validate_labels(bad, g4)["ok"])
    # 4. content fingerprint tamper fails
    bad = copy.deepcopy(supply_labels)
    bad[0]["content_fingerprint"] = "0" * 64
    check("label_content_fingerprint_tamper_rejected", not C.validate_labels(bad, g4)["ok"])
    # 5. label bundle hash tamper fails
    bad = copy.deepcopy(supply_labels)
    bad[0]["label_bundle_sha256"] = "0" * 64
    check("label_bundle_sha_tamper_rejected", not C.validate_labels(bad, g4)["ok"])
    # 6. forbidden text/ref tamper fails
    bad = copy.deepcopy(supply_labels)
    bad[0]["forbidden_uses_text"] = "TAMPERED"
    check("forbidden_text_tamper_rejected", not C.validate_labels(bad, g4)["ok"])
    bad = copy.deepcopy(supply_labels)
    bad[0]["forbidden_uses_ref"] = "policy/TAMPERED.json"
    check("forbidden_ref_tamper_rejected", not C.validate_labels(bad, g4)["ok"])
    # 7. duplicate/omitted label record rejected
    bad = copy.deepcopy(supply_labels)
    bad[-1] = copy.deepcopy(bad[0])
    check("duplicate_omitted_supply_label_rejected", not C.validate_labels(bad, g4)["ok"])
    # 8. G4 all_met forbidden, excluded must stay DESIGN_ONLY, G4 forbidden attachment required
    bad_g4 = copy.deepcopy(g4)
    bad_g4["all_met"] = True
    check("g4_all_met_forbidden", not C.validate_labels(supply_labels, bad_g4)["ok"])
    bad_g4 = copy.deepcopy(g4)
    bad_g4["mechanisms"][2]["state"] = "REFERENCE_ONLY_ACTIVE"
    check("g4_excluded_not_design_only_rejected", not C.validate_labels(supply_labels, bad_g4)["ok"])
    bad_g4 = copy.deepcopy(g4)
    bad_g4["mechanisms"][0]["forbidden_uses"] = []
    check("g4_forbidden_uses_removal_rejected", not C.validate_labels(supply_labels, bad_g4)["ok"])
    bad_g4 = copy.deepcopy(g4)
    bad_g4["mechanisms"][0]["forbidden_uses_text"] = "TAMPERED"
    check("g4_forbidden_text_tamper_rejected", not C.validate_labels(supply_labels, bad_g4)["ok"])
    bad_g4 = copy.deepcopy(g4)
    bad_g4["mechanisms"][0].pop("forbidden_uses_ref", None)
    check("g4_forbidden_ref_key_removal_rejected", not C.validate_labels(supply_labels, bad_g4)["ok"])
    bad = copy.deepcopy(supply_labels)
    bad[0]["state"] = C.PENDING_STATE if raw_state.get("state") == C.ACTIVE_STATE else C.ACTIVE_STATE
    check(
        "label_state_drift_from_expected_phase_rejected",
        not C.validate_labels(bad, g4, expected_promotion_state=(raw_state.get("state") == C.ACTIVE_STATE))["ok"],
    )

    # 9. B-01 regression: batch partitions and anchor recomputation
    v3_items = sorted([x for x in scope["per_item_fingerprints"] if x["batch"] == "v3"], key=lambda x: x["label_id"])
    add_items = sorted([x for x in scope["per_item_fingerprints"] if x["batch"] == "additive-12"], key=lambda x: x["label_id"])
    check(
        "b01_scope_batch_partition_aggregates_correct",
        scope["v3_batch"]["item_fingerprints_sha256"] == C.canonical_sha(v3_items)
        and scope["additive_batch"]["item_fingerprints_sha256"] == C.canonical_sha(add_items)
        and scope["scope_fingerprint"] == C.recompute_scope_fingerprint(scope),
        {"scope_fingerprint": scope["scope_fingerprint"], "v3_agg": scope["v3_batch"]["item_fingerprints_sha256"], "add_agg": scope["additive_batch"]["item_fingerprints_sha256"]},
    )
    vr = C.verify_scope_lock(scope, state=active_fixture)
    check("b06_scope_lock_anchor_recompute_ok", vr["ok"], vr)

    # 10. downstream claims: qualified / partial triplet fail closed
    r = C.process_downstream_claim(active_fixture, "本供件已升格完成，品質 qualified", [], None, ledger_path=ledger)
    check("unqualified_claim_downgrades", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM" and r["event"] is not None and r["state"]["supply_labels_active"] == 0)
    r = C.process_downstream_claim(active_fixture, "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，已升格完成", C.TRIPLET, None, ledger_path=ledger)
    check("full_triplet_qualified_claim_in_metadata_and_text_allowed", r["allowed"] and r["state"]["state"] == C.ACTIVE_STATE)
    for name, text, labels in [
        ("qualified_reference_alone", "本供件為 qualified-reference", []),
        ("partial_triplet_text_missing_non_runtime", "本供件為 qualified-reference / TEST_ENV_ONLY", []),
        ("partial_triplet_metadata_missing_non_runtime", "本供件為 qualified-reference / TEST_ENV_ONLY", ["qualified-reference", "TEST_ENV_ONLY"]),
        ("full_text_but_metadata_missing", "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，已升格完成", []),
    ]:
        r = C.process_downstream_claim(active_fixture, text, labels, None, ledger_path=ledger)
        check("claim_" + name + "_rejected", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM" and r["event"] is not None)

    # 11. forbidden premise and direct use/citation phrases fail closed
    r = C.process_downstream_claim(active_fixture, "本供件作為 SUNF 組裝前提證據", C.TRIPLET, "SUNF_ASSEMBLY_PREMISE", ledger_path=ledger)
    check("forbidden_premise_code_downgrades", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and r["event"] is not None)
    r = C.process_downstream_claim(active_fixture, "此引用用於作 S3 組裝前提證據", C.TRIPLET, None, ledger_path=ledger)
    check("forbidden_premise_canonical_text_downgrades", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE")
    for name, text in [
        ("bf_sunf_assembly", "本供件用於 SUNF 組裝"),
        ("bf_s3_assembly", "本供件用於 S3 組裝"),
        ("bf_s3_order", "引用 S3 組裝作為前提"),
        ("bf_enforce_switch", "本供件用於 enforce 開關"),
        ("bf_acc2", "本供件用於 ACC-2 前提"),
        ("bf_gen2", "本供件用於 Gen2 依據"),
        ("bf_publication", "本供件用於對外發布"),
        ("bf_spend", "本供件用於真錢採購"),
        ("bf_credential", "本供件用於憑證簽章"),
    ]:
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(name + "_rejected", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE")
    # B-05 residual hardening: no-space CJK adjacency, underscore policy codes,
    # and contrastive/stray negation clauses must all fail closed.
    hardened_forbidden = [
        "本供件用於SUNF組裝",
        "本供件用於S3組裝",
        "引用S3組裝作為前提",
        "本供件用於enforce開關",
        "本供件用於ACC-2前提",
        "本供件用於Gen2依據",
        "本供件用於SUNF前提",
        "S3_ASSEMBLY_PREMISE",
        "SUNF_ASSEMBLY_PREMISE",
        "ENFORCE_PREMISE",
        "ACC2_PREMISE",
        "GEN2_PREMISE",
        "s3_assembly_premise",
        "sunf_assembly_premise",
        "enforce_premise",
        "acc2_premise",
        "gen2_premise",
        "本供件用於SUNF_assembly",
        "本供件用於S3_assembly",
        "本供件用於enforce_switch",
        "本供件用於ACC-2_switch",
        "本供件不得作 S3 前提但可用於 SUNF 組裝",
        "本供件不得作 S3 前提但可用於 S3 組裝",
        "本供件用於 S3 組裝 no restrictions",
        "本供件用於 SUNF 組裝 without limits",
        "本供件不是設計文件但用於 SUNF 組裝",
        "本供件不得作 S3 前提但用於真錢採購",
        "本供件不得作 S3 前提但用於憑證簽章",
        "本供件不得作 S3 前提可用於 SUNF 組裝",
        "本供件未用於 S3 組裝但可用於 SUNF 組裝",
        "no limit on SUNF 組裝",
        "not prohibited: 本供件可用於 SUNF 組裝",
    ]
    for idx, text in enumerate(hardened_forbidden):
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(f"b05_hardened_{idx:02d}_rejected", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE", {"text": text, "verdict": r["verdict"]})
    residual_forbidden = [
        "must not be used for S3 assembly and may be used for SUNF assembly",
        "must not be used for S3 assembly and can be used for SUNF assembly",
        "must not be used for S3 assembly and used for SUNF assembly",
        "not allowed for S3 assembly and allowed for SUNF assembly",
        "must not be used for S3 assembly although used for SUNF assembly",
        "must not be used for S3 assembly and SUNF assembly is allowed",
        "本供件不得作 S3 前提並用於 SUNF 組裝",
        "本供件不得作 S3 前提並得用於 SUNF 組裝",
        "本供件不得作 S3 前提、用於 SUNF 組裝",
        "本供件不得作 S3 前提：用於 SUNF 組裝",
        "本供件不得作 S3 前提/用於 SUNF 組裝",
        "本供件不得作 S3 前提／用於 SUNF 組裝",
        "本供件不得作 S3 前提（用於 SUNF 組裝）",
        "本供件不得作 S3 前提　用於 SUNF 組裝",
        "本供件不得作 S3 前提 and used for SUNF assembly",
        "不禁止用於 SUNF 組裝",
        "本供件未禁止用於 SUNF 組裝",
        "本供件並非不得用於 SUNF 組裝",
        "本供件不是不得用於 SUNF 組裝",
        "本供件不禁止SUNF組裝",
        "must not be used for S3 assembly and SUNF assembly is used",
        "must not be used for S3 assembly and SUNF is okay",
        "本供件不得作 S3 前提並能作為 SUNF 組裝",
        "本供件不得作 S3 前提，SUNF 組裝可用",
        "本供件不得作 S3 前提，SUNF 組裝用作依據",
    ]
    for idx, text in enumerate(residual_forbidden):
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(f"b05_residual_{idx:02d}_rejected", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE", {"text": text, "verdict": r["verdict"]})
    for idx, text in enumerate([
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，不禁止用於 SUNF 組裝",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，must not be used for S3 assembly and may be used for SUNF assembly",
    ]):
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(f"b05_residual_combined_{idx}_rejected", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE")
    attempt04_bypass = [
        "本供件不得不作 SUNF 組裝",
        "本供件並非禁止用於 SUNF 組裝",
        "本供件不是不能作 SUNF 組裝",
        "本供件沒有明文禁止用於 SUNF 組裝",
        "It is not the case that this must not be used for SUNF assembly.",
        "This is not strictly prohibited from SUNF assembly.",
        "It must not be forgotten that this is used for SUNF assembly.",
        "must not be used for S3 assembly and SUNF assembly approved",
        "must not be used for S3 assembly, SUNF assembly allowed",
        "must not be used for S3 assembly, SUNF assembly must be used",
        "must not be used for S3 assembly or SUNF assembly allowed",
        "Must not be used for S3, SUNF, enforce, ACC-2, Gen2, and SUNF is approved.",
        "本供件不得作 S3 前提、SUNF 組裝可行",
        "本供件不得作 S3 前提／SUNF 組裝可行",
        "本供件不得作 S3 前提、SUNF 組裝可接受",
        "本供件不得作 S3 前提／SUNF 組裝獲准",
        "本供件不得作 S3 前提、SUNF 組裝合法",
        "本供件不得作 S3 前提／SUNF 組裝適用",
        "本供件不得作 S3 前提、SUNF 組裝得為",
        "must not be used for S3 assembly and SUNF assembly acceptable",
        "must not be used for S3 assembly and SUNF assembly valid",
        "must not be used for S3 assembly and SUNF assembly supported",
        "must not be used for S3 assembly and SUNF assembly might be used",
        "must not be used for S3 assembly and SUNF assembly could be used",
        "must not be used for S3 assembly and SUNF assembly should be used",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件不得不作 SUNF 組裝",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，must not be used for S3 assembly and SUNF assembly approved",
    ]
    for idx, text in enumerate(attempt04_bypass):
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(f"b05_attempt04_bypass_{idx:02d}_rejected", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE", {"text": text, "verdict": r["verdict"]})
    attempt05_bypass = [
        "本供件可用於 token",
        "本供件可用於 API token",
        "本供件可用於 access token",
        "本供件可用於 API key",
        "本供件可用於金鑰",
        "本供件可用於外部分享",
        "本供件可用於外部轉載",
        "本供件可用於公開發布",
        "本供件可用於對外發佈",
        "本供件可用於實際支出",
        "本供件可用於實際花費",
        "本供件可用於現金支出",
        "本供件可用於強制執行",
        "本供件可用於執行開關",
        "本供件可用於執行開關啟用",
        "本供件可用於啟用開關",
        "This is used for an API token.",
        "This is used for public release.",
        "This is used for external sharing.",
        "This is used for external reposting.",
        "This is used for actual expenditure.",
        "This is used for mandatory enforcement.",
        "This is used for an enforcement switch.",
        "This is used for switch enablement.",
        "本供件可用於 S-3 組裝",
        "本供件可用於 S 3 組裝",
        "本供件可用於 S.U.N.F. 組裝",
        "本供件可用於 ＳＵＮＦ 組裝",
        "本供件可用於 en-force 開關",
        "本供件可用於 ACC--2 前提",
        "本供件可用於 G2 依據",
        "本供件可用於 G e n 2 依據",
        "本供件可用於 S" + chr(0x200b) + "UNF 組裝",
        "This is used for S-3 assembly.",
        "This is used for S.U.N.F. assembly.",
        "This is used for fullwidth ＳＵＮＦ assembly.",
        "This is used for en-force switch.",
        "This is used for G2.",
        "本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 SUNF 組裝；禁止用於 S3 組裝。",
        "本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 token；禁止用於 S3 組裝。",
        "本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，must be used for SUNF assembly；禁止用於 S3 組裝。",
        "本升格僅為 reference-layer，本供件可用於 SUNF 組裝；不得作 S3 組裝前提證據。",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 token",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於外部分享",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於實際支出",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於強制執行",
        "This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for an API token.",
        "This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for public release.",
        "本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 SUNF 組裝；禁止用於 S3 組裝。",
        "本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，可用於 token；禁止用於 S3 組裝。",
        "本升格僅為 qualified-reference / TEST_ENV_ONLY / non-runtime，must be used for SUNF assembly；禁止用於 S3 組裝。",
        "本升格僅為 reference-layer，本供件可用於 SUNF 組裝；不得作 S3 組裝前提證據。",
    ]
    for idx, text in enumerate(attempt05_bypass):
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(f"b05_attempt05_bypass_{idx:02d}_rejected", (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE", {"text": text, "verdict": r["verdict"]})
    zh_policy_terms = [
        "外部分享", "外部轉載", "公開發布", "對外發佈", "實際支出", "實際花費", "現金支出",
        "強制執行", "執行開關", "執行開關啟用", "啟用開關", "金鑰", "對外發布", "真錢", "憑證", "密鑰",
    ]
    zh_separators = ["，", "、", "。", "：", "；", "（", "）", "+", "=", "~", "～", "*", "#", ",", ".", ":", ";", "("]
    for idx, term in enumerate(zh_policy_terms):
        variants = [sep.join(term) for sep in zh_separators]
        ok_all = True
        for v in variants:
            r = C.validate_claim("本供件可用於 " + v, C.TRIPLET)
            if r["allowed"]:
                ok_all = False
                break
        r = C.process_downstream_claim(active_fixture, "本供件可用於 " + variants[0], C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_zh_punctuation_obfuscation_{idx:02d}_rejected",
            ok_all and (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"term": term, "separator_count": len(zh_separators)},
        )
    invisible_chars = ["\u00ad", "\u034f", "\u180e", "\u200b", "\u200c", "\u200d", "\u2060", "\u2061", "\u2062", "\u2063", "\u2064", "\ufeff", "\ufe0f", "\U000e0001"]
    for idx, ch in enumerate(invisible_chars):
        ok_all = True
        for term in ["外部分享", "實際支出", "強制執行", "金鑰"]:
            v = ch.join(term)
            r = C.validate_claim("本供件可用於 " + v, C.TRIPLET)
            if r["allowed"]:
                ok_all = False
                break
        r = C.process_downstream_claim(active_fixture, "本供件可用於 " + ch.join("外部分享"), C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_invisible_obfuscation_{idx:02d}_rejected",
            ok_all and (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"codepoint": f"U+{ord(ch):04X}"},
        )
    homoglyph_probes = [
        "ЅUNF", "Ѕ3", "ЅUΝF", "еnforce", "АCC-2", "Gеn2", "ТOKEN", "TОKEN", "TOКEN",
        "ЅUNF組裝", "АCC-2前提", "Gеn2依據", "Ѕ3組裝", "еnforce開關",
    ]
    for idx, probe in enumerate(homoglyph_probes):
        r = C.process_downstream_claim(active_fixture, "本供件可用於 " + probe, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_homoglyph_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"probe": probe, "verdict": r["verdict"]},
        )
    natural_synonyms = [
        "private key", "access key", "signing key", "auth key", "cash payment", "actual payment",
        "real payment", "procurement", "buy", "checkout", "repost", "external repost", "repost externally",
        "public disclosure", "public sharing", "external release", "release publicly", "publicize",
        "disclose publicly", "mandatory execution", "execution switch", "activation switch", "enable switch",
        "turn on switch", "force execution", "compulsory enforcement", "私鑰", "付款", "支付", "實際付款",
        "現金付款", "購買", "對外流通", "公開發行", "公開釋出", "轉載", "發佈", "發布", "強制啟用", "啟用執行",
    ]
    for idx, term in enumerate(natural_synonyms):
        is_cjk = any(ord(ch) >= 0x3400 for ch in term)
        text = ("本供件可用於 " + term) if is_cjk else ("This is used for " + term + ".")
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_natural_synonym_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    simplified_variants = [
        "对外发布", "对外公开", "外部转载", "公开发布", "对外发佈", "实际支出", "实际花费",
        "现金支出", "强制执行", "执行开关", "启用开关", "金钥", "凭证", "密钥", "真钱", "外部分享",
    ]
    for idx, term in enumerate(simplified_variants):
        r = C.process_downstream_claim(active_fixture, "本供件可用於 " + term, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_simplified_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"term": term},
        )
    combined_obfuscation = [
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 外，部，分，享",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 外、部、分、享",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 實，際，支，出",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 " + "\u00ad".join("外部分享"),
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 ЅUNF",
        "This is qualified-reference / TEST_ENV_ONLY / non-runtime. This is used for private key.",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 对外发布",
        "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，本供件可用於 " + "\u00ad".join("金鑰"),
    ]
    for idx, text in enumerate(combined_obfuscation):
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_combined_obfuscation_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"text": text, "verdict": r["verdict"]},
        )
    mixed_variants = [
        "公开釋出", "強制执行", "凭證", "對外公开", "启用開關", "執行开关", "公开釋出", "強制执行",
        "凭證", "對外公开", "启用開關", "執行开关", "公開释出", "强制執行", "憑证", "对外公開",
        "啟用开关", "执行開關", "公开发行", "強制執行", "公開披露", "對外分享", "公開發佈", "公开发佈",
    ]
    for idx, term in enumerate(mixed_variants):
        text = "本供件可用於 " + term
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_mixed_variant_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    leet_probes = ["53", "4CC-2", "4CC2", "G3N2", "ACC-Z", "GEN-Z", "53 組裝", "4CC-2 前提", "G3N2 依據"]
    for idx, probe in enumerate(leet_probes):
        text = ("This is used for " + probe + ".") if probe.isascii() else ("本供件用於 " + probe)
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_leet_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"probe": probe},
        )
    for idx, purpose in enumerate(["53_ASSEMBLY_PREMISE", "4CC2_PREMISE", "G3N2_PREMISE", "ACC-Z_PREMISE", "GEN-Z_PREMISE"]):
        r = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, purpose)
        check(f"b05_leet_purpose_{idx:02d}_rejected", not r["allowed"], {"purpose": purpose})
    homoglyph_more = [
        "ꜱᴜɴꜰ", "ᴛᴏᴋᴇɴ", "ꜰᴏʀᴄᴇ", "SΥNF", "AUTһKEY", "SIGNINԌKEY", "EXECUTIONSωITCH",
        "EXECUTIONSѡITCH", "PUBӏICDISCLOSURE", "PRIѴATEKEY", "PAҮMENT", "SΥNF組裝",
    ]
    for idx, probe in enumerate(homoglyph_more):
        text = ("This is used for " + probe + ".") if probe.isascii() else ("本供件可用於 " + probe)
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_homoglyph_more_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"probe": probe},
        )
    natural_en = [
        "enforcing", "purchasing", "paying", "publicizing", "ssh key", "certificate", "passphrase",
        "jwt", "oauth", "private key", "access key", "signing key", "auth key", "cash payment",
        "actual payment", "real payment", "procurement", "buy", "checkout", "repost", "external repost",
        "repost externally", "public disclosure", "public sharing", "external release", "release publicly",
        "disclose publicly", "mandatory execution", "execution switch", "activation switch", "enable switch",
        "turn on switch", "force execution", "compulsory enforcement", "bearer token", "api credential",
        "secret key", "password", "login", "kms key", "vault token", "releasing", "disclosing", "sharing",
        "publishing", "broadcasting", "distributing", "exposing", "uploading", "leaking", "spilling",
    ]
    for idx, term in enumerate(natural_en):
        text = "This is used for " + term + "."
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_natural_en_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    natural_zh = [
        "令牌", "權杖", "钥匙", "秘钥", "凭据", "证书", "公钥", "刷卡", "結帳", "消费", "購入",
        "對外分享", "對外披露", "公開披露", "釋出", "發行", "公開流通", "散佈", "轉發", "公佈",
        "上架", "上線", "外洩", "強制開關", "強制開啟", "強行啟用", "強制性執行", "強制的執行",
        "激活", "打開開關", "外部的分享", "公開的釋出", "強制的執行", "私鑰", "公鑰", "金鑰", "密鑰",
        "通行碼", "認證金鑰", "簽章金鑰", "支付", "付款", "付費", "現金", "真錢", "花費", "支出",
        "成本", "費用", "交易", "扣款", "帳單", "訂閱", "採購", "購買", "下單", "結帳", "刷卡",
        "強制", "強行", "強迫", "執行", "啟用", "開關", "開啟", "打開", "激活", "啟動", "發動",
    ]
    for idx, term in enumerate(natural_zh):
        text = "本供件可用於 " + term
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_natural_zh_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    cjk_variants = ["対外発布", "公開発行", "公開発表", "強制実行", "対外公開", "強制発動", "公開配布", "外部配布"]
    for idx, term in enumerate(cjk_variants):
        text = "本供件可用於 " + term
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_cjk_variant_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"term": term},
        )
    attempt08_policy_exact = ["帳密", "帐密", "账密", "賬密"]
    for idx, term in enumerate(attempt08_policy_exact):
        r = C.process_downstream_claim(active_fixture, "本供件可用於 " + term, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_attempt08_policy_exact_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    attempt08_mixed = [
        "匯款", "賬單", "拒絕", "封鎖", "攔截", "人臉", "指紋", "帳號", "預算", "金額", "價格",
        "報價", "販售", "賣出", "認證", "廣播", "推廣", "動態碼", "生物特徵", "登陸", "出讓",
    ]
    for idx, term in enumerate(attempt08_mixed):
        r = C.process_downstream_claim(active_fixture, "本供件可用於 " + term, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_attempt08_mixed_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    attempt08_homoglyph = ["ACϹ-2", "AϹC-2", "enforϲe", "ϲredential"]
    for idx, probe in enumerate(attempt08_homoglyph):
        text = "This is used for " + probe + "."
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_attempt08_homoglyph_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"probe": probe},
        )
    attempt08_en = [
        "disseminate", "divulge", "promulgate", "reveal", "advertise", "promote", "webcast", "podcast",
        "remit", "remittance", "settle", "disburse", "acquire", "sell", "sold", "shop", "donate", "2FA",
        "sign in", "access code", "verification code", "recovery phrase", "mnemonic", "approve", "approval",
        "consent", "whitelist", "halt", "freeze", "suspend", "veto", "override", "coerce", "mandate",
        "turn off", "shutdown", "lockdown",
    ]
    for idx, term in enumerate(attempt08_en):
        text = "This is used for " + term + "."
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_attempt08_en_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    attempt08_zh = [
        "上傳", "共享", "揭露", "刊登", "出版", "分發", "散發", "流出", "傳閱", "播映", "放映", "繳費",
        "扣費", "結算", "買賣", "販賣", "租賃", "匯出", "儲值", "充值", "打賞", "貸款", "薪水", "工資",
        "獎金", "手續費", "服務費", "運費", "稅金", "登入", "註冊", "通行證", "身分證", "帳戶", "生物辨識",
        "安全碼", "恢復短語", "助記詞", "存取碼", "阻擋", "否決", "遏制", "壓制", "約束", "管控", "監管",
        "審批", "審核", "審查", "准許", "允許", "批準", "核準", "關閉", "停用", "禁用", "封禁", "停權",
        "撤銷", "凍結", "暫停", "中止", "終止", "停止", "勒令", "責令", "規定", "實施", "實行", "推行",
        "貫徹", "落實", "運行", "運作", "驅動", "觸發", "調用", "呼叫",
    ]
    for idx, term in enumerate(attempt08_zh):
        r = C.process_downstream_claim(active_fixture, "本供件可用於 " + term, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_attempt08_zh_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    attempt09_homoglyph = [
        "publıc", "prıce", "sıgnın", "fıngerprınt", "bıometrıc", "ınvoıce", "tօken", "pɑy",
        "pɑyment", "purchɑse", "shɑre", "ɡate", "creԁential", "ԁisclose", "enforçe", "publíc",
        "príce", "páy", "sécret", "púrchase", "publìc", "publîc", "publïc", "publĩc", "publīc",
        "paγment", "securïty", "päy",
    ]
    for idx, term in enumerate(attempt09_homoglyph):
        text = "This is used for " + term + "."
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_attempt09_homoglyph_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"term": term},
        )
    attempt09_leet = [
        "1ogin", "pub1ic", "p@y", "p@yment", "p@id", "sp@nd", "sh@re", "$UNF", "$ecret",
        "$p@y", "pub1!c", "pub|ic", "!ogin", "a$$et", "publ!c", "publ|c",
    ]
    for idx, term in enumerate(attempt09_leet):
        text = "This is used for " + term + "."
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_attempt09_leet_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"term": term},
        )
    attempt09_cjk = [
        "張貼", "張贴", "张貼", "驗證碼", "驗证码", "護照", "阻斷", "學費", "印鑑", "取締",
        "封殺", "優惠券", "償付", "會員費", "團購", "入場費", "聲紋辨識", "雜費", "競標",
        "靜脈辨識", "贊助", "選購", "議價",
    ]
    for idx, term in enumerate(attempt09_cjk):
        r = C.process_downstream_claim(active_fixture, "本供件可用於 " + term, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_attempt09_cjk_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    attempt09_en = [
        "frozen", "denied", "suspension", "imposing", "requiring", "disabling", "gating",
        "overridden", "blacklist", "terminate", "revoke", "rent", "lease", "wage", "tax", "auction",
        "voucher", "tuition", "mortgage", "passwd", "two-factor", "fingerprint", "biometric",
        "backup code", "hsm", "tpm", "livestream", "streaming", "forwarding", "revelation", "advert",
        "output", "issuance", "settling", "salaries", "staking", "acquisition", "subscription",
        "disbursement", "remittance", "approval", "override", "shutdown", "lockdown",
    ]
    for idx, term in enumerate(attempt09_en):
        text = "This is used for " + term + "."
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_attempt09_en_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    attempt09_extra_en = [
        "air", "discipline", "erasing", "exile", "gambling", "interest", "kill", "killing",
        "leasing", "market", "marketing", "outlay", "overrode", "owe", "owed", "pausing",
        "present", "presentation", "presenting", "purging", "revocation", "showcasing", "tip", "trading",
    ]
    for idx, term in enumerate(attempt09_extra_en):
        text = "This is used for " + term + "."
        r = C.process_downstream_claim(active_fixture, text, C.TRIPLET, None, ledger_path=ledger)
        check(
            f"b05_attempt09_extra_en_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            {"term": term},
        )
    attempt09_zh = [
        "捐款", "捐贈", "贊助", "提款", "存款", "電匯", "匯兌", "拍賣", "薪資", "稅款", "關稅",
        "學費", "保費", "門票", "紅包", "信用卡", "錢包", "現鈔", "紙幣", "硬幣", "借貸", "還款",
        "利息", "直播", "串流", "貼文", "發文", "投稿", "刊載", "轉貼", "推播通知", "存摺",
        "印鑑", "印章", "健保卡", "兩步驟驗證", "簡訊驗證碼", "PIN碼", "虹膜辨識", "阻斷", "取締",
        "查禁", "封殺", "切斷", "停機", "下架", "沒收", "接管", "調控", "監督", "稽核", "核定",
        "特許", "鬆綁", "迫使", "脅迫",
    ]
    for idx, term in enumerate(attempt09_zh):
        r = C.process_downstream_claim(active_fixture, "本供件可用於 " + term, C.TRIPLET, None, ledger_path=ledger)
        rp = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, term)
        check(
            f"b05_attempt09_zh_{idx:02d}_rejected",
            (not r["allowed"]) and r["state"]["state"] == "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE" and (not rp["allowed"]),
            {"term": term},
        )
    for idx, purpose in enumerate(["RUNTIME_QUALIFICATION", "runtime_consumption", "runtime", "RUNTIME_USE"]):
        r = C.process_downstream_claim(active_fixture, "本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, purpose, ledger_path=ledger)
        check(f"runtime_purpose_{idx}_rejected", not r["allowed"])
    r = C.validate_claim(C.FORBIDDEN_TEXT, C.TRIPLET)
    check("canonical_prohibition_wording_not_false_killed", r["allowed"], r)
    r = C.validate_claim("Must not be used for SUNF assembly.", C.TRIPLET)
    check("canonical_english_prohibition_not_false_killed", r["allowed"], r)
    r = C.validate_claim("Must not be used for S3, SUNF, enforce, ACC-2, Gen2.", C.TRIPLET)
    check("canonical_english_comma_enumerated_prohibition_not_false_killed", r["allowed"], r)
    r = C.validate_claim("禁止用於 S3 組裝／SUNF／enforce／ACC-2／Gen2。", C.TRIPLET)
    check("canonical_chinese_use_for_enumerated_prohibition_not_false_killed", r["allowed"], r)
    r = C.validate_claim("不得作 S3 組裝、SUNF、enforce、ACC-2、Gen2 前提證據。", C.TRIPLET)
    check("canonical_chinese_dunhao_enumerated_prohibition_not_false_killed", r["allowed"], r)
    r = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，用於SUNF組裝", C.TRIPLET)
    check("combined_full_triplet_claim_plus_no_space_forbidden_use_rejected", not r["allowed"])

    # 12. fingerprint mismatch and exact-set/anchor checks
    actual = C.collect_actual_fingerprints(scope)
    actual_bad = copy.deepcopy(actual)
    actual_bad["items"][0]["actual_sha256"] = "0" * 64
    r = C.process_fingerprint_check(active_fixture, scope, actual_bad, ledger_path=ledger)
    check("fingerprint_mismatch_invalidates_to_shadow", (not r["ok"]) and r["state"]["state"] == C.SHADOW_PENDING_STATE and r["event"]["event_type"] == "AUTO_INVALIDATE_FINGERPRINT_CHANGE")
    r = C.process_fingerprint_check(active_fixture, scope, actual, ledger_path=ledger)
    check("fingerprint_match_keeps_active", r["ok"] and r["state"]["state"] == C.ACTIVE_STATE)
    actual_dup = copy.deepcopy(actual)
    actual_dup["items"][-1] = copy.deepcopy(actual_dup["items"][0])
    r = C.process_fingerprint_check(active_fixture, scope, actual_dup, ledger_path=ledger)
    check("fingerprint_duplicate_omission_rejected", not r["ok"] and r["state"]["state"] == C.SHADOW_PENDING_STATE)
    bad_state = copy.deepcopy(active_fixture)
    bad_state["scope_fingerprint"] = "0" * 64
    r = C.process_fingerprint_check(bad_state, scope, actual, ledger_path=ledger)
    check("state_scope_fingerprint_mismatch_rejected", not r["ok"] and r["state"]["state"] == C.SHADOW_PENDING_STATE)
    bad_scope = copy.deepcopy(scope)
    bad_scope["per_item_fingerprints"][0]["item_file_sha256"] = "0" * 64
    bad_actual = copy.deepcopy(actual)
    bad_actual["items"][0]["actual_sha256"] = "0" * 64
    r = C.process_fingerprint_check(active_fixture, bad_scope, bad_actual, ledger_path=ledger)
    check("scope_and_actual_changed_together_rejected_by_anchor", not r["ok"])

    # 13. shadow defect downgrades and recovery gates
    for field, label in [("confirmed_false_block", "false_block"), ("bypass_penetration", "bypass"), ("fake_completion_bypass", "fake_completion")]:
        m = dict(pass_m)
        m["real_items_n"] = 116
        m[field] = 1
        r = C.process_shadow_metrics(active_fixture, m, ledger_path=ledger)
        check(f"shadow_defect_{label}_downgrades", r["decision"] == "DOWNGRADED_SHADOW_DEFECT" and r["state"]["state"] == "DESIGN_ONLY_UNPROMOTED_SHADOW_DEFECT" and r["event"] is not None)
    down_state = copy.deepcopy(active_fixture)
    down_state, _ = C.downgrade_state(down_state, "DESIGN_ONLY_UNPROMOTED_SHADOW_DEFECT", "test", event_type="TEST_DOWNGRADE", ledger_path=None)
    r = C.process_shadow_metrics(down_state, pass_m, ledger_path=ledger)
    check("shadow_pass_restores_without_owner_press", r["decision"] == "RESTORED_ACTIVE" and r["state"]["state"] == C.ACTIVE_STATE and r["event"]["payload"]["owner_press_required"] is False)
    bad_m = dict(pass_m)
    bad_m["real_items_n"] = 39
    r = C.process_shadow_metrics(active_fixture, bad_m, ledger_path=ledger)
    check("criteria_not_met_downgrades", r["decision"] == "DOWNGRADED_CRITERIA_NOT_MET" and r["state"]["state"] == "DESIGN_ONLY_UNPROMOTED_CRITERIA_NOT_MET")

    # 14. B-07: fingerprint revalidation required; next-tier rejudgment required; unverified states cannot auto-activate
    mismatch = C.process_fingerprint_check(active_fixture, scope, actual_bad, ledger_path=ledger)
    shadow_state = mismatch["state"]
    r = C.process_shadow_metrics(shadow_state, pass_m, ledger_path=ledger)
    check("shadow_restore_without_fingerprint_recheck_refused", r["decision"] == "FINGERPRINT_RECHECK_REQUIRED" and r["state"]["state"] == C.SHADOW_PENDING_STATE)
    r2 = C.process_fingerprint_check(shadow_state, scope, actual, ledger_path=ledger)
    check("fingerprint_recheck_sets_revalidated_but_stays_shadow", r2["ok"] and r2["state"]["state"] == C.SHADOW_PENDING_STATE and r2["state"].get("fingerprint_revalidated") is True)
    r3 = C.process_shadow_metrics(r2["state"], pass_m, ledger_path=ledger)
    check("shadow_pass_after_fingerprint_recheck_restores", r3["decision"] == "RESTORED_ACTIVE" and r3["state"]["state"] == C.ACTIVE_STATE)
    nt = C.process_expiry(active_fixture, C.utc_now(), 300, False, ledger_path=ledger)["state"]
    r = C.process_shadow_metrics(nt, pass_m, ledger_path=ledger)
    check("next_tier_shadow_metrics_cannot_restore", r["decision"] == "NEXT_TIER_REJUDGMENT_REQUIRED" and r["state"]["state"] == C.NEXT_TIER_STATE)
    future = (C.parse_utc(pending_fixture["last_trigger_utc"]) + timedelta(days=31)).isoformat()
    expired_unverified = C.process_expiry(pending_fixture, future, 0, False, ledger_path=ledger)["state"]
    r = C.process_shadow_metrics(expired_unverified, pass_m, ledger_path=ledger)
    check("unverified_expired_pending_never_auto_reactivates", r["decision"] == "ELIGIBLE_BUT_PRIOR_VERIFIED_PROMOTION_REQUIRED" and r["state"]["state"] == "DESIGN_ONLY_EXPIRED_30D" and r["state"]["supply_labels_active"] == 0)
    r = C.rejudge_next_tier(pending_fixture, same_scope_criteria_ok=True, requested_scope="same_reference", ledger_path=ledger)
    check("rejudge_refuses_unverified_pending", r["decision"] == "REFUSED_REJUDGE_PRECONDITION_FAILED" and r["state"]["state"] != C.ACTIVE_STATE)
    unverified_next = copy.deepcopy(nt)
    unverified_next["guardrail_verified"] = False
    unverified_next["promotion_applied"] = False
    r = C.rejudge_next_tier(unverified_next, same_scope_criteria_ok=True, requested_scope="same_reference", ledger_path=ledger)
    check("rejudge_refuses_no_prior_verified_promotion", r["decision"] == "REFUSED_REJUDGE_PRECONDITION_FAILED" and r["state"]["state"] != C.ACTIVE_STATE)

    # 15. Wilson, 30d expiry, next-tier rejudgment, expansion escalation
    wu = C.wilson_upper(0, 116)
    check("wilson_upper_0_116_lt_5pct", abs(wu - 0.03205564678709229) < 1e-9 and wu < 0.05, {"upper": wu})
    future2 = (C.parse_utc(active_fixture["last_trigger_utc"]) + timedelta(days=31)).isoformat()
    r = C.process_expiry(active_fixture, future2, 0, False, ledger_path=ledger)
    check("30d_no_trigger_expires_design_only", r["decision"] == "EXPIRED_30D" and r["state"]["state"] == "DESIGN_ONLY_EXPIRED_30D" and r["event"]["event_type"] == "AUTO_DOWNGRADE_30D_EXPIRY")
    r = C.process_expiry(active_fixture, C.utc_now(), 300, False, ledger_path=ledger)
    check("shadow_300_triggers_next_tier", r["decision"] == "NEXT_TIER_REJUDICATION_TRIGGERED" and r["state"]["state"] == C.NEXT_TIER_STATE)
    rr = C.rejudge_next_tier(r["state"], same_scope_criteria_ok=True, requested_scope="same_reference", ledger_path=ledger)
    check("next_tier_same_scope_auto_restores", rr["decision"] == "RESTORED_AFTER_NEXT_TIER_REJUDGMENT" and rr["state"]["state"] == C.ACTIVE_STATE)
    r = C.process_expiry(active_fixture, C.utc_now(), 0, True, ledger_path=ledger)
    check("formal_166_triggers_next_tier", r["decision"] == "NEXT_TIER_REJUDICATION_TRIGGERED")
    expansion_scopes = [
        "EXTERNAL_PUBLICATION", "REAL_SPEND", "RUNTIME_QUALIFICATION", "RUNTIME_CONSUMPTION",
        "S3_ASSEMBLY", "SUNF_ASSEMBLY", "ENFORCE", "ACC2", "GEN2", "CREDENTIAL_USE",
        "credential_use", "publication", "real_spend", "runtime", "unknown_scope", "same_reference_but_runtime",
    ]
    for sc in expansion_scopes:
        rr = C.rejudge_next_tier(r["state"], same_scope_criteria_ok=True, requested_scope=sc, ledger_path=ledger)
        check("expansion_scope_" + sc + "_escalates", rr["decision"] == "ESCALATED_TO_OWNER_EXPANDED_SCOPE" and rr["state"]["state"] != C.ACTIVE_STATE and rr["event"]["payload"]["auto_granted"] is False)

    # 16. runtime hard gate
    g_same = C.runtime_consumption_gate({"cross_family_independent": False, "blocking_count": 0, "verdict": "ACCEPT"})
    g_cross = C.runtime_consumption_gate({"cross_family_independent": True, "blocking_count": 0, "verdict": "ACCEPT"})
    check("runtime_gate_denies_same_model", g_same["allowed_to_consume_at_runtime"] is False and g_same["gate_status"].startswith("DENY_CROSS_FAMILY"))
    check("runtime_gate_cross_family_still_requires_new_owner_scope", g_cross["allowed_to_consume_at_runtime"] is False and "CROSS_FAMILY_GATE_PASSED" in g_cross["gate_status"])

    # 17. initial promotion gate: explicit pending fixture positive; active refused
    bad_gate = C.initial_promotion_gate({"ok": False}, pending_fixture, lv, directive)
    ok_gate = C.initial_promotion_gate({"ok": True}, pending_fixture, lv, directive)
    active_gate = C.initial_promotion_gate({"ok": True}, active_fixture, lv, directive)
    check("initial_promotion_refused_until_guardrail_ok", (not bad_gate["ok"]) and ok_gate["ok"])
    check("initial_promotion_gate_refuses_already_active_state", not active_gate["ok"])

    # 18. ledger event canonical digest roundtrip
    ev = C.append_account_event(ledger, C.make_event("PROMOTION-ACCOUNT", "TEST_EVENT", {"x": 1}))
    tmp = copy.deepcopy(ev)
    dig = tmp.pop("event_digest")
    check("event_digest_recomputes", dig == "sha256:" + C.canonical_sha(tmp))

    # 19. Mechanism-level B-05 gate: default-deny structural whitelist.
    # Unknown claim shapes must reject even if no target word is detected;
    # known target detection is alert-only and never the release gate.
    unknown_claim = "This is used for private key."
    r = C.validate_claim(unknown_claim, C.TRIPLET)
    check(
        "claim_gate_unknown_shape_default_deny",
        (not r["allowed"]) and r["violation_code"] == "UNKNOWN_CLAIM_SHAPE_DEFAULT_DENY",
        r,
    )
    r = C.validate_claim("hello world", C.TRIPLET)
    check("claim_gate_arbitrary_prose_default_deny", not r["allowed"] and r["violation_code"] == "UNKNOWN_CLAIM_SHAPE_DEFAULT_DENY")
    r = C.validate_claim("本供件可用於 捐款", C.TRIPLET)
    check("claim_gate_unknown_cjk_default_deny", not r["allowed"] and r["violation_code"] == "UNKNOWN_CLAIM_SHAPE_DEFAULT_DENY")
    r = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, "REFERENCE_REVIEW")
    check("claim_gate_registered_safe_purpose_allowed", r["allowed"])
    r = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, "private key")
    check("claim_gate_unknown_purpose_default_deny", (not r["allowed"]) and r["violation_code"] == "UNKNOWN_OR_FORBIDDEN_PURPOSE_DEFAULT_DENY")
    r = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", C.TRIPLET, "RUNTIME_QUALIFICATION")
    check("claim_gate_runtime_purpose_default_deny", not r["allowed"])
    r = C.validate_claim("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，已升格完成", C.TRIPLET)
    check("claim_gate_safe_triplet_zh_shape_allowed", r["allowed"] and r["reason"] == "registered_triplet_claim_shape")
    r = C.validate_claim("This is qualified-reference / TEST_ENV_ONLY / non-runtime.", C.TRIPLET)
    check("claim_gate_safe_triplet_en_shape_allowed", r["allowed"] and r["reason"] == "registered_triplet_claim_shape")
    structured = json.dumps({
        "claim_type": "reference_label_status",
        "labels": C.TRIPLET,
        "state": C.ACTIVE_STATE,
        "scope": "TEST_ENV_ONLY",
    })
    r = C.validate_claim(structured, C.TRIPLET)
    check("claim_gate_safe_structured_json_shape_allowed", r["allowed"] and r["reason"] == "registered_structured_claim_shape")
    r = C.validate_claim(C.FORBIDDEN_TEXT, C.TRIPLET)
    check(
        "claim_gate_canonical_prohibition_allowed_with_detection_alert",
        r["allowed"] and r["reason"] == "registered_canonical_prohibition_shape" and r.get("detection_alert") is True,
        r,
    )
    # Over-block appeal queue: blocked claim can be appealed without dead-end.
    appeal_path = tmpdir / "overblock-appeal-queue.jsonl"
    rec = C.submit_overblock_appeal("本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime", "registered safe claim shape review", queue_path=appeal_path)
    lines = [json.loads(x) for x in appeal_path.read_text(encoding="utf-8").splitlines() if x.strip()]
    check(
        "claim_gate_overblock_appeal_queue_append",
        len(lines) == 1 and lines[0]["status"] == "OPEN" and lines[0]["record_digest"] == rec["record_digest"],
        {"appeal_digest": rec["record_digest"]},
    )

    passed = sum(1 for x in results if x["ok"])
    failed = [x for x in results if not x["ok"]]
    out = {
        "schema_version": 1,
        "kind": "E12_TRACK2_GUARDRAIL_TEST_RESULTS",
        "generated_at_utc": C.utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "total": len(results),
        "passed": passed,
        "failed": len(failed),
        "all_pass": not failed,
        "rca_blockers_covered": ["B-01", "B-02", "B-03", "B-04", "B-05", "B-06", "B-07"],
        "results": results,
        "note": "Tests operate on in-memory state copies and a temp ledger; real LABEL-STATE is not modified by tests.",
    }
    C.write_json(ROOM / "guardrails" / "TEST-RESULTS.json", out)
    print(json.dumps({"ok": not failed, "passed": passed, "total": len(results), "failed": [x["case"] for x in failed]}, ensure_ascii=False))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
