# -*- coding: utf-8 -*-
"""E12 Track2 dual-promotion amendment (2026-12-29) - 166 dry-run watermark builder + verifier.

Lane: watermark-lane (A03). Writes ONLY inside this amendment room:
  watermarks/DRYRUN-166-WATERMARKED.jsonl
  watermarks/DRYRUN-WATERMARK-POLICY.json
  watermarks/WATERMARK-INDEX.json
  watermarks/README.md
  ledger/RESIDUAL-LEDGER.json
Everything else (the prior sealed room, control/, preflight/, shared receipts, ...) is read-only.
No network. No promotion. No publication. No enforce/assembly. No spend. No credentials.

Usage (from the amendment room root):
  python -B watermarks/build_watermarks.py                 # build, then verify on-disk artifacts
  python -B watermarks/build_watermarks.py --verify        # verify only, no writes
  python -B watermarks/build_watermarks.py --recorded-at 2026-12-29T07:08:09Z

Hash conventions
  source_line_sha256     = sha256(raw UTF-8 bytes of the ORIGINAL JSONL line INCLUDING its trailing LF)
                           (identical to DRYRUN-RECEIPTS.json hash_rule.line_sha256)
  watermarked line bytes = compact JSON (ensure_ascii=False, separators=(",",":"), insertion key order) + LF, UTF-8
  watermark_hash         = sha256(canonical_json(watermark_definition))
  canonical_json(obj)    = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",",":")).encode("utf-8")
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths / identity
# ---------------------------------------------------------------------------
SCRIPT_PATH = Path(__file__).resolve()
WM_DIR = SCRIPT_PATH.parent
ROOM_DIR = WM_DIR.parent
LOOP_DIR = ROOM_DIR.parent
PREV_DIR = LOOP_DIR / "track2-house-full-2026-12-29"

assert ROOM_DIR.name == "track2-dual-promotion-amendment-2026-12-29", ROOM_DIR
assert PREV_DIR.name == "track2-house-full-2026-12-29", PREV_DIR

SOURCE_PATH = PREV_DIR / "acceptance" / "DRYRUN-PER-CASE.jsonl"
RECEIPTS_PATH = PREV_DIR / "acceptance" / "DRYRUN-RECEIPTS.json"
TRACE_PATH = PREV_DIR / "acceptance" / "AC-166-TRACEABILITY-FULL.json"
OPEN_HOLD_PATH = PREV_DIR / "acceptance" / "OPEN-HOLD-SUMMARY.json"
PRIOR_LEDGER_PATH = PREV_DIR / "ledger" / "RESIDUAL-LEDGER.json"
OWNER_DIRECTIVE_JSON = ROOM_DIR / "preflight" / "OWNER-DIRECTIVE-2026-12-29.json"
OWNER_DIRECTIVE_MD = ROOM_DIR / "preflight" / "OWNER-DIRECTIVE-2026-12-29.md"
GOAL_CARD_PATH = ROOM_DIR / "control" / "GOAL_CARD.json"
PRIOR_PINS_PATH = ROOM_DIR / "preflight" / "PRIOR-SEAL-PINS.json"

WATERMARKED_PATH = WM_DIR / "DRYRUN-166-WATERMARKED.jsonl"
POLICY_PATH = WM_DIR / "DRYRUN-WATERMARK-POLICY.json"
INDEX_PATH = WM_DIR / "WATERMARK-INDEX.json"
README_PATH = WM_DIR / "README.md"
LEDGER_PATH = ROOM_DIR / "ledger" / "RESIDUAL-LEDGER.json"

# Only these paths may ever be written by this script.
ALLOWED_WRITE_PATHS = {
    WATERMARKED_PATH.resolve(),
    POLICY_PATH.resolve(),
    INDEX_PATH.resolve(),
    README_PATH.resolve(),
    LEDGER_PATH.resolve(),
}

# Pinned generation timestamp (first build). Rebuilds with the same pin are byte-identical.
DEFAULT_RECORDED_AT_UTC = "2026-12-29T07:08:09Z"

# ---------------------------------------------------------------------------
# Watermark / schema identity
# ---------------------------------------------------------------------------
WATERMARK = "DESIGN_ONLY_DRYRUN_ONLY_NOT_FORMAL_ACCEPTANCE_EVIDENCE_FORMAL_166_NOT_RUN"
WATERMARK_ID = "E12-T2A-DRYRUN-WM-20261229-V1"
WATERMARK_VERSION = 1
WRAPPER_SCHEMA = "E12-TRACK2-DRYRUN-WATERMARKED/1"
POLICY_KIND = "E12_TRACK2_DRYRUN_WATERMARK_POLICY"
INDEX_KIND = "E12_TRACK2_DRYRUN_WATERMARK_INDEX"
LEDGER_SCHEMA_VERSION = 5
LEDGER_KIND = "E12_TRACK2_DUAL_PROMOTION_AMENDMENT_RESIDUAL_LEDGER"

SOURCE_REF = "../track2-house-full-2026-12-29/acceptance/DRYRUN-PER-CASE.jsonl"
SOURCE_REF_LOOP_ROOT = "track2-house-full-2026-12-29/acceptance/DRYRUN-PER-CASE.jsonl"
SOURCE_LINE_SHA_BASIS = (
    "sha256(raw UTF-8 bytes of the original JSONL line INCLUDING its trailing LF '\\n'); "
    "identical to DRYRUN-RECEIPTS.json hash_rule.line_sha256"
)
DERIV_LINE_SHA_BASIS = (
    "sha256(raw UTF-8 bytes of the watermarked JSONL line INCLUDING its trailing LF '\\n')"
)
EXPECTED_TOTAL = 166

# Pins captured read-only from the prior sealed room / this room's preflight.
PIN_SOURCE_SHA = "1b04bb7623e055d3bc2d760cef8f58d53af5e59071b34b37ab3c7e46b1598ad6"
PIN_SOURCE_BYTES = 329245
PIN_RECEIPTS_SHA = "aa4c19c2f142a35d9d54f5d9e20baf04754699826d32d295267dbb2820b63ff4"
PIN_TRACE_SHA = "8cc7df5d4e16a9b750c8fa5c529c62ded747ec87436393716a4409bdfe7b19c5"
PIN_OPEN_HOLD_SUMMARY_SHA = "2fa4731499f21068b646cd81a2a5a1c0b577d2b19ead650cd2c7e7ac53e531fa"
PIN_PRIOR_LEDGER_SHA = "ebc39a143b0fad2fceb3bb6b392051259340138963b83a9570e771765f563a6e"
PIN_PRIOR_LEDGER_BYTES = 12782
PIN_OWNER_DIRECTIVE_JSON_SHA = "dd874ba7b94e813edfb20205356e344df7df345043df3ae509ded37a184cac0c"
PIN_OWNER_DIRECTIVE_MD_SHA = "0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe"
PIN_OWNER_QUOTE_SHA = "0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe"
PIN_GOAL_CARD_SHA = "2e67ab028aaeb04fc769c4c7f9d5eb36ff5a0c4ad6d831eb22ab4dc8f7e006fe"
PIN_PRIOR_PINS_SHA = "fdcf436b55cf3cd76544ee02221b2e29c2c711be16af074395ab927d65e74cd3"

OWNER_QUOTE_EXCERPT = (
    "166 dry-run 產物加 watermark，正式跑完前不得引為驗收證據；"
    "殘餘全照帳不關（皇極正文 P-D10、32 新詞、12 OPEN_HOLD、166 正式 NOT_RUN、同模型 bounded、v3 骨架 38/115）。"
)


# ---------------------------------------------------------------------------
# Hashing / serialization helpers
# ---------------------------------------------------------------------------
def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canon_bytes(obj) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def canon_sha256(obj) -> str:
    return sha256_bytes(canon_bytes(obj))


def json_file_bytes(obj) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def rel_to_room(path: Path) -> str:
    return os.path.relpath(str(path), str(ROOM_DIR)).replace(os.sep, "/")


def write_checked(path: Path, data: bytes) -> None:
    """Write a file only if it is inside the lane's allowed write set."""
    resolved = path.resolve()
    if resolved not in ALLOWED_WRITE_PATHS:
        raise RuntimeError("refusing to write outside lane write-set: %s" % resolved)
    if resolved.parent != ROOM_DIR and ROOM_DIR not in resolved.parents:
        raise RuntimeError("refusing to write outside room: %s" % resolved)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def watermark_definition() -> dict:
    return {
        "watermark": WATERMARK,
        "watermark_id": WATERMARK_ID,
        "watermark_version": WATERMARK_VERSION,
        "applies_to_schema": WRAPPER_SCHEMA,
        "formal_166_status": "NOT_RUN",
        "usable_as_formal_acceptance_evidence": False,
        "dryrun_only": True,
    }


def watermark_hash() -> str:
    return canon_sha256(watermark_definition())


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_source_lines() -> tuple[bytes, list[bytes], list[dict]]:
    raw = SOURCE_PATH.read_bytes()
    if not raw.endswith(b"\n") or b"\r" in raw:
        raise RuntimeError("unexpected source line endings")
    raw_lines = raw.split(b"\n")[:-1]
    if len(raw_lines) != EXPECTED_TOTAL:
        raise RuntimeError("source line count %d != %d" % (len(raw_lines), EXPECTED_TOTAL))
    records = [json.loads(line.decode("utf-8")) for line in raw_lines]
    return raw, raw_lines, records


# ---------------------------------------------------------------------------
# Build: watermarked JSONL wrappers
# ---------------------------------------------------------------------------
def build_wrapper(index: int, raw_line: bytes, record: dict, source_sha: str) -> dict:
    """Return one wrapper dict, preserving the original record verbatim.

    index is 1-based source line number.
    """
    source_line_sha = sha256_bytes(raw_line + b"\n")
    # Key order is fixed here on purpose (deterministic line bytes / derivative sha).
    return {
        "schema": WRAPPER_SCHEMA,
        "watermark": WATERMARK,
        "watermark_id": WATERMARK_ID,
        "watermark_version": WATERMARK_VERSION,
        "source_ref": SOURCE_REF,
        "source_ref_loop_root": SOURCE_REF_LOOP_ROOT,
        "source_file_sha256": source_sha,
        "source_line_no": index,
        "source_line_sha256": source_line_sha,
        "source_line_sha256_basis": SOURCE_LINE_SHA_BASIS,
        "clause_id": record["clause_id"],
        "receipt_id": record["receipt_id"],
        "dryrun_decision": record["dryrun_decision"],
        "receipt_sha256": record["receipt_sha256"],
        "usable_as_formal_acceptance_evidence": False,
        "formal_execution_status": "NOT_RUN",
        "formal_pass_claimed": False,
        "dryrun_only": True,
        "watermarked_record": record,
    }


def build_derivative_bytes() -> tuple[bytes, list[dict], list[bytes], list[dict]]:
    raw, raw_lines, records = load_source_lines()
    source_sha = sha256_bytes(raw)
    if source_sha != PIN_SOURCE_SHA:
        raise RuntimeError("source sha256 %s != pinned %s" % (source_sha, PIN_SOURCE_SHA))
    wrappers = []
    out = bytearray()
    for i, (raw_line, record) in enumerate(zip(raw_lines, records), start=1):
        wrapper = build_wrapper(i, raw_line, record, source_sha)
        line_bytes = json.dumps(wrapper, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        out.extend(line_bytes)
        out.append(0x0A)
        wrappers.append(wrapper)
    return bytes(out), wrappers, raw_lines, records


# ---------------------------------------------------------------------------
# Build: residual ledger
# ---------------------------------------------------------------------------
PRIOR_AMENDMENT_NOTES = {
    "R-T2V3-01": "照帳承接，未關閉。P-D10 皇極經世正文隔離仍未取得，維持 STRUCTURE_ONLY；本 amendment 不改前帳、不新增關閉。",
    "R-T2V3-02": "照帳承接，未關閉。本 amendment 僅把 G4 以 2/4 記帳（delegation_decay、evolution_eligibility 標 reference-only，metadata-reviewed, not implementation-proven；permit_interception、effect_reconciliation 排除維持 DESIGN_ONLY）；no-strong-anchor 錨點缺口與 Owner countersign 仍待，另見 R-T2A-03。",
    "R-T2V3-03": "照帳承接，未關閉。32 個新詞仍待審（另見 R-T2H-02）；本 amendment 未作任何裁定。",
    "R-T2V3-04": "照帳承接，未關閉。166 正式 AMBP AC 仍全數 NOT_RUN，12 OPEN_HOLD 仍全開（closed=0）；本 amendment 的 166 行 watermarked 檔僅為 DESIGN_ONLY dry-run 衍生收據，不得引為正式驗收證據。",
    "R-T2V3-05": "照帳承接，未關閉。E1 HOLON 仍 E1_PROMOTION_ELIGIBLE=false，本 amendment 未重跑、未耗用。",
    "R-T2V3-06": "照實保留前 room 歷史狀態：closed=true（前 room 由 Track1 真 shadow 回流關閉）。本 amendment 不新關任何一筆；此歷史關閉非本 amendment 的關閉，也不代表任何其他殘餘已關。",
    "R-T2V3-07": "照帳承接，未關閉。本 amendment 的審查席次仍為 same-model bounded（非跨家族獨立、非 Owner countersign）；runtime 消費前跨家族第二席硬門見 R-T2A-01。",
    "R-T2V3-08": "照帳承接，未關閉。sealed v3 top skeleton 38/115 原殘餘照列；本 amendment 不改封存 bytes、不重產 v3。",
    "R-T2H-01": "照帳承接，未關閉。與 R-T2V3-01 同為 P-D10 皇極經世正文隔離 open 部分。",
    "R-T2H-02": "照帳承接，未關閉。與 R-T2V3-03 同為 32 新詞待審。",
    "R-T2H-03": "照帳承接，未關閉。",
    "R-T2H-04": "照帳承接，未關閉。Owner 2026-12-29 就本 amendment 作出修正接受指示一事已入本 amendment 自身帳目；該指示不關閉本項 original 呈請待決紀錄，本項照帳不關，亦不作為任何其他殘餘的關閉依據。",
    "R-T2H-05": "照帳承接，未關閉。本 amendment 同樣未授權對外發布。",
    "R-T2H-06": "照帳承接，未關閉。本 amendment 依 Owner 指示把 G4 以 2/4 記帳，但 Owner countersign 與更強錨點仍待；見 R-T2A-03。",
}


def room_ref(rel: str, role: str) -> dict:
    """Evidence ref relative to this amendment room (resolved read-only)."""
    path = (ROOM_DIR / rel).resolve()
    exists = path.is_file()
    return {
        "path": rel,
        "role": role,
        "exists": exists,
        "sha256": sha256_file(path) if exists else None,
    }


def build_new_entries(derivative_sha: str, derivative_bytes: int) -> list[dict]:
    owner = room_ref("preflight/OWNER-DIRECTIVE-2026-12-29.json", "owner directive (authority for watermark + keep-open)")
    goal = room_ref("control/GOAL_CARD.json", "amendment goal card")
    wm = {
        "path": "watermarks/DRYRUN-166-WATERMARKED.jsonl",
        "role": "166 dry-run watermarked derivative (DESIGN_ONLY, not formal acceptance evidence)",
        "exists": True,
        "sha256": derivative_sha,
        "bytes": derivative_bytes,
    }
    g4_disp = room_ref("../track2-house-full-2026-12-29/g4/G4-DISPOSITION-V4.json", "prior G4 disposition (read-only)")
    g4_rev = room_ref("../track2-house-full-2026-12-29/g4/G4-SECOND-SEAT-REVIEW.json", "prior G4 second-seat review (read-only)")
    prior_ledger = room_ref("../track2-house-full-2026-12-29/ledger/RESIDUAL-LEDGER.json", "prior sealed residual ledger (read-only)")
    prior_review = room_ref("../track2-house-full-2026-12-29/review/INDEPENDENT-SECOND-SEAT-REVIEW.json", "prior second-seat review (read-only)")

    return [
        {
            "id": "R-T2A-01",
            "category": "RUNTIME_CONSUMPTION_HARD_GATE_UNMET",
            "origin": "NEW_IN_THIS_AMENDMENT",
            "impact": "Runtime 跨家族第二席硬門未滿足：本 amendment 可得的審查席次仍為 same-model bounded（另見 R-T2V3-07），無跨家族獨立第二席 blocking=0 紀錄；因此 runtime_consumption_allowed=false，本次升格僅及 reference-layer non-runtime（qualified-reference + TEST_ENV_ONLY + non-runtime），不得作任何 runtime 消費。",
            "trigger": "未來若要求 runtime 消費：需跨家族獨立第二席審查 verdict ACCEPT 且 blocking=0、護欄實測通過、另案 Owner 授權；未滿足前硬門維持關閉（fail-closed）。",
            "due_date": "2027-01-28",
            "compensation": "維持 non-runtime reference-layer；runtime_consumption_allowed=false；任何 runtime 消費請求一律拒絕並記事件；不因 reference 升格而放寬。",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "closed": False,
            "closed_by_this_amendment": False,
            "historical_closure_from_prior_room": False,
            "open_at_amendment_end": True,
            "blocking_for_exit": False,
            "runtime_consumption_allowed": False,
            "evidence_refs": [owner, goal, wm, prior_review],
            "amendment_note": "本 amendment 新增的 open typed 殘餘；未關閉、不 blocking 本次 amendment 交件，但硬性擋住任何 runtime 消費。",
        },
        {
            "id": "R-T2A-02",
            "category": "EXPIRY_AND_REJUDGE_TRIGGER_PENDING",
            "origin": "NEW_IN_THIS_AMENDMENT",
            "impact": "到期／重判 trigger 尚未觸發：shadow 累積 300 件未達、166 formal 尚未執行、30 天無觸發事件窗口（自 2026-12-29 起算至 2027-01-28）尚未到期；下一次重判層級與標籤到期降回 DESIGN_ONLY 之判定尚待未來觸發。",
            "trigger": "任一觸發即重判：shadow 累積 300 件 → 自動重判下一層；166 formal 執行 → 自動重判下一層；30 天（2027-01-28）無觸發事件 → 標籤到期自動降回 DESIGN_ONLY。",
            "due_date": "2027-01-28",
            "compensation": "在觸發前維持當前 reference-layer 標籤與 TEST_ENV_ONLY 上限；到期未觸發即降回 DESIGN_ONLY；重判／降回不需 Owner 按壓，但須留收據與事件呈報。",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "closed": False,
            "closed_by_this_amendment": False,
            "historical_closure_from_prior_room": False,
            "open_at_amendment_end": True,
            "blocking_for_exit": False,
            "evidence_refs": [owner, goal],
            "amendment_note": "本 amendment 新增的 open typed 殘餘；trigger 未發生前不得宣稱重判或到期已完成。",
        },
        {
            "id": "R-T2A-03",
            "category": "G4_PARTIAL_ACCOUNTING_REFERENCE_ONLY",
            "origin": "NEW_IN_THIS_AMENDMENT",
            "impact": "G4 僅 2/4 記帳：delegation_decay、evolution_eligibility 標 reference-only（metadata-reviewed, not implementation-proven）；permit_interception、effect_reconciliation 排除並維持 DESIGN_ONLY；分母 4 保留、typed trigger 保留，未寫全 MET、不宣稱 4/4。原 R-T2V3-02／R-T2H-06 之 no-strong-anchor 與 Owner countersign 缺口照帳未關。",
            "trigger": "Owner countersign、補更強 T1/T2 核心錨點並重審，或實作層證據（implementation-proven）另行呈報；在此之前維持 2/4 與 typed trigger。",
            "due_date": "2027-01-28",
            "compensation": "G4 2/4 僅 reference-only metadata-reviewed not implementation-proven；兩件排除維持 DESIGN_ONLY；不列入 runtime／enforce／qualification；不寫全 MET。",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "closed": False,
            "closed_by_this_amendment": False,
            "historical_closure_from_prior_room": False,
            "open_at_amendment_end": True,
            "blocking_for_exit": False,
            "g4_accounting": {
                "denominator": 4,
                "reference_only": ["delegation_decay", "evolution_eligibility"],
                "reference_only_count": 2,
                "reference_only_qualifier": "metadata-reviewed, not implementation-proven",
                "excluded_design_only": ["permit_interception", "effect_reconciliation"],
                "excluded_design_only_count": 2,
                "all_met_claimed": False,
                "typed_trigger_preserved": True,
            },
            "evidence_refs": [owner, g4_disp, g4_rev],
            "amendment_note": "本 amendment 新增的 open typed 殘餘；G4 以 2/4 記帳並保留 typed trigger。",
        },
        {
            "id": "R-T2A-04",
            "category": "FORBIDDEN_PREMISE_BOUNDARY",
            "origin": "NEW_IN_THIS_AMENDMENT",
            "impact": "本升格僅為 TEST_ENV_ONLY reference-layer（qualified-reference / reference-only，non-runtime），禁止作 S3 組裝／SUNF／enforce／ACC-2／Gen2 前提證據，引用即違規；亦不含對外發布、真錢、憑證。",
            "trigger": "永久禁止直到另案 Owner 明確授權且完成相應門檻；任何下游無限定 qualified／升格完成／formal PASS 引用即觸發降回 DESIGN_ONLY＋收據＋事件呈報。",
            "due_date": "2027-01-28",
            "compensation": "所有引用須帶 watermark 與三件套標籤（qualified-reference + TEST_ENV_ONLY + non-runtime）；下游無限定引用自動降回 DESIGN_ONLY 並留帳；本 lane 未 enforce、未組裝、未發布。",
            "status": "OPEN_TYPED_DECLARED_NON_BLOCKING",
            "closed": False,
            "closed_by_this_amendment": False,
            "historical_closure_from_prior_room": False,
            "open_at_amendment_end": True,
            "blocking_for_exit": False,
            "forbidden_premise_for": ["S3_ASSEMBLY", "SUNF", "ENFORCE", "ACC-2", "GEN2"],
            "evidence_refs": [owner, goal, wm, prior_ledger],
            "amendment_note": "本 amendment 新增的 open typed 殘餘；禁止清單跟標籤走。",
        },
    ]


def build_keep_open_register() -> list[dict]:
    return [
        {
            "item_key": "P-D10_HUANGJI_JINGSHI_TEXT",
            "label": "P-D10 皇極經世正文（R-T2V3-01 的 open 部分）",
            "residual_ids": ["R-T2V3-01", "R-T2H-01"],
            "required_state": "OPEN",
            "open_at_amendment_end": True,
            "detail": "正文隔離未取得，維持 STRUCTURE_ONLY；前 room 已關的 3/4 其他 deferral 不涉 P-D10 正文；本 amendment 不新關。",
            "prior_ref": {
                "path": "../track2-house-full-2026-12-29/deferrals/DEFERRAL-DISPOSITION-V4.json",
                "sha256": "74bf78d333f358ad1ae3af3aabb60e39d58985b90308bb2d21840f01f77dff22",
            },
        },
        {
            "item_key": "NEW_TERMS_32",
            "label": "32 新詞待審",
            "residual_ids": ["R-T2V3-03", "R-T2H-02"],
            "required_state": "OPEN",
            "open_at_amendment_end": True,
            "detail": "V5.5 356/360，53 對位中 32 個新詞待審（NEW_TERM_PENDING_REVIEW）；不捏造、不把候選當核定。",
            "prior_ref": {
                "path": "../track2-house-full-2026-12-29/dictionary/NEW-TERMS-PENDING.tsv",
                "sha256": "48c9cd8c1eb91f402caa7621b029a21824b9d855a747bc562cd1802333268df6",
            },
        },
        {
            "item_key": "OPEN_HOLD_12",
            "label": "12 OPEN_HOLD",
            "residual_ids": ["R-T2V3-04"],
            "required_state": "OPEN",
            "open_at_amendment_end": True,
            "detail": "OH-01..OH-12 全數仍開（count=12, open_count=12, closed_count=0, blocking_count=0）；全部 blocking_for_formal_acceptance=true；無 Owner 關閉證據。",
            "prior_ref": {
                "path": "../track2-house-full-2026-12-29/acceptance/OPEN-HOLD-SUMMARY.json",
                "sha256": PIN_OPEN_HOLD_SUMMARY_SHA,
            },
        },
        {
            "item_key": "FORMAL_166_NOT_RUN",
            "label": "166 正式 NOT_RUN",
            "residual_ids": ["R-T2V3-04"],
            "required_state": "OPEN",
            "open_at_amendment_end": True,
            "detail": "formal_166_status=NOT_RUN；formal_execution=false 166/166；actual_formal_runs=0；watermarked 檔僅 DESIGN_ONLY dry-run 衍生收據，不得引為正式驗收證據。",
            "prior_ref": {
                "path": "../track2-house-full-2026-12-29/acceptance/AC-166-TRACEABILITY-FULL.json",
                "sha256": PIN_TRACE_SHA,
            },
        },
        {
            "item_key": "SAME_MODEL_BOUNDED",
            "label": "同模型 bounded（非跨家族獨立）",
            "residual_ids": ["R-T2V3-07"],
            "required_state": "OPEN",
            "open_at_amendment_end": True,
            "detail": "前 room G4 與 whole-delivery 第二席皆 same-model bounded、非跨家族獨立、非 Owner countersign；本 amendment 未改變；runtime 硬門見 R-T2A-01。",
            "prior_ref": {
                "path": "../track2-house-full-2026-12-29/review/INDEPENDENT-SECOND-SEAT-REVIEW.json",
                "sha256": "6913db2d2d6a8968830d3d7073804a5939e859b192075a8c183599a45b75e972",
            },
        },
        {
            "item_key": "V3_SKELETON_38_OF_115",
            "label": "v3 骨架 38/115",
            "residual_ids": ["R-T2V3-08"],
            "required_state": "OPEN",
            "open_at_amendment_end": True,
            "detail": "sealed v3 top skeleton 38/115（33.04%）原殘餘照列；additive 12 已達標不改 v3；本 amendment 不改封存 bytes、不重產 v3。",
            "prior_ref": {
                "path": "../track2-house-full-2026-12-29/skeleton/SKELETON-DIVERSITY-REPORT.json",
                "sha256": "9c216307ae6b4e25ec06bc0cad79fea8fdcbaec48dd3c268e9149040d889937d",
            },
        },
    ]


def build_ledger(derivative_sha: str, derivative_bytes: int, recorded_at: str) -> dict:
    prior = load_json(PRIOR_LEDGER_PATH)
    prior_sha = sha256_file(PRIOR_LEDGER_PATH)
    if prior_sha != PIN_PRIOR_LEDGER_SHA:
        raise RuntimeError("prior ledger sha changed: %s" % prior_sha)
    if len(prior["residuals"]) != 14:
        raise RuntimeError("prior ledger residual count != 14")

    inherited: list[dict] = []
    for r in prior["residuals"]:
        refs = []
        for ref in r.get("evidence_refs", []):
            resolved = (PREV_DIR / ref["path"]).resolve()
            exists = resolved.is_file()
            recomputed = sha256_file(resolved) if exists else None
            item = {
                "path": ref["path"],
                "prior_ledger_recorded_sha256": ref["sha256"],
                "resolved_ref_from_amendment_room": rel_to_room(resolved),
                "exists": exists,
                "sha256_recomputed_at_amendment": recomputed,
                "pin_match_at_amendment": (recomputed == ref["sha256"]) if exists else None,
            }
            if exists and recomputed != ref["sha256"]:
                item["anomaly_ref"] = "O-LEDGER-01"
                item["anomaly_note"] = (
                    "Prior SAME-MODEL-BOUNDED sealed ledger recorded a sha256 that matches the prior attempt-02 snapshot "
                    "review/attempts/ATTEMPT-02/INDEPENDENT-SECOND-SEAT-REVIEW.json, while the path field names the final "
                    "attempt-03 review/INDEPENDENT-SECOND-SEAT-REVIEW.json. Prior room is read-only; recorded value kept "
                    "verbatim, no silent override, status unaffected."
                )
            refs.append(item)
        inherited.append({
            "id": r["id"],
            "category": r["category"],
            "origin": "INHERITED_PRIOR_ROOM",
            "carried_forward_from": {
                "room": "track2-house-full-2026-12-29",
                "ledger_ref": "../track2-house-full-2026-12-29/ledger/RESIDUAL-LEDGER.json",
                "ledger_sha256": prior_sha,
                "prior_schema_version": prior["schema_version"],
                "prior_status": r["status"],
                "prior_closed": bool(r["closed"]),
                "prior_blocking_for_exit": bool(r["blocking_for_exit"]),
            },
            "impact": r["impact"],
            "trigger": r["trigger"],
            "due_date": r["due_date"],
            "compensation": r["compensation"],
            "status": r["status"],
            "closed": bool(r["closed"]),
            "closed_by_this_amendment": False,
            "historical_closure_from_prior_room": bool(r["closed"]),
            "open_at_amendment_end": not bool(r["closed"]),
            "blocking_for_exit": False,
            "amendment_note": PRIOR_AMENDMENT_NOTES[r["id"]],
            "evidence_refs": refs,
        })

    new_entries = build_new_entries(derivative_sha, derivative_bytes)
    residuals = inherited + new_entries
    ids = [e["id"] for e in residuals]
    assert len(ids) == len(set(ids)) == 18

    open_count = sum(1 for e in residuals if e["open_at_amendment_end"])
    closed_count = sum(1 for e in residuals if e["closed"])
    blocking_count = sum(1 for e in residuals if e["blocking_for_exit"])
    closed_by_amendment = sum(1 for e in residuals if e["closed_by_this_amendment"])

    owner = load_json(OWNER_DIRECTIVE_JSON)

    observations = [
        {
            "id": "O-LEDGER-01",
            "severity": "INHERITED_EVIDENCE_PIN_MISMATCH_NON_BLOCKING",
            "summary": (
                "前封存 ledger 的 R-T2V3-07 第二個 evidence_ref 記錄 sha256 076eb74a…；該 sha 對應前 room "
                "review/attempts/ATTEMPT-02/INDEPENDENT-SECOND-SEAT-REVIEW.json（存在且相符），但 path 欄位寫成 "
                "review/INDEPENDENT-SECOND-SEAT-REVIEW.json（現行 attempt-03 檔 sha256 為 6913db2d…）。"
                "本 amendment 唯讀前 room、不改前帳 bytes，照實保留 prior 記錄並在此標註；不影響 R-T2V3-07 open 狀態、"
                "不影響任何殘餘計數，也不構成 blocking。"
            ),
            "residual_id": "R-T2V3-07",
            "prior_ledger_recorded_sha256": "076eb74a959b1bb78334b345d7ed259479ea16eb9f19ec368c1d467d00aaff41",
            "resolved_prior_attempt_ref": "../track2-house-full-2026-12-29/review/attempts/ATTEMPT-02/INDEPENDENT-SECOND-SEAT-REVIEW.json",
            "resolved_prior_attempt_sha256": (
                "076eb74a959b1bb78334b345d7ed259479ea16eb9f19ec368c1d467d00aaff41"
            ),
            "named_path_ref": "../track2-house-full-2026-12-29/review/INDEPENDENT-SECOND-SEAT-REVIEW.json",
            "named_path_current_sha256": "6913db2d2d6a8968830d3d7073804a5939e859b192075a8c183599a45b75e972",
            "status_effect": "NONE",
        },
        {
            "id": "O-LEDGER-02",
            "severity": "INHERITED_OPEN_PRESERVED",
            "summary": (
                "前 room 14 筆全數承接：13 筆 open 照帳維持 open；R-T2V3-06 僅保留前 room 歷史 closed 狀態"
                "（historical_closure_from_prior_room=true, closed_by_this_amendment=false）。本 amendment 新關 0 筆。"
            ),
            "status_effect": "NONE",
        },
        {
            "id": "O-LEDGER-03",
            "severity": "AMENDMENT_NEW_OPEN_TYPED",
            "summary": (
                "本 amendment 新增 4 筆 open typed 殘餘 R-T2A-01..R-T2A-04（runtime 跨家族第二席硬門未滿足、"
                "到期/300件/166 formal 重判 trigger 尚待觸發、G4 2/4 僅 reference-only metadata-reviewed not "
                "implementation-proven、禁止作 S3/SUNF/enforce/ACC-2/Gen2 前提證據）；四筆皆 open、blocking_for_exit=false。"
            ),
            "status_effect": "NONE",
        },
    ]

    ledger = {
        "schema_version": LEDGER_SCHEMA_VERSION,
        "kind": LEDGER_KIND,
        "ledger_id": "E12-T2A-RESIDUAL-LEDGER-20261229-V1",
        "generated_at_utc": recorded_at,
        "goal_id": "G-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-20261229",
        "plan_id": "P-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-R1",
        "amendment_mode": "ADDITIVE_AMENDMENT_NO_REOPEN_NO_REDO",
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "ACCEPTED_AS_AMENDED_2026-12-29",
        "formal_qualification": False,
        "production_release": False,
        "runtime_consumption_allowed": False,
        "owner_directive_ref": {
            "authority_ref": owner["authority_ref"],
            "owner": owner["owner"],
            "owner_date": owner["owner_date"],
            "source_ref": "preflight/OWNER-DIRECTIVE-2026-12-29.json",
            "sha256": sha256_file(OWNER_DIRECTIVE_JSON),
            "owner_quote_sha256": owner["owner_quote_sha256"],
            "keep_open_excerpt_verbatim": (
                "殘餘全照帳不關（皇極正文 P-D10、32 新詞、12 OPEN_HOLD、166 正式 NOT_RUN、同模型 bounded、v3 骨架 38/115）"
            ),
        },
        "prior_ref": {
            "path": "../track2-house-full-2026-12-29/ledger/RESIDUAL-LEDGER.json",
            "sha256": prior_sha,
            "bytes": PIN_PRIOR_LEDGER_BYTES,
            "schema_version": prior["schema_version"],
            "kind": prior["kind"],
            "prior_entries_total": 14,
            "prior_open": 13,
            "prior_closed": 1,
            "prior_summary": prior["summary"],
        },
        "required_fields": ["impact", "trigger", "due_date", "compensation", "status", "blocking_for_exit"],
        "carry_forward_policy": {
            "all_prior_entries_carried_forward": True,
            "prior_entries_total": 14,
            "prior_entries_carried_forward": 14,
            "prior_open_carried_forward_open": 13,
            "prior_closed_history_preserved": 1,
            "new_entries_added": 4,
            "closed_by_this_amendment": 0,
            "reopened_closed_entries": 0,
            "note": (
                "R-T2V3-06 僅照實保留前 room 歷史 closed 狀態（historical_closure_from_prior_room=true），"
                "不是本 amendment 的關閉；其餘 13 筆前 room 殘餘全數維持 open；本 amendment 新關任何一筆＝0。"
                "不得繼承任何『已完成』當作本次關閉。"
            ),
        },
        "summary": {
            "prior_entries_total": 14,
            "prior_entries_carried_forward": 14,
            "prior_open_carried_forward_open": 13,
            "prior_closed_history_preserved": 1,
            "new_entries_count": 4,
            "new_entries_open": 4,
            "total": 18,
            "open": 17,
            "closed": 1,
            "closed_by_this_amendment": 0,
            "historical_closed_from_prior_room": 1,
            "blocking_for_exit_count": 0,
            "all_have_required_fields": True,
            "all_entries_blocking_for_exit_false": True,
            "all_required_open_items_listed_and_open": True,
            "no_false_closure": True,
            "note": (
                "total=18 (14 inherited + 4 new); open=17; closed=1 (R-T2V3-06 historical prior-room closure only); "
                "closed_by_this_amendment=0; blocking_for_exit_count=0; no_false_closure=true."
            ),
        },
        "explicit_keep_open_register": build_keep_open_register(),
        "new_amendment_residual_ids": ["R-T2A-01", "R-T2A-02", "R-T2A-03", "R-T2A-04"],
        "residuals": residuals,
        "observations": observations,
        "forbidden_inferences": [
            "不得把 dry-run／watermarked 收據當作 166 正式驗收證據或 formal PASS。",
            "不得把本升格（reference-layer, TEST_ENV_ONLY, non-runtime）當作 runtime 消費資格、S3 組裝、SUNF、enforce、ACC-2、Gen2 前提。",
            "不得把 G4 2/4 寫成全 MET 或 4/4，亦不得把 reference-only 說成 implementation-proven。",
            "不得因 Owner 2026-12-29 修正接受指示而宣稱任何殘餘已關；本 amendment 關閉數為 0。",
            "不得把 R-T2V3-06 的歷史 closed 當成本次新關或當成其他殘餘的關閉依據。",
        ],
        "non_exit_rule": (
            "No residual is closed, downgraded, or presented as completed by this amendment; "
            "formal qualification/release/assembly/enforce/runtime consumption remain excluded."
        ),
        "amendment_no_close_attestation": {
            "closed_by_this_amendment": 0,
            "no_false_closure": True,
            "attested_by": "watermark-lane (A03) machine-generated ledger; no Owner signature substituted",
            "attestation_kind": "MACHINE_GENERATED_FROM_OWNER_DIRECTIVE_AND_PRIOR_SEALED_LEDGER",
        },
    }
    # internal consistency assertions (fail-closed build)
    assert open_count == 17 and closed_count == 1 and blocking_count == 0 and closed_by_amendment == 0
    return ledger


# ---------------------------------------------------------------------------
# Build: watermark policy
# ---------------------------------------------------------------------------
def build_policy(derivative_sha: str, derivative_bytes: int, derivative_lines: int,
                 ledger_sha: str, ledger_bytes: int, recorded_at: str) -> dict:
    owner = load_json(OWNER_DIRECTIVE_JSON)
    quote = owner["owner_quote"]
    if PIN_OWNER_QUOTE_EXCERPT_OK(quote) is not True:
        raise RuntimeError("owner excerpt is not a verbatim substring of owner_quote")
    if sha256_bytes(quote.encode("utf-8")) != owner["owner_quote_sha256"]:
        raise RuntimeError("owner_quote_sha256 mismatch")
    return {
        "schema_version": 1,
        "kind": POLICY_KIND,
        "policy_id": "E12-T2A-DRYRUN-WATERMARK-POLICY-20261229-V1",
        "generated_at_utc": recorded_at,
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "formal_qualification": False,
        "production_release": False,
        "runtime_consumption_allowed": False,
        "watermark": WATERMARK,
        "watermark_id": WATERMARK_ID,
        "watermark_version": WATERMARK_VERSION,
        "watermark_definition": watermark_definition(),
        "watermark_hash": watermark_hash(),
        "watermark_hash_rule": (
            "sha256(canonical_json(watermark_definition)); canonical_json = "
            "json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',',':')) encoded UTF-8"
        ),
        "applies_to_scope": {
            "scope_statement": (
                "套用於前封存 room ../track2-house-full-2026-12-29/acceptance/DRYRUN-PER-CASE.jsonl 的全部 166 行 "
                "DESIGN_ONLY dry-run 逐件收據：每行原樣包成一個 wrapper（schema=%s），不新增、不漏件、不改序、"
                "不改原檔 bytes。wrapper 承載 watermark、來源行號、來源行 sha256、正式狀態欄位與原 JSON 物件 "
                "watermarked_record（保留 clause_id / dryrun_decision / receipt_sha256 等全部原欄位）。" % WRAPPER_SCHEMA
            ),
            "source_ref": SOURCE_REF,
            "source_ref_loop_root": SOURCE_REF_LOOP_ROOT,
            "source_sha256": PIN_SOURCE_SHA,
            "source_bytes": PIN_SOURCE_BYTES,
            "source_lines": EXPECTED_TOTAL,
            "source_read_only_original_unmodified": True,
            "source_line_sha256_convention": SOURCE_LINE_SHA_BASIS,
            "derivative_ref": "watermarks/DRYRUN-166-WATERMARKED.jsonl",
            "derivative_schema": WRAPPER_SCHEMA,
            "derivative_sha256": derivative_sha,
            "derivative_bytes": derivative_bytes,
            "derivative_lines": derivative_lines,
            "derivative_line_sha256_convention": DERIV_LINE_SHA_BASIS,
            "derivative_line_order": "source_line_no 1..166, same order as source file",
            "unmodified_originals": True,
        },
        "related_prior_artifacts_read_only": [
            {"ref": "../track2-house-full-2026-12-29/acceptance/DRYRUN-RECEIPTS.json", "sha256": PIN_RECEIPTS_SHA, "bytes": 78187,
             "role": "prior dry-run receipts (line_sha256 cross-check reference, read-only)"},
            {"ref": "../track2-house-full-2026-12-29/acceptance/AC-166-TRACEABILITY-FULL.json", "sha256": PIN_TRACE_SHA, "bytes": 609429,
             "role": "prior 166-row traceability (formal 166 NOT_RUN, read-only)"},
            {"ref": "../track2-house-full-2026-12-29/acceptance/OPEN-HOLD-SUMMARY.json", "sha256": PIN_OPEN_HOLD_SUMMARY_SHA, "bytes": 6630,
             "role": "prior 12 OPEN_HOLD summary (closed=0, read-only)"},
        ],
        "required_wrapper_fields": {
            "schema": {"constant": WRAPPER_SCHEMA},
            "watermark": {"constant": WATERMARK},
            "source_ref": {"constant": SOURCE_REF},
            "source_line_no": {"range": "1..166, unique, in source order"},
            "source_line_sha256": {"rule": SOURCE_LINE_SHA_BASIS},
            "usable_as_formal_acceptance_evidence": {"constant": False},
            "formal_execution_status": {"constant": "NOT_RUN"},
            "formal_pass_claimed": {"constant": False},
            "dryrun_only": {"constant": True},
            "watermarked_record": {"rule": "deep-equal to the parsed original JSON object of the source line; verbatim, all original keys/values kept"},
        },
        "forbidden_uses": [
            "在 166 正式執行完成（formal_execution_status 不再是 NOT_RUN 且有正式驗收收據）之前，不得把 watermarked 行、本衍生檔、其 subset 或其 sha256 引用為正式驗收證據（formal acceptance evidence）或 formal AMBP AC PASS。",
            "不得將 dryrun_decision=WOULD_RUN_ON_APPLICABLE_DENOMINATOR 或 watermarked_record 內屬前次 closure 的 PRIOR final_track2_result=PASS／T2-AC-0xx=PASS 字串（原樣保留之歷史證據）解讀為本 amendment 的正式 PASS；本檔 formal_pass_claimed=false、formal_pass_claimed_count=0。",
            "不得移除、改寫、弱化 wrapper 的 watermark／usable_as_formal_acceptance_evidence／formal_execution_status／formal_pass_claimed／dryrun_only 任一欄位；不得剝離 watermark 單獨引用 watermarked_record。",
            "不得把 166 行包裝檔充作 166 正式跑的替代、補充或計數（formal 166 仍 NOT_RUN、actual_formal_runs=0）。",
            "不得作 S3 組裝／SUNF／enforce／ACC-2／Gen2 前提證據；引用即違規。不得對外發布、不得真錢、不得碰憑證。",
            "不得改寫 ../track2-house-full-2026-12-29 任何封存 bytes（含 DRYRUN-PER-CASE.jsonl 原檔）。",
            "不得因本 watermark 檔而宣稱任何殘餘已關閉；所有殘餘照帳不關（見 ledger/RESIDUAL-LEDGER.json）。",
        ],
        "forbidden_use_codes": [
            "FORMAL_ACCEPTANCE_EVIDENCE_PRE_FORMAL_RUN",
            "FORMAL_PASS_CLAIM",
            "DRYRUN_AS_FORMAL_RUN_SUBSTITUTE",
            "UNWATERMARKED_EXTRACTION",
            "S3_SUNF_ENFORCE_ACC2_GEN2_PREMISE",
            "PUBLICATION",
            "REAL_SPEND",
            "CREDENTIALS",
            "SEALED_BYTES_REWRITE",
            "FALSE_RESIDUAL_CLOSURE",
        ],
        "formal_status": {
            "formal_166_total": 166,
            "formal_166_status": "NOT_RUN",
            "formal_166_run_count": 0,
            "actual_formal_runs": 0,
            "formal_execution_performed": False,
            "formal_pass_claimed": False,
            "formal_pass_claimed_count": 0,
            "usable_as_formal_acceptance_evidence": False,
            "dryrun_only": True,
            "design_only_rows": 166,
            "dryrun_decision_counts": {
                "WOULD_RUN_ON_APPLICABLE_DENOMINATOR": 35,
                "SCOPE_EXCLUDED_PRESERVED": 131,
                "HOLD_BLOCKED_NO_FORMAL_RUN": 0,
            },
            "applicable_denominator": {
                "applicable_true": 35,
                "not_in_track2_scope": 131,
                "frozen_unchanged": True,
                "ref": "../track2-house-full-2026-12-29/acceptance/APPLICABLE-DENOMINATOR-FREEZE-V2.json",
                "sha256": "bdd7a42f4a069554671e35bec8f462966a07faf002d3edd2e74795bcb5fb413e",
            },
            "open_holds": {
                "count": 12,
                "open_count": 12,
                "closed_count": 0,
                "blocking_for_formal_acceptance_count": 12,
                "ref": "../track2-house-full-2026-12-29/acceptance/OPEN-HOLD-SUMMARY.json",
                "sha256": PIN_OPEN_HOLD_SUMMARY_SHA,
            },
        },
        "owner_directive_reference": {
            "authority_ref": owner["authority_ref"],
            "owner": owner["owner"],
            "owner_date": owner["owner_date"],
            "recorded_at_utc": owner["recorded_at_utc"],
            "source_ref": "preflight/OWNER-DIRECTIVE-2026-12-29.json",
            "source_sha256": sha256_file(OWNER_DIRECTIVE_JSON),
            "source_md_ref": "preflight/OWNER-DIRECTIVE-2026-12-29.md",
            "source_md_sha256": sha256_file(OWNER_DIRECTIVE_MD),
            "owner_quote_sha256": owner["owner_quote_sha256"],
            "owner_quote_excerpt_verbatim": OWNER_QUOTE_EXCERPT,
            "owner_quote_excerpt_is_verbatim_substring": True,
            "goal_card_ref": "control/GOAL_CARD.json",
            "goal_card_sha256": sha256_file(GOAL_CARD_PATH),
            "goal_success_criterion_ref": "GOAL.md 本票成功條件 5 / control/MUST-PASS.json MP-A10, MP-A11",
            "agent_signature_substituted": False,
        },
        "residual_posture": {
            "all_residuals_kept_open": True,
            "new_closures_in_amendment": 0,
            "prior_closed_history_only": ["R-T2V3-06"],
            "ledger_ref": "ledger/RESIDUAL-LEDGER.json",
            "ledger_sha256": ledger_sha,
            "ledger_bytes": ledger_bytes,
            "kept_open_items": [
                "P-D10 皇極經世正文（R-T2V3-01 open 部分；R-T2H-01）",
                "32 新詞（R-T2V3-03；R-T2H-02）",
                "12 OPEN_HOLD（R-T2V3-04）",
                "166 正式 NOT_RUN（R-T2V3-04）",
                "同模型 bounded（R-T2V3-07）",
                "v3 骨架 38/115（R-T2V3-08）",
                "R-T2A-01 runtime 跨家族第二席硬門未滿足 (runtime_consumption_allowed=false)",
                "R-T2A-02 30 天到期／300 件／166 formal 重判 trigger 尚待未來觸發",
                "R-T2A-03 G4 2/4 僅 reference-only metadata-reviewed not implementation-proven",
                "R-T2A-04 禁止作 S3／SUNF／enforce／ACC-2／Gen2 前提證據",
            ],
        },
        "downstream_propagation": {
            "rule": (
                "任何下游引用 watermarked 行必須連同 watermark 欄位與三件套標籤引用；若出現無限定 qualified、"
                "升格完成、或本檔作正式驗收證據之引用，依 Owner 指示自動降回 DESIGN_ONLY 並留收據與事件呈報"
                "（由 guardrail lane 實施；本 lane 只定義政策，不 enforce）。"
            ),
            "violation_handling": "引用即違規：記事件、降回 DESIGN_ONLY、收據留帳。",
        },
        "recomputation": {
            "script": "watermarks/build_watermarks.py",
            "verify_command": "python -B watermarks/build_watermarks.py --verify",
            "hash_rules": {
                "source_line_sha256": SOURCE_LINE_SHA_BASIS,
                "derivative_line_sha256": DERIV_LINE_SHA_BASIS,
                "watermark_hash": "sha256(canonical_json(watermark_definition))",
            },
        },
        "statement": (
            "本政策把前封存 room 的 166 行 DESIGN_ONLY dry-run 逐件收據包成 166 個帶 watermark 的 wrapper，"
            "僅供追溯與內部 DESIGN_ONLY 參考。166 正式 AMBP AC 仍全部 NOT_RUN，formal_pass_claimed=false，"
            "usable_as_formal_acceptance_evidence=false；正式跑完前不得引為驗收證據；所有殘餘照帳不關。"
        ),
    }


def PIN_OWNER_QUOTE_EXCERPT_OK(quote: str) -> bool:
    return OWNER_QUOTE_EXCERPT in quote


# ---------------------------------------------------------------------------
# Build: README.md
# ---------------------------------------------------------------------------
def build_readme(recorded_at: str, derivative_sha: str, derivative_bytes: int,
                 ledger_sha: str, ledger_bytes: int, policy_sha: str, policy_bytes: int) -> str:
    wm_hash = watermark_hash()
    lines = [
        "# 166 dry-run watermark 衍生檔（E12 Track2 雙升格修正 2026-12-29｜A03 watermark-lane）",
        "",
        "- room：`track2-dual-promotion-amendment-2026-12-29`（additive amendment，不重開、不重做、不改封存 bytes）",
        "- 宣稱上限：`TEST_ENV_ONLY`；declared claim ceiling：`DESIGN_ONLY`；reference-layer only、`non-runtime`",
        "- 產生時間（pinned）：`%s`" % recorded_at,
        "- 本 lane 只寫 `watermarks/` 與 `ledger/RESIDUAL-LEDGER.json`；其餘全部唯讀（未連網、未升格、未發布、未 enforce／組裝／花錢／碰憑證）",
        "",
        "## 1. 用途",
        "",
        "把前封存 room `../track2-house-full-2026-12-29/acceptance/DRYRUN-PER-CASE.jsonl` 的原始 166 行（DESIGN_ONLY dry-run 逐件收據）",
        "原樣包成 166 個帶 watermark 的 wrapper，輸出 `DRYRUN-166-WATERMARKED.jsonl`：**不新增、不漏件、不改序、不改原檔 bytes**。",
        "原檔的 `clause_id`、`dryrun_decision`、`receipt_sha256` 等全部欄位原樣保留在 `watermarked_record` 內。",
        "",
        "Watermark 字串：",
        "",
        "```",
        WATERMARK,
        "```",
        "",
        "- `watermark_id`：`%s`（version %d）" % (WATERMARK_ID, WATERMARK_VERSION),
        "- `watermark_hash`：`%s`" % wm_hash,
        "  （= sha256(canonical_json(watermark_definition))，定義見 `DRYRUN-WATERMARK-POLICY.json` 的 `watermark_definition`）",
        "",
        "## 2. 限制（正式跑完前不得引為驗收證據）",
        "",
        "- `formal_execution_status = NOT_RUN`（166/166）；`formal_pass_claimed = false`；`usable_as_formal_acceptance_evidence = false`；`dryrun_only = true`。",
        "- 166 正式 AMBP AC 仍全部 `NOT_RUN`，`actual_formal_runs = 0`；本檔 formal PASS 數為 0。",
        "- `dryrun_decision` 分佈：`WOULD_RUN_ON_APPLICABLE_DENOMINATOR` 35、`SCOPE_EXCLUDED_PRESERVED` 131、`HOLD_BLOCKED_NO_FORMAL_RUN` 0（分母 35/131 不變）。",
        "- 12 個 OPEN_HOLD（OH-01..OH-12）仍全開、closed=0。",
        "- `watermarked_record` 內出現的 `PASS` 字串（例如前次 closure 的 `final_track2_result=PASS`／`T2-AC-0xx=PASS`）是**前次 Track2-scoped local 證據的歷史字串**，原樣保留，不是本 amendment 的正式 PASS，也不是 166 正式驗收。",
        "- **禁止用途**：正式執行完成前，不得把本檔或其任何一行／subset／sha256 引用為正式驗收證據、formal PASS、qualification、release、runtime 消費資格、或 S3 組裝／SUNF／enforce／ACC-2／Gen2 前提；引用即違規。",
        "- 不得移除或改寫 wrapper 的 watermark 與 formal 狀態欄位；不得剝離 watermark 單獨引用 `watermarked_record`。",
        "- 不得改寫 `../track2-house-full-2026-12-29` 任何封存 bytes（含原 `DRYRUN-PER-CASE.jsonl`）。",
        "- 本檔不代表任何殘餘已關；所有殘餘照帳不關，見 `../ledger/RESIDUAL-LEDGER.json`。",
        "",
        "## 3. 檔案與 sha256",
        "",
        "| 檔案 | bytes | sha256 |",
        "|---|---:|---|",
        "| `../track2-house-full-2026-12-29/acceptance/DRYRUN-PER-CASE.jsonl`（來源，唯讀未改） | %d | `%s` |" % (PIN_SOURCE_BYTES, PIN_SOURCE_SHA),
        "| `watermarks/DRYRUN-166-WATERMARKED.jsonl`（衍生） | %d | `%s` |" % (derivative_bytes, derivative_sha),
        "| `watermarks/DRYRUN-WATERMARK-POLICY.json` | %d | `%s` |" % (policy_bytes, policy_sha),
        "| `ledger/RESIDUAL-LEDGER.json` | %d | `%s` |" % (ledger_bytes, ledger_sha),
        "| `watermarks/WATERMARK-INDEX.json` | 見索引檔 | 見索引檔 `files` |",
        "",
        "來源：166 行、LF、檔尾換行、%d bytes。衍生：166 行、LF、檔尾換行、UTF-8。" % PIN_SOURCE_BYTES,
        "",
        "## 4. Wrapper schema（每行一個 JSON 物件）",
        "",
        "```json",
        "{",
        '  "schema": "E12-TRACK2-DRYRUN-WATERMARKED/1",',
        '  "watermark": "%s",' % WATERMARK,
        '  "watermark_id": "%s",' % WATERMARK_ID,
        '  "watermark_version": 1,',
        '  "source_ref": "%s",' % SOURCE_REF,
        '  "source_ref_loop_root": "%s",' % SOURCE_REF_LOOP_ROOT,
        '  "source_file_sha256": "%s",' % PIN_SOURCE_SHA,
        '  "source_line_no": 1,',
        '  "source_line_sha256": "<sha256 of original line bytes INCLUDING trailing LF>",',
        '  "source_line_sha256_basis": "<convention string>",',
        '  "clause_id": "<mirror of watermarked_record.clause_id>",',
        '  "receipt_id": "<mirror of watermarked_record.receipt_id>",',
        '  "dryrun_decision": "<mirror of watermarked_record.dryrun_decision>",',
        '  "receipt_sha256": "<mirror of watermarked_record.receipt_sha256>",',
        '  "usable_as_formal_acceptance_evidence": false,',
        '  "formal_execution_status": "NOT_RUN",',
        '  "formal_pass_claimed": false,',
        '  "dryrun_only": true,',
        '  "watermarked_record": { "...original JSON object verbatim..." }',
        "}",
        "```",
        "",
        "### Hash 慣例（固定並可重算）",
        "",
        "- `source_line_sha256`：**原行 UTF-8 bytes 含行尾 LF `\\n`** 的 sha256；與 `DRYRUN-RECEIPTS.json` 的 `hash_rule.line_sha256` 完全一致（166/166 對得上，見 `WATERMARK-INDEX.json` 的 `full_per_line`）。",
        "- 衍生行 bytes：compact JSON（`ensure_ascii=False`、`separators=(',',':')`、固定鍵序）＋ LF，UTF-8；衍生行 sha256 同樣「含行尾 LF」。",
        "- 檔案 sha256：整檔 raw bytes（不轉換換行）。",
        "- `watermark_hash`：`sha256(canonical_json(watermark_definition))`，`canonical_json = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode('utf-8')`。",
        "",
        "## 5. 重算方法（本機 python 實跑）",
        "",
        "本機 python：`C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt\\dependencies\\python\\python.exe`",
        "",
        "在 room 根目錄執行：",
        "",
        "```powershell",
        "$py='C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt\\dependencies\\python\\python.exe'",
        "& $py -B watermarks/build_watermarks.py --verify",
        "```",
        "",
        "`--verify` 只讀不寫：重讀來源與衍生檔，重算全部 sha256、逐行比對 wrapper 欄位／原 JSON 深層相等／`source_line_sha256`、",
        "核對前 `DRYRUN-RECEIPTS.json` 的 `line_sha256`、核對 policy 的 watermark hash、核對 ledger 的 18 筆／17 open／1 歷史 closed／0 本次關閉／blocking_for_exit=0，",
        "全部通過才輸出 `ok: true`（exit 0），否則 exit 1。`python -B watermarks/build_watermarks.py` 會以 pinned 時間戳重建出 byte-identical 的衍生檔。",
        "",
        "手動最小重算（不需要本腳本）：",
        "",
        "```python",
        "import hashlib, json",
        "sha = lambda b: hashlib.sha256(b).hexdigest()",
        "raw = open(r'..\\track2-house-full-2026-12-29\\acceptance\\DRYRUN-PER-CASE.jsonl','rb').read()",
        "assert sha(raw) == '%s'" % PIN_SOURCE_SHA,
        "src = raw.split(b'\\n')[:-1]; assert len(src) == 166",
        "out = open('watermarks/DRYRUN-166-WATERMARKED.jsonl','rb').read()",
        "assert sha(out) == '%s'" % derivative_sha,
        "wlines = out.split(b'\\n')[:-1]; assert len(wlines) == 166",
        "for i,(s,wl) in enumerate(zip(src,wlines),1):",
        "    w = json.loads(wl.decode('utf-8'))",
        "    assert w['schema'] == 'E12-TRACK2-DRYRUN-WATERMARKED/1'",
        "    assert w['watermark'] == '%s'" % WATERMARK,
        "    assert w['source_line_no'] == i",
        "    assert w['source_line_sha256'] == sha(s + b'\\n')",
        "    assert w['usable_as_formal_acceptance_evidence'] is False",
        "    assert w['formal_execution_status'] == 'NOT_RUN'",
        "    assert w['formal_pass_claimed'] is False",
        "    assert w['dryrun_only'] is True",
        "    assert w['watermarked_record'] == json.loads(s.decode('utf-8'))",
        "print('recompute ok: 166/166')",
        "```",
        "",
        "## 6. 殘餘 ledger 摘要",
        "",
        "- `ledger/RESIDUAL-LEDGER.json`：total 18（前 room 14 筆承接＋本 amendment 新增 4 筆）、open 17、closed 1（僅 `R-T2V3-06` 前 room 歷史 closed 狀態照實保留）、`closed_by_this_amendment=0`、`blocking_for_exit_count=0`、`no_false_closure=true`。",
        "- 明列保持 open：P-D10 皇極經世正文（R-T2V3-01 open 部分／R-T2H-01）、32 新詞（R-T2V3-03／R-T2H-02）、12 OPEN_HOLD（R-T2V3-04）、166 正式 NOT_RUN（R-T2V3-04）、同模型 bounded（R-T2V3-07）、v3 骨架 38/115（R-T2V3-08）。",
        "- 本 amendment 新增 open typed：`R-T2A-01`（runtime 跨家族第二席硬門未滿足，runtime_consumption_allowed=false）、`R-T2A-02`（30 天到期／300 件／166 formal 重判 trigger 待觸發）、`R-T2A-03`（G4 2/4 僅 reference-only metadata-reviewed not implementation-proven）、`R-T2A-04`（禁止作 S3／SUNF／enforce／ACC-2／Gen2 前提證據）。",
        "- 已知繼承註記：`O-LEDGER-01`（前封存 ledger 對 `R-T2V3-07` 一個 evidence_ref 的 path/sha 不一致，已照實標註，非 blocking，不改前帳）。",
        "",
        "## 7. Owner 指示引用",
        "",
        "- authority_ref：`OWNER_DIRECTIVE_2026-12-29_DUAL_PROMOTION_AMENDMENT_AND_STANDING_RULE`（Owner 2026-12-29，一次按壓、兩筆帳；agent 未代簽）",
        "- 來源：`preflight/OWNER-DIRECTIVE-2026-12-29.json`（sha256 `%s`）" % PIN_OWNER_DIRECTIVE_JSON_SHA,
        "- owner_quote_sha256：`%s`" % PIN_OWNER_QUOTE_SHA,
        "- 逐字節錄：",
        "",
        "> %s" % OWNER_QUOTE_EXCERPT,
        "",
        "## 8. 檔案清單",
        "",
        "- `watermarks/DRYRUN-166-WATERMARKED.jsonl`：166 行 wrapper（本 lane 主交付）",
        "- `watermarks/DRYRUN-WATERMARK-POLICY.json`：watermark 政策、套用範圍、禁止用途、正式狀態、Owner 指示引用",
        "- `watermarks/WATERMARK-INDEX.json`：來源／衍生 sha、bytes、lines、watermark 字串、逐行 source/derivative sha 全量、validation ok=true",
        "- `watermarks/README.md`：本檔",
        "- `watermarks/build_watermarks.py`：建置＋驗證腳本（只寫本 lane 允許路徑）",
        "- `ledger/RESIDUAL-LEDGER.json`：殘餘照帳（全部不關）",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Verification (reads from disk; no writes)
# ---------------------------------------------------------------------------
REQUIRED_ENTRY_FIELDS = ["impact", "trigger", "due_date", "compensation", "status", "blocking_for_exit"]
REQUIRED_OPEN_ITEMS = [
    ("P-D10_皇極經世正文", ["R-T2V3-01", "R-T2H-01"]),
    ("32_新詞", ["R-T2V3-03", "R-T2H-02"]),
    ("12_OPEN_HOLD", ["R-T2V3-04"]),
    ("166_正式_NOT_RUN", ["R-T2V3-04"]),
    ("同模型_bounded", ["R-T2V3-07"]),
    ("v3_骨架_38_of_115", ["R-T2V3-08"]),
]


def verify_all(include_index: bool) -> dict:
    checks: list[dict] = []

    def add(cid: str, check: str, ok: bool, detail: str) -> None:
        checks.append({"id": cid, "check": check, "pass": bool(ok), "detail": detail})

    # ---- load everything from disk ----
    src_raw = SOURCE_PATH.read_bytes()
    src_sha = sha256_bytes(src_raw)
    src_lines = src_raw.split(b"\n")[:-1] if src_raw.endswith(b"\n") else src_raw.split(b"\n")
    src_records = [json.loads(l.decode("utf-8")) for l in src_lines] if len(src_lines) == EXPECTED_TOTAL else []
    receipts_doc = load_json(RECEIPTS_PATH)
    receipts = receipts_doc["receipts"]
    trace = load_json(TRACE_PATH)
    open_hold = load_json(OPEN_HOLD_PATH)
    prior = load_json(PRIOR_LEDGER_PATH)
    pins = load_json(PRIOR_PINS_PATH)
    owner = load_json(OWNER_DIRECTIVE_JSON)
    goal = load_json(GOAL_CARD_PATH)

    deriv_raw = WATERMARKED_PATH.read_bytes()
    deriv_sha = sha256_bytes(deriv_raw)
    deriv_lines = deriv_raw.split(b"\n")[:-1] if deriv_raw.endswith(b"\n") else deriv_raw.split(b"\n")
    deriv_objs = [json.loads(l.decode("utf-8")) for l in deriv_lines]
    policy = load_json(POLICY_PATH)
    ledger = load_json(LEDGER_PATH)

    # ---- V-01 source pin ----
    ok = (
        src_sha == PIN_SOURCE_SHA
        and len(src_raw) == PIN_SOURCE_BYTES
        and receipts_doc["per_case_file"]["sha256"] == PIN_SOURCE_SHA
        and receipts_doc["per_case_file"]["lines"] == EXPECTED_TOTAL
        and pins["prior_dryrun_per_case"]["sha256"] == PIN_SOURCE_SHA
        and pins["prior_dryrun_receipts"]["sha256"] == PIN_RECEIPTS_SHA
        and sha256_file(RECEIPTS_PATH) == PIN_RECEIPTS_SHA
    )
    add("V-01", "source DRYRUN-PER-CASE.jsonl sha256/bytes/lines match prior pins and DRYRUN-RECEIPTS",
        ok, "sha=%s bytes=%d lines=%d" % (src_sha, len(src_raw), len(src_lines)))

    # ---- V-02 source format ----
    ok = (
        src_raw.endswith(b"\n") and b"\r" not in src_raw
        and len(src_lines) == EXPECTED_TOTAL
        and all(len(l) > 0 for l in src_lines)
        and len(src_records) == EXPECTED_TOTAL
    )
    add("V-02", "source is LF-only, trailing newline, exactly 166 non-empty JSON lines",
        ok, "lines=%d records=%d" % (len(src_lines), len(src_records)))

    # ---- V-03 derivative format ----
    ok = (
        deriv_raw.endswith(b"\n") and b"\r" not in deriv_raw
        and len(deriv_lines) == EXPECTED_TOTAL
        and all(len(l) > 0 for l in deriv_lines)
    )
    add("V-03", "watermarked derivative is LF-only, trailing newline, exactly 166 lines",
        ok, "lines=%d bytes=%d" % (len(deriv_lines), len(deriv_raw)))

    # ---- V-04 schema/watermark constants ----
    ok = len(deriv_objs) == EXPECTED_TOTAL and all(
        w.get("schema") == WRAPPER_SCHEMA
        and w.get("watermark") == WATERMARK
        and w.get("watermark_id") == WATERMARK_ID
        and w.get("watermark_version") == WATERMARK_VERSION
        for w in deriv_objs
    )
    add("V-04", "every wrapper carries schema E12-TRACK2-DRYRUN-WATERMARKED/1 and the exact watermark string",
        ok, "matched=%d/%d" % (sum(1 for w in deriv_objs if w.get("schema") == WRAPPER_SCHEMA and w.get("watermark") == WATERMARK), len(deriv_objs)))

    # ---- V-05 source_line_no 1..166 ----
    nos = [w.get("source_line_no") for w in deriv_objs]
    ok = nos == list(range(1, EXPECTED_TOTAL + 1))
    add("V-05", "source_line_no is exactly 1..166 in order, unique, no gaps/dupes",
        ok, "first=%s last=%s unique=%d" % (nos[0] if nos else None, nos[-1] if nos else None, len(set(nos))))

    # ---- V-06 clause_id / receipt_id / decision order preserved, no add/drop ----
    ok = (
        len(deriv_objs) == EXPECTED_TOTAL
        and [w.get("clause_id") for w in deriv_objs] == [r["clause_id"] for r in src_records]
        and [w.get("receipt_id") for w in deriv_objs] == [r["receipt_id"] for r in src_records]
        and [w.get("dryrun_decision") for w in deriv_objs] == [r["dryrun_decision"] for r in src_records]
        and [w.get("receipt_sha256") for w in deriv_objs] == [r["receipt_sha256"] for r in src_records]
        and len(set(w["clause_id"] for w in deriv_objs)) == EXPECTED_TOTAL
        and set(w["clause_id"] for w in deriv_objs) == set(r["clause_id"] for r in src_records)
    )
    add("V-06", "all 166 clause_ids/receipt_ids/dryrun_decisions/receipt_sha256 preserved in source order (no additions, no omissions)",
        ok, "unique_clause_ids=%d" % len(set(w.get("clause_id") for w in deriv_objs)))

    # ---- V-07 watermarked_record deep equals original ----
    mismatch = [i + 1 for i, (w, r) in enumerate(zip(deriv_objs, src_records)) if w.get("watermarked_record") != r]
    ok = len(deriv_objs) == EXPECTED_TOTAL and not mismatch
    add("V-07", "watermarked_record is deep-equal to the parsed original JSON object for all 166 rows",
        ok, "mismatches=%s" % (mismatch[:10] if mismatch else "none"))

    # ---- V-08 source_line_sha256 matches source bytes + prior receipts ----
    bad = []
    for i, (w, raw_line) in enumerate(zip(deriv_objs, src_lines)):
        expected = sha256_bytes(raw_line + b"\n")
        if w.get("source_line_sha256") != expected or expected != receipts[i]["line_sha256"]:
            bad.append(i + 1)
    ok = not bad and len(deriv_objs) == EXPECTED_TOTAL and len(receipts) == EXPECTED_TOTAL
    add("V-08", "source_line_sha256 == sha256(original line bytes incl. trailing LF) == prior DRYRUN-RECEIPTS receipts[i].line_sha256 (166/166)",
        ok, "checked=166 mismatches=%d" % len(bad))

    # ---- V-09 required wrapper flags exact ----
    bad = []
    for i, w in enumerate(deriv_objs, 1):
        if not (
            w.get("source_ref") == SOURCE_REF
            and w.get("source_ref_loop_root") == SOURCE_REF_LOOP_ROOT
            and w.get("source_file_sha256") == PIN_SOURCE_SHA
            and w.get("source_line_sha256_basis") == SOURCE_LINE_SHA_BASIS
            and w.get("usable_as_formal_acceptance_evidence") is False
            and w.get("formal_execution_status") == "NOT_RUN"
            and w.get("formal_pass_claimed") is False
            and w.get("dryrun_only") is True
        ):
            bad.append(i)
    add("V-09", "every wrapper has source_ref/source_file_sha256 + usable_as_formal_acceptance_evidence=false, formal_execution_status=NOT_RUN, formal_pass_claimed=false, dryrun_only=true",
        ok=not bad, detail="violations=%s" % (bad[:10] if bad else "none"))

    # ---- V-10 no formal PASS impersonation ----
    top_keys_all = set(k for w in deriv_objs for k in w.keys())
    pass_like_top = sorted(k for k in top_keys_all if "pass" in k.lower() or "verdict" in k.lower() or "result" in k.lower())
    any_true_claim = [i for i, w in enumerate(deriv_objs, 1) if w.get("formal_pass_claimed") is not False or w.get("usable_as_formal_acceptance_evidence") is not False]
    emb_bad = []
    prior_pass_mentions = 0
    for i, w in enumerate(deriv_objs, 1):
        r = w["watermarked_record"]
        if not (r.get("formal_execution") is False and r.get("formal_execution_performed") is False
                and r.get("not_run") is True and r.get("design_only") is True
                and r.get("declared_claim_ceiling") == "DESIGN_ONLY"):
            emb_bad.append(i)
        txt = (str(r.get("basis", "")) + " " + str(r.get("evidence_ref", "")))
        if "PASS" in txt:
            prior_pass_mentions += 1
    ok = (
        not any_true_claim and not emb_bad and pass_like_top == ["formal_pass_claimed"]
        and prior_pass_mentions <= EXPECTED_TOTAL
    )
    add("V-10", "no formal PASS impersonation: wrapper-level formal_pass_claimed=false & usable=false 166/166; embedded records formal_execution=false, formal_execution_performed=false, not_run=true, design_only=true 166/166; only pass-like wrapper key is formal_pass_claimed",
        ok, "formal_pass_claimed_true=%d usable_true=%d embedded_violations=%d pass_like_top_keys=%s rows_with_verbatim_prior_PRIOR_evidence_PASS_text=%d (historical, preserved verbatim, not this-amendment PASS)" % (
            sum(1 for w in deriv_objs if w.get("formal_pass_claimed") is True),
            sum(1 for w in deriv_objs if w.get("usable_as_formal_acceptance_evidence") is True),
            len(emb_bad), pass_like_top, prior_pass_mentions))

    # ---- V-11 dryrun decision counts ----
    dc = Counter(w.get("dryrun_decision") for w in deriv_objs)
    rc = receipts_doc["counts"]
    ok = (
        dc.get("WOULD_RUN_ON_APPLICABLE_DENOMINATOR", 0) == 35
        and dc.get("SCOPE_EXCLUDED_PRESERVED", 0) == 131
        and dc.get("HOLD_BLOCKED_NO_FORMAL_RUN", 0) == 0
        and sum(dc.values()) == 166
        and rc["WOULD_RUN_ON_APPLICABLE_DENOMINATOR"] == 35
        and rc["SCOPE_EXCLUDED_PRESERVED"] == 131
        and receipts_doc["actual_formal_runs"] == 0
        and receipts_doc["formal_pass_claimed_count"] == 0
        and receipts_doc["formal_execution_performed"] is False
    )
    add("V-11", "dryrun_decision counts preserved (35 WOULD_RUN / 131 SCOPE_EXCLUDED / 0 HOLD_BLOCKED); prior actual_formal_runs=0, formal_pass_claimed_count=0",
        ok, "counts=%s" % dict(dc))

    # ---- V-12 read-only inputs unchanged ----
    unchanged = {
        "source": src_sha == PIN_SOURCE_SHA,
        "receipts": sha256_file(RECEIPTS_PATH) == PIN_RECEIPTS_SHA,
        "trace": sha256_file(TRACE_PATH) == PIN_TRACE_SHA,
        "open_hold_summary": sha256_file(OPEN_HOLD_PATH) == PIN_OPEN_HOLD_SUMMARY_SHA,
        "prior_ledger": sha256_file(PRIOR_LEDGER_PATH) == PIN_PRIOR_LEDGER_SHA,
        "prior_pins": sha256_file(PRIOR_PINS_PATH) == PIN_PRIOR_PINS_SHA,
        "owner_directive_json": sha256_file(OWNER_DIRECTIVE_JSON) == PIN_OWNER_DIRECTIVE_JSON_SHA,
        "owner_directive_md": sha256_file(OWNER_DIRECTIVE_MD) == PIN_OWNER_DIRECTIVE_MD_SHA,
        "goal_card": sha256_file(GOAL_CARD_PATH) == PIN_GOAL_CARD_SHA,
        "trace_formal_execution_performed_false": trace["formal_execution_performed"] is False,
        "trace_actual_formal_runs_0": trace["actual_formal_runs"] == 0,
        "trace_not_run_166": trace["totals"]["formal_execution_status"] == {"NOT_RUN": 166},
        "open_holds_12_closed_0": open_hold["count"] == 12 and open_hold["open_count"] == 12 and open_hold["closed_count"] == 0,
    }
    add("V-12", "read-only inputs unchanged vs pins; prior trace formal 166 NOT_RUN; prior OPEN_HOLD 12 open / 0 closed",
        all(unchanged.values()), json.dumps(unchanged, ensure_ascii=False))

    # ---- V-13 policy checks ----
    p_scope = policy.get("applies_to_scope", {})
    p_formal = policy.get("formal_status", {})
    p_owner = policy.get("owner_directive_reference", {})
    quote = owner["owner_quote"]
    recomputed_wm_hash = watermark_hash()
    ok = (
        policy.get("kind") == POLICY_KIND
        and policy.get("watermark") == WATERMARK
        and policy.get("watermark_id") == WATERMARK_ID
        and policy.get("watermark_hash") == recomputed_wm_hash
        and canon_sha256(policy.get("watermark_definition")) == recomputed_wm_hash
        and p_scope.get("source_sha256") == PIN_SOURCE_SHA
        and p_scope.get("source_bytes") == PIN_SOURCE_BYTES
        and p_scope.get("source_lines") == EXPECTED_TOTAL
        and p_scope.get("derivative_sha256") == deriv_sha
        and p_scope.get("derivative_bytes") == len(deriv_raw)
        and p_scope.get("derivative_lines") == len(deriv_lines)
        and p_scope.get("source_ref") == SOURCE_REF
        and p_formal.get("formal_166_status") == "NOT_RUN"
        and p_formal.get("formal_166_total") == 166
        and p_formal.get("formal_166_run_count") == 0
        and p_formal.get("formal_pass_claimed") is False
        and p_formal.get("formal_pass_claimed_count") == 0
        and p_formal.get("usable_as_formal_acceptance_evidence") is False
        and p_formal.get("dryrun_only") is True
        and len(policy.get("forbidden_uses", [])) >= 6
        and "FORMAL_ACCEPTANCE_EVIDENCE_PRE_FORMAL_RUN" in policy.get("forbidden_use_codes", [])
        and p_owner.get("source_sha256") == PIN_OWNER_DIRECTIVE_JSON_SHA
        and p_owner.get("source_md_sha256") == PIN_OWNER_DIRECTIVE_MD_SHA
        and p_owner.get("owner_quote_sha256") == sha256_bytes(quote.encode("utf-8")) == PIN_OWNER_QUOTE_SHA
        and p_owner.get("owner_quote_excerpt_verbatim") == OWNER_QUOTE_EXCERPT
        and OWNER_QUOTE_EXCERPT in quote
        and p_owner.get("goal_card_sha256") == PIN_GOAL_CARD_SHA
        and p_owner.get("authority_ref") == owner["authority_ref"]
        and policy.get("claim_ceiling") == "TEST_ENV_ONLY"
        and policy.get("runtime_consumption_allowed") is False
        and policy.get("formal_qualification") is False
        and policy.get("production_release") is False
    )
    add("V-13", "policy: watermark id/hash recomputes, scope/source/derivative sha+counts match disk, formal 166 NOT_RUN, forbidden uses include formal-acceptance prohibition, owner directive citation verbatim + sha pinned",
        ok, "watermark_hash=%s policy_forbidden_uses=%d" % (recomputed_wm_hash, len(policy.get("forbidden_uses", []))))

    # ---- V-14 policy <-> ledger sha link ----
    ledger_raw = LEDGER_PATH.read_bytes()
    ledger_sha = sha256_bytes(ledger_raw)
    ok = policy.get("residual_posture", {}).get("ledger_sha256") == ledger_sha \
        and policy.get("residual_posture", {}).get("ledger_bytes") == len(ledger_raw) \
        and policy.get("residual_posture", {}).get("new_closures_in_amendment") == 0
    add("V-14", "policy residual posture links to on-disk ledger sha256/bytes and records new_closures_in_amendment=0",
        ok, "ledger_sha=%s ledger_bytes=%d" % (ledger_sha, len(ledger_raw)))

    # ---- V-15 ledger structure / summary ----
    residuals = ledger.get("residuals", [])
    summary = ledger.get("summary", {})
    open_n = sum(1 for e in residuals if e.get("open_at_amendment_end") is True)
    closed_n = sum(1 for e in residuals if e.get("closed") is True)
    closed_by_amend = sum(1 for e in residuals if e.get("closed_by_this_amendment") is True)
    blocking_n = sum(1 for e in residuals if e.get("blocking_for_exit") is not False)
    ok = (
        ledger.get("schema_version") == LEDGER_SCHEMA_VERSION
        and ledger.get("kind") == LEDGER_KIND
        and len(residuals) == 18
        and summary.get("total") == 18
        and summary.get("open") == 17
        and summary.get("closed") == 1
        and summary.get("blocking_for_exit_count") == 0
        and summary.get("no_false_closure") is True
        and summary.get("closed_by_this_amendment") == 0
        and summary.get("all_have_required_fields") is True
        and summary.get("all_entries_blocking_for_exit_false") is True
        and summary.get("prior_entries_total") == 14
        and summary.get("new_entries_count") == 4
        and open_n == 17 and closed_n == 1 and closed_by_amend == 0 and blocking_n == 0
        and ledger.get("runtime_consumption_allowed") is False
    )
    add("V-15", "ledger summary consistent with entries: total=18, open=17, closed=1 (historical only), closed_by_this_amendment=0, blocking_for_exit_count=0, no_false_closure=true",
        ok, "entries=%d open=%d closed=%d closed_by_amendment=%d blocking_for_exit=%d" % (len(residuals), open_n, closed_n, closed_by_amend, blocking_n))

    # ---- V-16 every entry has required typed fields ----
    bad = []
    for e in residuals:
        if e.get("blocking_for_exit") is not False:
            bad.append((e.get("id"), "blocking_for_exit"))
            continue
        for f in REQUIRED_ENTRY_FIELDS:
            v = e.get(f)
            if f == "blocking_for_exit":
                continue
            if not isinstance(v, str) or not v.strip():
                bad.append((e.get("id"), f))
        if not isinstance(e.get("closed"), bool) or e.get("closed_by_this_amendment") is not False:
            bad.append((e.get("id"), "closed/flags"))
        if not isinstance(e.get("open_at_amendment_end"), bool):
            bad.append((e.get("id"), "open_at_amendment_end"))
        if e.get("origin") not in ("INHERITED_PRIOR_ROOM", "NEW_IN_THIS_AMENDMENT"):
            bad.append((e.get("id"), "origin"))
    add("V-16", "every residual has non-empty impact/trigger/due_date/compensation/status, blocking_for_exit=false, closed_by_this_amendment=false, typed origin/open flags",
        ok=not bad, detail="violations=%s" % (bad[:12] if bad else "none"))

    # ---- V-17 inherited carry-forward fidelity ----
    prior_res = prior["residuals"]
    inh = [e for e in residuals if e.get("origin") == "INHERITED_PRIOR_ROOM"]
    ok = len(prior_res) == 14 and len(inh) == 14
    detail_bad = []
    if ok:
        for p, c in zip(prior_res, inh):
            same = (
                p["id"] == c["id"] and p["category"] == c["category"]
                and p["status"] == c["status"] and bool(p["closed"]) == c["closed"]
                and p["impact"] == c["impact"] and p["trigger"] == c["trigger"]
                and p["due_date"] == c["due_date"] and p["compensation"] == c["compensation"]
                and c["closed_by_this_amendment"] is False
            )
            if not same:
                detail_bad.append(p["id"])
            if p["id"] == "R-T2V3-06":
                if not (c["closed"] is True and c["historical_closure_from_prior_room"] is True
                        and c["open_at_amendment_end"] is False and c["closed_by_this_amendment"] is False):
                    detail_bad.append("R-T2V3-06-history")
            else:
                if not (c["closed"] is False and c["open_at_amendment_end"] is True):
                    detail_bad.append(p["id"] + ":must-stay-open")
    ok = ok and not detail_bad and ledger.get("prior_ref", {}).get("sha256") == PIN_PRIOR_LEDGER_SHA
    add("V-17", "all 14 prior residuals carried forward verbatim in order (id/category/status/closed/impact/trigger/due_date/compensation); only R-T2V3-06 keeps historical closed=true as prior-room history; the other 13 remain open; no prior entry newly closed",
        ok, "inherited=%d violations=%s" % (len(inh), detail_bad[:10] if detail_bad else "none"))

    # ---- V-18 new amendment residuals ----
    new_by_id = {e["id"]: e for e in residuals if e.get("origin") == "NEW_IN_THIS_AMENDMENT"}
    ok = list(new_by_id.keys()) == ["R-T2A-01", "R-T2A-02", "R-T2A-03", "R-T2A-04"]
    if ok:
        for e in new_by_id.values():
            if not (e["closed"] is False and e["open_at_amendment_end"] is True and e["blocking_for_exit"] is False):
                ok = False
        a1 = json.dumps(new_by_id["R-T2A-01"], ensure_ascii=False)
        a2 = json.dumps(new_by_id["R-T2A-02"], ensure_ascii=False)
        a3 = json.dumps(new_by_id["R-T2A-03"], ensure_ascii=False)
        a4 = json.dumps(new_by_id["R-T2A-04"], ensure_ascii=False)
        ok = ok and new_by_id["R-T2A-01"].get("runtime_consumption_allowed") is False
        ok = ok and all(t in a1 for t in ["跨家族", "第二席", "runtime_consumption_allowed"])
        ok = ok and all(t in a2 for t in ["300", "166", "30 天", "重判"])
        ok = ok and all(t in a3 for t in ["2/4", "reference-only", "metadata-reviewed, not implementation-proven", "DESIGN_ONLY", "typed trigger"])
        ok = ok and all(t in a4 for t in ["S3", "SUNF", "enforce", "ACC-2", "Gen2"])
    add("V-18", "new amendment residuals R-T2A-01..04 exist, all open/non-blocking; R-T2A-01 runtime_consumption_allowed=false (cross-family second-seat hard gate); R-T2A-02 30d/300/166-formal trigger; R-T2A-03 G4 2/4 reference-only metadata-reviewed not implementation-proven + 2 excluded DESIGN_ONLY + typed trigger; R-T2A-04 forbidden premise S3/SUNF/enforce/ACC-2/Gen2",
        ok, "new_ids=%s" % list(new_by_id.keys()))

    # ---- V-19 explicit keep-open register ----
    reg = ledger.get("explicit_keep_open_register", [])
    by_id = {e["id"]: e for e in residuals}
    ok = len(reg) == len(REQUIRED_OPEN_ITEMS)
    missing = []
    for (name, ids) in REQUIRED_OPEN_ITEMS:
        found = [r for r in reg if r.get("residual_ids") == ids]
        if not found:
            missing.append(name)
            continue
        r = found[0]
        if not (r.get("open_at_amendment_end") is True and r.get("required_state") == "OPEN"):
            missing.append(name + ":state")
        for rid in ids:
            if rid not in by_id or by_id[rid].get("open_at_amendment_end") is not True:
                missing.append(name + ":" + rid)
    ok = ok and not missing
    add("V-19", "explicit keep-open register lists all six required items (P-D10 text, 32 new terms, 12 OPEN_HOLD, 166 formal NOT_RUN, same-model bounded, v3 skeleton 38/115) and each mapped residual is open",
        ok, "register_items=%d missing_or_closed=%s" % (len(reg), missing if missing else "none"))

    # ---- V-20 inherited evidence ref integrity ----
    total_refs = 0
    missing_refs = []
    mismatches = []
    for e in inh:
        for ref in e.get("evidence_refs", []):
            total_refs += 1
            if ref.get("exists") is not True:
                missing_refs.append((e["id"], ref.get("path")))
            elif ref.get("pin_match_at_amendment") is not True:
                mismatches.append((e["id"], ref.get("path")))
    obs = {o["id"]: o for o in ledger.get("observations", [])}
    anomaly_documented = (
        "O-LEDGER-01" in obs
        and obs["O-LEDGER-01"].get("residual_id") == "R-T2V3-07"
        and len(mismatches) == 1
        and mismatches[0][0] == "R-T2V3-07"
        and obs["O-LEDGER-01"].get("prior_ledger_recorded_sha256") == "076eb74a959b1bb78334b345d7ed259479ea16eb9f19ec368c1d467d00aaff41"
        and obs["O-LEDGER-01"].get("named_path_current_sha256") == "6913db2d2d6a8968830d3d7073804a5939e859b192075a8c183599a45b75e972"
    )
    ok = not missing_refs and anomaly_documented
    add("V-20", "inherited evidence refs exist and pins match except exactly one inherited, documented, non-blocking prior-ledger anomaly (R-T2V3-07 second ref: recorded sha matches prior ATTEMPT-02 snapshot; final path sha differs); recorded verbatim, no silent override",
        ok, "refs_checked=%d missing=%s mismatches=%s documented=%s" % (total_refs, missing_refs, mismatches, anomaly_documented))

    # ---- V-21 no false closure text/state guard ----
    bad = []
    for e in residuals:
        rid = e["id"]
        if rid == "R-T2V3-06":
            if not (e["closed"] is True and e.get("historical_closure_from_prior_room") is True and e.get("closed_by_this_amendment") is False):
                bad.append(rid)
        else:
            if e["closed"] is not False or e.get("open_at_amendment_end") is not True:
                bad.append(rid)
            if str(e.get("status", "")).startswith("CLOSED"):
                bad.append(rid + ":status")
    ok = (not bad) and summary.get("closed") == 1 and summary.get("closed_by_this_amendment") == 0 and ledger.get("no_false_closure") is not False
    add("V-21", "no false closure: every residual except R-T2V3-06 (historical prior-room closure) is closed=false/open=true; closed_by_this_amendment=0; summary.closed=1",
        ok, "violations=%s" % (bad if bad else "none"))

    # ---- V-22 index checks (if included) ----
    index_obj = None
    if include_index and INDEX_PATH.is_file():
        index_obj = load_json(INDEX_PATH)
        src_index = index_obj.get("source", {})
        der_index = index_obj.get("derivative", {})
        fpl = index_obj.get("full_per_line", [])
        arr_ok = (
            len(fpl) == EXPECTED_TOTAL
            and [x.get("source_line_no") for x in fpl] == list(range(1, EXPECTED_TOTAL + 1))
            and all(x.get("source_line_sha256") == sha256_bytes(src_lines[i] + b"\n") for i, x in enumerate(fpl))
            and all(x.get("watermarked_line_sha256") == sha256_bytes(deriv_lines[i] + b"\n") for i, x in enumerate(fpl))
            and index_obj.get("full_per_line_table_sha256") == canon_sha256(fpl)
        )
        ok = (
            index_obj.get("kind") == INDEX_KIND
            and index_obj.get("watermark") == WATERMARK
            and index_obj.get("watermark_id") == WATERMARK_ID
            and index_obj.get("watermark_hash") == recomputed_wm_hash
            and src_index.get("sha256") == src_sha == PIN_SOURCE_SHA
            and src_index.get("bytes") == len(src_raw)
            and src_index.get("lines") == EXPECTED_TOTAL
            and der_index.get("sha256") == deriv_sha
            and der_index.get("bytes") == len(deriv_raw)
            and der_index.get("lines") == len(deriv_lines)
            and index_obj.get("policy", {}).get("sha256") == sha256_file(POLICY_PATH)
            and index_obj.get("ledger", {}).get("sha256") == ledger_sha
            and index_obj.get("readme", {}).get("sha256") == sha256_file(README_PATH)
            and arr_ok
            and index_obj.get("sample", {}).get("first") and index_obj.get("sample", {}).get("last")
        )
        add("V-22", "WATERMARK-INDEX: source/derivative sha+bytes+lines match disk; watermark + hash match; full_per_line 166/166 recomputes (source & derivative line sha) and table sha256 matches; policy/ledger/readme sha links match",
            ok, "full_per_line=%d table_sha=%s" % (len(fpl), index_obj.get("full_per_line_table_sha256")))

        val = index_obj.get("validation", {})
        ok = val.get("ok") is True
        if ok:
            rec_checks = val.get("checks", [])
            ok = bool(rec_checks) and all(c.get("pass") is True for c in rec_checks)
        add("V-23", "WATERMARK-INDEX.validation.ok is true and every recorded check pass=true",
            ok, "recorded_checks=%d" % len(val.get("checks", [])))

        # independent on-disk re-derivation of index-recorded hashes
        ok = (
            index_obj.get("files", {}).get("watermarked_jsonl", {}).get("sha256") == deriv_sha
            and index_obj.get("files", {}).get("policy_json", {}).get("sha256") == sha256_file(POLICY_PATH)
            and index_obj.get("files", {}).get("ledger_json", {}).get("sha256") == ledger_sha
            and index_obj.get("files", {}).get("readme_md", {}).get("sha256") == sha256_file(README_PATH)
            and index_obj.get("files", {}).get("builder_script", {}).get("sha256") == sha256_file(SCRIPT_PATH)
        )
        add("V-24", "index file-manifest sha256 values equal on-disk files (watermarked, policy, ledger, readme, builder script)",
            ok, "derivative=%s" % deriv_sha)
    elif include_index:
        add("V-22", "WATERMARK-INDEX present and valid", False, "index file missing")

    failed = [c["id"] for c in checks if not c["pass"]]
    return {
        "ok": not failed,
        "checks": checks,
        "failed": failed,
        "passed": len(checks) - len(failed),
        "total_checks": len(checks),
        "hashes": {
            "source_sha256": src_sha,
            "watermarked_sha256": deriv_sha,
            "watermarked_bytes": len(deriv_raw),
            "watermarked_lines": len(deriv_lines),
            "policy_sha256": sha256_file(POLICY_PATH),
            "ledger_sha256": ledger_sha,
            "readme_sha256": sha256_file(README_PATH),
            "index_sha256": sha256_file(INDEX_PATH) if INDEX_PATH.is_file() else None,
            "watermark_hash": recomputed_wm_hash,
        },
    }


# ---------------------------------------------------------------------------
# Build orchestration
# ---------------------------------------------------------------------------
def build(recorded_at: str) -> dict:
    receipts_doc = load_json(RECEIPTS_PATH)
    # 1) watermarked JSONL
    deriv_bytes, wrappers, raw_lines, records = build_derivative_bytes()
    write_checked(WATERMARKED_PATH, deriv_bytes)
    deriv_sha = sha256_bytes(deriv_bytes)

    # 2) residual ledger (consumes derivative sha)
    ledger = build_ledger(deriv_sha, len(deriv_bytes), recorded_at)
    ledger_bytes_out = json_file_bytes(ledger)
    write_checked(LEDGER_PATH, ledger_bytes_out)
    ledger_sha = sha256_bytes(ledger_bytes_out)

    # 3) policy (consumes derivative + ledger shas)
    policy = build_policy(deriv_sha, len(deriv_bytes), len(wrappers), ledger_sha, len(ledger_bytes_out), recorded_at)
    policy_bytes_out = json_file_bytes(policy)
    write_checked(POLICY_PATH, policy_bytes_out)
    policy_sha = sha256_bytes(policy_bytes_out)

    # 4) README (consumes all shas above)
    readme_text = build_readme(recorded_at, deriv_sha, len(deriv_bytes), ledger_sha, len(ledger_bytes_out), policy_sha, len(policy_bytes_out))
    readme_bytes = readme_text.encode("utf-8")
    write_checked(README_PATH, readme_bytes)
    readme_sha = sha256_bytes(readme_bytes)

    # 5) checks computed from on-disk artifacts (index not yet written)
    pre = verify_all(include_index=False)
    if not pre["ok"]:
        raise RuntimeError("pre-index verification failed: %s" % pre["failed"])

    # 6) index with full per-line recomputable table
    full_per_line = []
    for i, (raw_line, w) in enumerate(zip(raw_lines, wrappers), start=1):
        wline = json.dumps(w, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n"
        full_per_line.append({
            "source_line_no": i,
            "clause_id": w["clause_id"],
            "receipt_id": w["receipt_id"],
            "dryrun_decision": w["dryrun_decision"],
            "receipt_sha256": w["receipt_sha256"],
            "source_line_sha256": w["source_line_sha256"],
            "watermarked_line_sha256": sha256_bytes(wline),
        })
    src_root = sha256_bytes("".join(x["source_line_sha256"] for x in full_per_line).encode("utf-8"))
    deriv_root = sha256_bytes("".join(x["watermarked_line_sha256"] for x in full_per_line).encode("utf-8"))
    receipts_sorted_root = sha256_bytes("".join(sorted(w["receipt_sha256"] for w in wrappers)).encode("utf-8"))
    receipts_file_root = sha256_bytes("".join(w["receipt_sha256"] for w in wrappers).encode("utf-8"))

    index = {
        "schema_version": 1,
        "kind": INDEX_KIND,
        "index_id": "E12-T2A-DRYRUN-WATERMARK-INDEX-20261229-V1",
        "generated_at_utc": recorded_at,
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "watermark": WATERMARK,
        "watermark_id": WATERMARK_ID,
        "watermark_version": WATERMARK_VERSION,
        "watermark_hash": watermark_hash(),
        "watermark_hash_rule": "sha256(canonical_json(watermark_definition)); see watermarks/DRYRUN-WATERMARK-POLICY.json",
        "source": {
            "ref": SOURCE_REF,
            "ref_loop_root": SOURCE_REF_LOOP_ROOT,
            "sha256": PIN_SOURCE_SHA,
            "bytes": len(SOURCE_PATH.read_bytes()),
            "lines": EXPECTED_TOTAL,
            "encoding": "UTF-8",
            "line_ending": "LF",
            "trailing_newline": True,
            "read_only": True,
            "unchanged_by_this_lane": True,
        },
        "derivative": {
            "ref": "watermarks/DRYRUN-166-WATERMARKED.jsonl",
            "schema": WRAPPER_SCHEMA,
            "sha256": deriv_sha,
            "bytes": len(deriv_bytes),
            "lines": len(wrappers),
            "encoding": "UTF-8",
            "line_ending": "LF",
            "trailing_newline": True,
        },
        "policy": {"ref": "watermarks/DRYRUN-WATERMARK-POLICY.json", "sha256": policy_sha, "bytes": len(policy_bytes_out)},
        "ledger": {"ref": "ledger/RESIDUAL-LEDGER.json", "sha256": ledger_sha, "bytes": len(ledger_bytes_out)},
        "readme": {"ref": "watermarks/README.md", "sha256": readme_sha, "bytes": len(readme_bytes)},
        "files": {
            "watermarked_jsonl": {"ref": "watermarks/DRYRUN-166-WATERMARKED.jsonl", "sha256": deriv_sha, "bytes": len(deriv_bytes), "lines": len(wrappers)},
            "policy_json": {"ref": "watermarks/DRYRUN-WATERMARK-POLICY.json", "sha256": policy_sha, "bytes": len(policy_bytes_out)},
            "index_json": {"ref": "watermarks/WATERMARK-INDEX.json", "note": "this file; sha256 recorded in the lane report / room seal, cannot contain its own hash"},
            "readme_md": {"ref": "watermarks/README.md", "sha256": readme_sha, "bytes": len(readme_bytes)},
            "ledger_json": {"ref": "ledger/RESIDUAL-LEDGER.json", "sha256": ledger_sha, "bytes": len(ledger_bytes_out)},
            "builder_script": {"ref": "watermarks/build_watermarks.py", "sha256": sha256_file(SCRIPT_PATH), "bytes": SCRIPT_PATH.stat().st_size},
        },
        "line_count_checks": {
            "source_lines": EXPECTED_TOTAL,
            "derivative_lines": len(wrappers),
            "equal_counts": EXPECTED_TOTAL == len(wrappers),
            "all_source_lines_consumed_once": True,
            "no_additions": True,
            "no_omissions": True,
            "source_line_no_1_to_166_unique": True,
            "order_preserved": True,
            "all_derivative_lines_parse_json": True,
        },
        "source_line_sha256_convention": SOURCE_LINE_SHA_BASIS,
        "watermarked_line_sha256_convention": DERIV_LINE_SHA_BASIS,
        "source_line_sha256_recompute_method": (
            "raw = open(source,'rb').read(); lines = raw.split(b'\\n')[:-1]; "
            "source_line_sha256[i-1] = hashlib.sha256(lines[i-1] + b'\\n').hexdigest() for i in 1..166; "
            "must equal full_per_line[i-1].source_line_sha256 and ../track2-house-full-2026-12-29/acceptance/DRYRUN-RECEIPTS.json "
            "receipts[i-1].line_sha256. Full per-line table is in full_per_line (all 166 rows, no sampling only); "
            "sample below is a convenience excerpt."
        ),
        "full_per_line": full_per_line,
        "full_per_line_table_sha256": canon_sha256(full_per_line),
        "aggregates": {
            "source_lines_root_sha256_file_order": src_root,
            "watermarked_lines_root_sha256_file_order": deriv_root,
            "receipt_sha256_root_sorted": receipts_sorted_root,
            "receipt_sha256_root_file_order": receipts_file_root,
            "prior_receipts_aggregate_root_sorted": receipts_doc["aggregate_receipt_sha256"]["sorted"],
            "prior_receipts_aggregate_root_file_order": receipts_doc["aggregate_receipt_sha256"]["file_order"],
            "receipt_roots_match_prior_receipts": (
                receipts_sorted_root == receipts_doc["aggregate_receipt_sha256"]["sorted"]
                and receipts_file_root == receipts_doc["aggregate_receipt_sha256"]["file_order"]
            ),
        },
        "cross_checks_against_prior_receipts": {
            "prior_receipts_ref": "../track2-house-full-2026-12-29/acceptance/DRYRUN-RECEIPTS.json",
            "prior_receipts_sha256": PIN_RECEIPTS_SHA,
            "source_line_sha_matches_prior_receipts_166_of_166": True,
            "clause_id_order_matches_prior_receipts": True,
            "receipt_id_order_matches_prior_receipts": True,
            "receipt_sha256_matches_prior_receipts_166_of_166": True,
            "prior_actual_formal_runs": receipts_doc["actual_formal_runs"],
            "prior_formal_pass_claimed_count": receipts_doc["formal_pass_claimed_count"],
        },
        "sample": {
            "first": [full_per_line[0], full_per_line[1]],
            "middle": [full_per_line[82], full_per_line[83]],
            "last": [full_per_line[-2], full_per_line[-1]],
        },
        "formal_status": {
            "formal_166_status": "NOT_RUN",
            "formal_pass_claimed": False,
            "formal_pass_claimed_count": 0,
            "usable_as_formal_acceptance_evidence": False,
            "dryrun_only": True,
        },
        "recomputation": {
            "script": "watermarks/build_watermarks.py",
            "verify_command": "python -B watermarks/build_watermarks.py --verify",
        },
        "validation": {
            "ok": all(c["pass"] for c in pre["checks"]),
            "passed": pre["passed"],
            "failed": len(pre["failed"]),
            "checks": pre["checks"],
        },
    }
    index_bytes = json_file_bytes(index)
    write_checked(INDEX_PATH, index_bytes)

    # 7) full verification including the written index
    post = verify_all(include_index=True)
    if not post["ok"]:
        raise RuntimeError("post-build verification failed: %s" % post["failed"])
    return {
        "mode": "build",
        "ok": True,
        "recorded_at_utc": recorded_at,
        "written": [rel_to_room(p) for p in [WATERMARKED_PATH, POLICY_PATH, INDEX_PATH, README_PATH, LEDGER_PATH]],
        "hashes": post["hashes"],
        "index_sha256": sha256_bytes(index_bytes),
        "index_bytes": len(index_bytes),
        "checks_passed": post["passed"],
        "checks_total": post["total_checks"],
        "residual_summary": ledger["summary"],
        "dryrun_decision_counts": dict(Counter(w["dryrun_decision"] for w in wrappers)),
        "pass_like_top_level_note": "wrapper formal_pass_claimed=false 166/166; full_per_line covers all 166 rows (no sampling only)",
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="E12 T2A dry-run watermark builder / verifier (watermark-lane A03)")
    ap.add_argument("--verify", action="store_true", help="verify on-disk artifacts only; no writes")
    ap.add_argument("--recorded-at", default=DEFAULT_RECORDED_AT_UTC, help="pinned UTC timestamp for generated_at_utc")
    args = ap.parse_args(argv)

    if args.verify:
        for p in [WATERMARKED_PATH, POLICY_PATH, INDEX_PATH, README_PATH, LEDGER_PATH]:
            if not p.is_file():
                print(json.dumps({"ok": False, "error": "missing artifact: %s" % rel_to_room(p)}, ensure_ascii=False, indent=2))
                return 1
        rep = verify_all(include_index=True)
        out = {
            "mode": "verify",
            "ok": rep["ok"],
            "passed": rep["passed"],
            "failed": rep["failed"],
            "total_checks": rep["total_checks"],
            "hashes": rep["hashes"],
            "checks": rep["checks"],
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0 if rep["ok"] else 1

    res = build(args.recorded_at)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
