#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ticket57 Card18 writeback builder (stdlib only, deterministic).

Read-only on BOARD and on this ticket's evidence; the only files written are
the five artefacts inside <ticket>/card18/ next to this script:

  CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json / .md
  WATCHER-TRIGGER-EVENTS.json / .md
  DETERMINISTIC-CHECK-RECEIPT.json

No external program is launched, no BOARD harness module is imported or
called, no clock is read. Every timestamp written is derived from BOARD input
bytes so that the same inputs always produce byte-identical outputs.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths (read-only truth sources + the single writable directory)
# ---------------------------------------------------------------------------
SWNF_ROOT = Path(r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\SWNF_Workspace")
TICKET = SWNF_ROOT / "E12-ROUND2-TICKET57-2026-12-29"
OUT_DIR = TICKET / "card18"
BOARD = SWNF_ROOT / "BOARD-STANDING-AUTH-2026-12-29"
CARD5 = SWNF_ROOT / "CARD5-GUARDRAIL-BINDING-2026-12-29"

BUILDER_PATH = OUT_DIR / "build_card18_writeback.py"
WB_JSON = OUT_DIR / "CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json"
WB_MD = OUT_DIR / "CARD18-NINE-GATE-EVIDENCE-WRITEBACK.md"
WJ_JSON = OUT_DIR / "WATCHER-TRIGGER-EVENTS.json"
WJ_MD = OUT_DIR / "WATCHER-TRIGGER-EVENTS.md"
RC_JSON = OUT_DIR / "DETERMINISTIC-CHECK-RECEIPT.json"

SCHEMA_WB = "TICKET57-CARD18-NINE-GATE-EVIDENCE-WRITEBACK/1"
SCHEMA_WJ = "TICKET57-CARD18-WATCHER-TRIGGER-EVENTS/1"
SCHEMA_RC = "TICKET57-CARD18-DETERMINISTIC-CHECK-RECEIPT/1"

CLAIM_CEILING = "TEST_ENV_ONLY"
DECLARED_CLAIM_CEILING = "DESIGN_ONLY"

# ---------------------------------------------------------------------------
# Pinned BOARD truth (sha256 recomputed at run time and compared)
# ---------------------------------------------------------------------------
BOARD_PRIMARY_PINS = [
    ("gates/CARD18-PROPOSAL-PACK-CURRENT.json",
     "6578472c87192161952e713c231efa55e2bda509f9b9c89c76c864b374e36603"),
    ("gates/CARD18-GATE-CRITERIA-DRAFT-9.json",
     "7896da7f2ac79a1a147562c3a2dc4dfd7256e7b0fe2b3c88a2368e310af4bc1e"),
    ("gates/CARD18-GATE-CRITERIA-DRAFT-9.md",
     "a4f2674bf12b54760a00ee333c9ada2e57c54b51ad32ea413dda99351edaf3ac"),
    ("gates/CARD18-GATE-CRITERIA-DRAFT-9.tsv",
     "138b374ee22fbf2efea6e5c96133575bf9f794f0c6115c10f56b800897b99127"),
    ("gates/ASSEMBLY-EVIDENCE-CONTRACT.json",
     "9153949a78897ea4a0df91da6a25ebbbabd32aa01a0977cf426e3847ef73ef27"),
    ("definition/CLAIM-WORDING-FREEZE.json",
     "f43fabd0b578625187634813a13b34534dc9b667f03b8fb525c91fc96a09ccb6"),
    ("ledger/CARD18-SUNF-ASSEMBLY-PROPOSAL-STANDING-AUTHORIZATION.json",
     "54355dbde4bbd5d8e0e52a466ae3dab4ed3f10397f8d5dd24be5184b4ccecec3"),
    ("state/card18-trigger-baseline.json",
     "7cfdfff1de77e18be1985bee2771fcc28afaf26d1a2478a03de720d92dae3bce"),
    ("harness/card18_proposal.py",
     "5dd0fd452a66c202d30f94f407846b7ee9ad5a7062ce748fff975f7a26fb807b"),
]
BOARD_PINNED_EXTRA = [
    ("state/card18-proposal-state.json",
     "77c29fd4ee971c031e47e8194d3809f3f5d4a429f99b66a8089c08550f94249e"),
]
# Live files: their sha256 drifts whenever the BOARD watcher wakes up, so they
# are recorded but never equality-pinned.
BOARD_LIVE_SOURCES = [
    "monitoring/MONITOR-REGISTRY.json",
    "monitoring/heartbeats/W-CARD18-PROPOSAL-DAILY.latest.json",
    "monitoring/heartbeats/W-CARD18-PROPOSAL-DAILY.jsonl",
]
CARD5_REF_SOURCES = [
    "harness/watcher_runner.py",
    "monitoring/scheduled-wrappers/run-W-CARD18-PROPOSAL-DAILY.ps1",
]
CARD5_LIVE_SOURCES = [
    "monitoring/heartbeats/W-CARD18-PROPOSAL-DAILY.latest.json",
    "monitoring/heartbeats/W-CARD18-PROPOSAL-DAILY.jsonl",
]

PINNED_BASELINE_KEYS = [
    "ambp_docs", "card5_effective_state", "card5_full_enforce_enabled",
    "deferral", "formal_166_state", "g4", "label_state", "open_holds",
    "owner_dual_decision", "request_package", "review_seal_mismatch",
    "soak_scaffold", "track3_consumer_manifest",
]
PINNED_GATE_IDS = [
    "G18-01", "G18-02", "G18-03", "G18-04", "G18-05",
    "G18-06", "G18-07", "G18-08", "G18-09",
]
PINNED_POLICY_TRIGGER_IDS = [
    "T18-DUAL-30D", "T18-G4", "T18-166", "T18-AMBP", "T18-DEFERRAL-EXPIRY",
    "T18-FULL-ENFORCE", "T18-LABEL-STATE", "T18-OWNER-DUAL-DECISION",
    "T18-TRACK3-CONSUMER-OR-MANIFEST", "T18-SOAK-OR-SCAFFOLD",
    "T18-REVIEW-OR-SEAL-MISMATCH",
]

# Keys that must never carry the value true in any JSON produced here.
FORBIDDEN_TRUE_KEYS = [
    "all_gates_met", "all_met", "formal_qualification", "production_release",
    "public_release", "release_eligible", "formal_execution",
    "qualification_claimed", "assembly_authorized_now",
    "sunf_vnmce_claim_authorized_now", "a0_a4_run", "b0_b4_run",
    "performance_claim", "net_benefit_claim", "success_rate_claim",
    "runtime_consumption_allowed", "implementation_proven",
]

# Source-scan tokens are assembled from fragments so that this script never
# contains the literal tokens it is required to avoid.
SCAN_SUBSTRINGS = ["sub" + "process", "os" + "." + "system", "ex" + "ec(", "ev" + "al("]
SCAN_IMPORTS = [
    "sqlite3", "http", "socket", "flask", "fastapi", "sub" + "process",
    "langchain", "graphrag", "temporal",
]

DIGEST_SCOPE = {
    "algorithm": "sha256",
    "input": "utf-8 bytes of canonical JSON of this document with the 'digest' key removed",
    "canonical_json": "json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'))",
    "format": "sha256:<64 lowercase hex>",
    "recompute_recipe": "load JSON -> drop key 'digest' -> canonical JSON -> sha256 hex -> prefix with 'sha256:'",
}


# ---------------------------------------------------------------------------
# Deterministic helpers
# ---------------------------------------------------------------------------
def canonical(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path):
    p = Path(path)
    if not p.is_file():
        return None
    return sha256_bytes(p.read_bytes())


def sha256_json(obj) -> str:
    return "sha256:" + sha256_text(canonical(obj))


def read_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def read_text(path: Path) -> str:
    return Path(path).read_text(encoding="utf-8-sig")


def dump_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def write_text_lf(path: Path, text: str) -> None:
    Path(path).write_bytes(text.encode("utf-8"))


def attach_digest(body: dict) -> dict:
    out = dict(body)
    out.pop("digest", None)
    out["digest"] = sha256_json(out)
    return out


def recompute_digest(doc: dict):
    claimed = doc.get("digest")
    body = {k: v for k, v in doc.items() if k != "digest"}
    calc = sha256_json(body)
    return claimed, calc, bool(claimed == calc)


def get_path(obj, dotted: str):
    cur = obj
    for part in dotted.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur


def md_cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def inside(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Read BOARD truth
# ---------------------------------------------------------------------------
board = {}
for rel, _pin in BOARD_PRIMARY_PINS + BOARD_PINNED_EXTRA:
    if rel.endswith(".json"):
        board[rel] = read_json(BOARD / rel)
board["MONITOR-REGISTRY.json"] = read_json(BOARD / "monitoring/MONITOR-REGISTRY.json")

PACK = board["gates/CARD18-PROPOSAL-PACK-CURRENT.json"]
DRAFT = board["gates/CARD18-GATE-CRITERIA-DRAFT-9.json"]
CONTRACT = board["gates/ASSEMBLY-EVIDENCE-CONTRACT.json"]
CLAIM_FREEZE = board["definition/CLAIM-WORDING-FREEZE.json"]
LEDGER = board["ledger/CARD18-SUNF-ASSEMBLY-PROPOSAL-STANDING-AUTHORIZATION.json"]
BASELINE = board["state/card18-trigger-baseline.json"]
PROPOSAL_STATE = board["state/card18-proposal-state.json"]
MONITOR_REGISTRY = board["MONITOR-REGISTRY.json"]
HARNESS_SRC = read_text(BOARD / "harness/card18_proposal.py")

HB_PATH = BOARD / "monitoring/heartbeats/W-CARD18-PROPOSAL-DAILY.latest.json"
BOARD_HB = read_json(HB_PATH)

GE = PACK["gate_evaluation"]
PACK_GATES = GE["gates"]
BOARD_GATE_BY_ID = {g["gate_id"]: g for g in PACK_GATES}

# Deterministic time anchor: BOARD's own compile stamp of the pack we cite.
ANCHOR_UTC = PACK["compiled_at_utc"]
ANCHOR_NOTE = (
    "deterministic anchor = BOARD CARD18-PROPOSAL-PACK-CURRENT.json compiled_at_utc "
    "(the JSON document this writeback is keyed to). The builder never reads the "
    "wall clock, so reruns on identical inputs are byte-identical."
)


# ---------------------------------------------------------------------------
# Section 1: nine-gate evidence writeback
# ---------------------------------------------------------------------------
EV_COLUMN_SHAPE = {
    "purpose": "Shape of the evidence column that a ticket may fill for this gate; it never edits BOARD bytes and never edits the gate definition.",
    "writable_fields": {
        "new_evidence_refs": "list[str] - ticket-relative POSIX paths of this ticket's evidence that exist on disk at build time",
        "new_blockers": "list[str] - BOARD's existing blockers for this gate, every still-valid one retained; nothing removed unless evidence actually clears it",
        "notes": "str - plain-language statement of what evidence was added and why the threshold is still not reached",
    },
    "derived_honesty_fields": {
        "writeback_change": "one of UNCHANGED | EVIDENCE_ADDED_STATUS_UNCHANGED | PARTIAL_UPGRADE_STILL_NOT_MET, derived mechanically from which refs exist",
        "writeback_status": "always identical to board_status_origin; this writeback never claims a MET status",
        "writeback_met": "always false",
    },
    "pending_policy": "refs not yet on disk go to pending_evidence_refs only and are never mixed into new_evidence_refs",
    "claim_discipline": "evidence column update != nine gates ready != assembly authorization",
}

GATE_CONFIG = {
    "G18-01": {
        "candidate_refs": [],
        "upgrade_refs": [],
        "base_note": (
            "BOARD 現況：S3-GRID-v2 20/20 資料列已分類、s3_readiness_pass=true，但 "
            "s3_assembly_executed=false、s3_actual_assembly_pass=false"
            "（s3_assembly_status=NOT_RUN_TRUE_GATE_CG19_OWNER_AUTHORIZATION）。"
            "本票新增了什麼：無——本票未執行 S3 實際組裝，也未提供 Track1/Track2/Track3 對帳新證據"
            "（本票宣稱上限 TEST_ENV_ONLY／declared DESIGN_ONLY，依 GOAL 不組裝 SUNF、不啟用 enforce）。"
            "為何門檻仍未達：readiness PASS 不等於 assembly PASS；BOARD 門檻要求 S3 實際組裝收據"
            "（s3_assembly_executed=true 且 s3_actual_assembly_pass=true）才算通過。"
            "故 blocker S3_ACTUAL_ASSEMBLY_NOT_EXECUTED_OR_NOT_PASS 全數保留，writeback_status 沿用 BOARD 現況，writeback_met=false。"
        ),
    },
    "G18-02": {
        "candidate_refs": [
            "g4/G4-CRITERIA-FREEZE.json",
            "g4/G4-EVIDENCE-PACKAGE.json",
            "g4/G4-DISPOSITION-V5.json",
            "g4/G4-SECOND-SEAT-REVIEW.json",
        ],
        "upgrade_refs": [],
        "base_note": (
            "BOARD 現況：G4 分母 4、mechanisms_total=4、owner_acceptance=PENDING_OWNER、"
            "all_dual_promotion_allowed_any=false，blocker G4_OWNER_COUNTERSIGN_PENDING。"
            "本票新增了什麼：(1) g4/G4-CRITERIA-FREEZE.json 強錨判準凍結（先於搜尋落盤）；"
            "(2) g4/G4-EVIDENCE-PACKAGE.json 只重評 permit_interception 與 effect_reconciliation 兩機制"
            "（逐主張原件定位／逐字引文／版本雜湊／推導活動），另兩件 delegation_decay、evolution_eligibility "
            "為 reference-only 不重判、不轉引為 implementation-proven；"
            "(3) g4/G4-DISPOSITION-V5.json 票內處置：兩機制皆維持 DESIGN_ONLY，記帳仍 2/4、分母 4 不縮、"
            "all_met=false、implementation_proven_count=0、runtime_consumption_allowed=false，無排除式全綠；"
            "(4) g4/G4-SECOND-SEAT-REVIEW.json：round1 駁回並列 8 個 blocking，round2 接受"
            "「下修為 DESIGN_ONLY」的處置（blocking_count=0、verdict_raw=ACCEPT_FINAL_DOWNGRADED_DISPOSITION；"
            "同模型 bounded、非跨家族獨立）。"
            "為何門檻仍未達：BOARD 門檻要求 G4 四機制 4/4 逐一取得強錨處置且 owner_acceptance 不再是 PENDING_OWNER；"
            "本票只重評兩件且兩件都沒有合格強錨，另外兩件 reference-only 不得算 implementation proof；"
            "票內 V5 未被 BOARD 採用（BOARD bytes 唯讀未改，BOARD 監看的是 Track2 目錄 G4-DISPOSITION-V4.json），"
            "Owner countersign 仍 PENDING_OWNER。故 blocker 保留、writeback_status 不宣稱 MET、writeback_met=false。"
        ),
    },
    "G18-03": {
        "candidate_refs": [
            "acceptance/run_formal_166.py",
            "acceptance/FORMAL-166-SUMMARY.json",
            "acceptance/FORMAL-166-TRACEABILITY.tsv",
            "acceptance/OPEN-HOLD-DISPOSITIONS-V2.json",
            "acceptance/DRYRUN-WATERMARK-SEPARATION.json",
        ],
        "upgrade_refs": [
            "acceptance/FORMAL-166-SUMMARY.json",
            "acceptance/FORMAL-166-TRACEABILITY.tsv",
        ],
        "base_note": (
            "BOARD 現況仍為 NOT_MET_DRYRUN_ONLY_12_HOLDS_OPEN：formal_receipts_file=null、"
            "formal_receipt_count=0、open_holds=12、closed_holds=0、owner_typed_carry_approved=false、"
            "分母凍結 166（applicable 35／not_in_scope 131）不變；DRYRUN-RECEIPTS.json 與 "
            "DRYRUN-166-WATERMARKED.jsonl 只是 dry-run 浮水印，不得引為正式驗收。"
            "本票新增了什麼：acceptance/run_formal_166.py 正式 166 逐件判定 harness（35 件先前適用條文做本地確定性"
            "檢查並留原始收據；131 件範圍外逐條列 HOLD 或 NOT_RUN，範圍外不計 PASS、無一件移出 166 分母；"
            "每列與舊 dry-run 浮水印分帳），以及其預定輸出 acceptance/FORMAL-166-SUMMARY.json、"
            "acceptance/FORMAL-166-TRACEABILITY.tsv、12 個 OPEN_HOLD 逐條處置 acceptance/OPEN-HOLD-DISPOSITIONS-V2.json、"
            "乾跑分帳 acceptance/DRYRUN-WATERMARK-SEPARATION.json（builder 執行時尚未落盤者只列 pending_evidence_refs，"
            "不計入 new_evidence_refs）。"
            "為何門檻仍未達：BOARD 門檻要求 (1) 166 件正式執行收據齊備且 all_passed=true（BOARD 監看清單路徑目前皆為 "
            "null／不存在），(2) 12 個 OPEN_HOLD 全部有 Owner 處置（closed）或 Owner 核准的 typed carry"
            "（含 trigger 與 deadline；目前 closed=0、owner_typed_carry_approved=false，OH-05 權利清冊／版本凍結仍是 Owner 門），"
            "(3) 適用分母 35／範圍外 131 不得縮動；且 Owner 接受仍為 PENDING_OWNER，"
            "本票票內 HOLD 處置草案未經 Owner 核准，BOARD 也未接受任何替代證據。"
            "故即使在票內正式跑完 166，兩個 blocker（正式收據未齊、HOLD 未處置）全數保留，"
            "writeback_status 沿用 BOARD 現況、不得宣稱 MET，writeback_met=false。"
        ),
    },
    "G18-04": {
        "candidate_refs": [],
        "upgrade_refs": [],
        "base_note": (
            "BOARD 現況：ambp_docs 為空（AMBP-2 未定版、AMBP-3 未發行／未驗收），blockers "
            "AMBP_2_NOT_ISSUED、AMBP_3_NOT_ISSUED_OR_NOT_ACCEPTED、AMBP_2_3_ASSEMBLY_EVIDENCE_RECEIPTS_ABSENT。"
            "本票新增了什麼：無——依本票 GOAL 明確不重編雙 AMBP、不重產 v3，也未產生 BOARD contract 指定的 "
            "assembly-evidence/AMBP-2-FINAL.json 與 assembly-evidence/AMBP-3-ACCEPTANCE.json。"
            "為何門檻仍未達：骨架新供件批次（skeleton/）不是 AMBP-2／AMBP-3 世代文件，不能替代；"
            "未定版、未驗收、無逐條款執行收據，門檻三條件全未達。blockers 全數保留、writeback_met=false。"
        ),
    },
    "G18-05": {
        "candidate_refs": [],
        "upgrade_refs": [],
        "base_note": (
            "BOARD 現況：external_consumer_events=0、external_consumer_status=NOBODY_USING_BASELINE_YET，"
            "blockers TRACK3_EXTERNAL_CONSUMER_EVENTS_ZERO、TRACK3_CONSUMER_CLOSED_LOOP_RECEIPT_ABSENT。"
            "本票新增了什麼：無——本票沒有外部消費者實跑、沒有工作單派工、沒有 citation gate 結果、"
            "沒有帶分母的漂移計數、沒有讀回收據，也沒有『消費→缺陷→RCA→修補→回歸』閉環。"
            "本票 skeleton/ 的新 additive 供件批次（ADD5-ROUND2-24，24 件）與骨架多樣性／突變／洗牌／五欄對位／"
            "能力問題報告屬供給側（Track2 house 供件），不是外部消費事件，故不列為本門新證據，"
            "另列於 ticket_evidence_not_mapped_to_gate_thresholds；有供件不等於有人消費。"
            "為何門檻仍未達：BOARD 要求 external_consumer_events>0 且 assembly-evidence/TRACK3-CONSUMER-CLOSED-LOOP.json "
            "具實際外部執行收據；NOBODY_USING_BASELINE_YET 不算閉環。blockers 全數保留、writeback_met=false。"
        ),
    },
    "G18-06": {
        "candidate_refs": [],
        "upgrade_refs": [],
        "base_note": (
            "BOARD 現況：label_state=REFERENCE_QUALIFIED_ACTIVE、expires_at_utc=2027-01-28T08:54:44.549663Z"
            "（BOARD pack 內較舊快照記的是 2027-01-28T08:32:07.117574Z，以現行 state baseline 為準）、"
            "expired_at_as_of=false、runtime_consumption_allowed=false，blocker DUAL_PROMOTION_30D_REJUDGE_RECEIPT_PENDING。"
            "本票新增了什麼：無——30 天重判期未到（到期日 2027-01-28），本票未跑重判、未雙升格 runtime、"
            "未變更 label state，也未產生 assembly-evidence/DUAL-PROMOTION-30D-REJUDGE.json。"
            "為何門檻仍未達：門檻要求 Owner 明確接受／執行雙升格後起算 30 天並在到期或觸發時重判，"
            "重判收據需 passed=true、fingerprint_matches=true、blocking_count=0；本票 G4 重評結果（兩機制維持 "
            "DESIGN_ONLY、2/4）不能被引用為雙升格前提，標籤三件套（qualified-reference＋TEST_ENV_ONLY＋non-runtime）"
            "為非 runtime。blocker 保留、writeback_met=false。"
        ),
    },
    "G18-07": {
        "candidate_refs": [],
        "upgrade_refs": [],
        "base_note": (
            "BOARD 現況：conditions_frozen=true、coverage_complete_sources=true，但 "
            "scaffold_state_receipt_present=false、removal_triggered_now=null、maintenance_mode=null、"
            "sunf_initial_implementation_run=false，blocker SCAFFOLD_REMOVAL_STATE_RECEIPT_ABSENT_OR_INVALID。"
            "本票新增了什麼：無（就本門門檻而言）——本票未產生 BOARD contract 指定的 "
            "assembly-evidence/SCAFFOLD-REMOVAL-STATE.json，未觸發鷹架拆除，也未執行 SUNF 初始實作。"
            "本票 skeleton/ 新供件批次覆蓋 11/12 格、C11（P-D10）零新供件（見 skeleton/CAPABILITY-QUESTION-REPORT.json "
            "與 skeleton/NEW-ADDITIVE-SUPPLY-MANIFEST.json），但這與 BOARD 門檻所述『11+1 coverage』是否同一口徑"
            "未經 BOARD 認定（UNVERIFIED），故不引用為拆除條件證據，也不宣稱骨架多樣性等於語意品質。"
            "為何門檻仍未達：缺可機檢的拆除狀態收據、SUNF 初始實作未跑、拆除未觸發。blocker 保留、writeback_met=false。"
        ),
    },
    "G18-08": {
        "candidate_refs": [],
        "upgrade_refs": [],
        "base_note": (
            "BOARD 現況：五件 PAVE／IOEL／CAME／SPFR／LAFE 的 accepted 全為 false，五個 blocker 全在。"
            "本票新增了什麼：無——本票未產生任何逐件驗收收據（BOARD contract 指定的 "
            "assembly-evidence/component-acceptance/{PAVE,IOEL,CAME,SPFR,LAFE}.json 皆不存在）。"
            "為何門檻仍未達：門檻要求五件各自獨立達到自己的驗收口徑並附實際收據，不得以彙總平均、"
            "也不得以某一元件過關代替另一元件；本票的 G4 重評、正式 166 harness、骨架供件批次都不是元件驗收收據。"
            "五個 blocker 全數保留、writeback_met=false。"
        ),
    },
    "G18-09": {
        "candidate_refs": [
            "second-seat/FINAL-VERDICT.json",
            "seal/SEAL-RECEIPT.json",
        ],
        "upgrade_refs": [],
        "base_note": (
            "BOARD 現況：final_subject_digest=null、assembly-evidence/ 最終組裝證據包不存在，"
            "claim_wording_manifest_sha256 已釘為 f43fabd0b578625187634813a13b34534dc9b667f03b8fb525c91fc96a09ccb6"
            "（與 BOARD definition/CLAIM-WORDING-FREEZE.json 檔 sha256 相符）；BOARD 於本門 current_observed.note 明定："
            "『本票自身的 second-seat review 與 seal 不是最終組裝證據包的替代品』。"
            "本票新增了什麼：second-seat/FINAL-VERDICT.json 與 seal/SEAL-RECEIPT.json 屬票內製程證據"
            "（審的是本票交付物，不是 assembly-evidence/SUBJECT.json 所指的最終組裝主體），"
            "且 builder 執行時若尚未落盤只列 pending_evidence_refs、不計入 new_evidence_refs。"
            "為何門檻仍未達：gates/ASSEMBLY-EVIDENCE-CONTRACT.json 要求 designated root assembly-evidence/ 下的 "
            "SUBJECT.json（含 subject_digest）、SECOND-SEAT-REVIEW.json（PASS/ACCEPT、blocking_count=0、"
            "reviewed_subject_digest 綁 SUBJECT）、SEAL-READBACK.json（readback_ok=true 且綁 subject_digest）、"
            "RESTORE-DRILL.json（restore_ok=true 且綁 subject_digest）、CLAIM-WORDING-CHECK.json（ok=true、"
            "forbidden_hits=[]）；這些都不存在，票內 second-seat／seal 依 contract 明文不能替代。"
            "五個 FINAL_* blocker 全數保留、writeback_status 沿用 BOARD 現況、writeback_met=false。"
        ),
    },
}

TICKET_SUPPLY_EVIDENCE = [
    ("skeleton/SKELETON-DIVERSITY-REPORT-V2.json",
     "骨架多樣性報告（新批次 24 件、add5 最常見骨架佔比低於 38/115、Shannon／effective_n；明載骨架多樣性不證明語意品質）"),
    ("skeleton/NEW-ADDITIVE-SUPPLY-MANIFEST.json",
     "新 additive 供件批次 ADD5-ROUND2-24（24 件、只增不改 v3、覆蓋 11 格、C11 零新供件）"),
    ("skeleton/MUTATION-REPORT.json",
     "新批次突變測試（960/960 全殺）"),
    ("skeleton/SHUFFLE-REPORT.json",
     "新批次洗牌測試（96/96 全拒）"),
    ("skeleton/FIVE-COLUMN-MAPPING-VALIDATION.json",
     "五欄語意對位驗證（24/24 有效、NO_MAPPING=0）"),
    ("skeleton/CAPABILITY-QUESTION-REPORT.json",
     "能力問題報告（12 格中 11 格有有效新供件、C11 零覆蓋；明載不等於能力合格或語意品質證明）"),
]


def formal_summary_sentence() -> str:
    """Read-only recap of the ticket's own formal 166 summary, if already on disk."""
    p = TICKET / "acceptance/FORMAL-166-SUMMARY.json"
    if not p.is_file():
        return "acceptance/FORMAL-166-SUMMARY.json 目前尚未落盤（本票正式 166 執行收據列 pending_evidence_refs）。"
    try:
        d = read_json(p)
    except Exception:
        return "acceptance/FORMAL-166-SUMMARY.json 存在但無法解析，未引用其數字。"
    rc = d.get("result_counts") or {}
    return (
        "acceptance/FORMAL-166-SUMMARY.json（本次寫回時已落盤）票內結果：PASS %s／FAIL %s／HOLD %s／NOT_RUN %s"
        "（合計 %s、dryrun_reused=%s、open_holds_total=%s、open_holds_closed=%s、"
        "open_holds_typed_triggers_recorded=%s、owner_acceptance=%s）；"
        "這是本票票內正式執行，不是 BOARD 監看路徑（Track2 house acceptance）的正式收據，也未經 Owner 接受，"
        "不得當 BOARD 已驗收或 HOLD 已關。"
    ) % (
        rc.get("PASS"), rc.get("FAIL"), rc.get("HOLD"), rc.get("NOT_RUN"),
        d.get("total"), d.get("dryrun_reused"), d.get("open_holds_total"),
        d.get("open_holds_closed"), d.get("open_holds_typed_triggers_recorded"),
        d.get("owner_acceptance"),
    )


def build_gates(wb_now: dict) -> list:
    rows = []
    for gid in PINNED_GATE_IDS:
        bg = BOARD_GATE_BY_ID[gid]
        cfg = GATE_CONFIG[gid]
        new_refs, pending_refs = [], []
        for rel in cfg["candidate_refs"]:
            if (TICKET / rel).is_file():
                new_refs.append(rel)
            else:
                pending_refs.append(rel)
        new_refs = sorted(new_refs)
        pending_refs = sorted(pending_refs)
        board_blockers = list(bg.get("gate_blockers") or [])
        new_blockers = list(board_blockers)
        removed = [b for b in board_blockers if b not in new_blockers]
        if not new_refs:
            change = "UNCHANGED"
            basis = (
                "UNCHANGED：new_evidence_refs 為空（本票對此門沒有已落盤證據可登錄）"
                + ("；pending_evidence_refs=%d 筆尚未落盤、依規則不計入。" % len(pending_refs) if pending_refs else "。")
            )
        elif any(r in new_refs for r in cfg["upgrade_refs"]):
            change = "PARTIAL_UPGRADE_STILL_NOT_MET"
            basis = (
                "PARTIAL_UPGRADE_STILL_NOT_MET：new_evidence_refs 命中本票門檻升級證據（%s），"
                "但 BOARD 門檻仍未達、狀態不改。" % ", ".join(r for r in cfg["upgrade_refs"] if r in new_refs)
            )
        else:
            change = "EVIDENCE_ADDED_STATUS_UNCHANGED"
            basis = (
                "EVIDENCE_ADDED_STATUS_UNCHANGED：new_evidence_refs=%d 筆已落盤並登錄，"
                "但沒有任何一筆能讓 BOARD 門檻前進一步，狀態沿用 BOARD 現況。" % len(new_refs)
            )
        extra = formal_summary_sentence() if gid == "G18-03" else ""
        notes = cfg["base_note"] + (
            "（本次寫回：new_evidence_refs=%d 筆、pending_evidence_refs=%d 筆、blockers_removed=%d 筆；%s"
            "writeback_met=false。）" % (len(new_refs), len(pending_refs), len(removed), extra)
        )
        rows.append({
            "gate_id": gid,
            "name": bg["name"],
            "board_status_origin": bg["current_status"],
            "board_met_origin": bool(bg["met"]),
            "board_gate_blockers_origin": board_blockers,
            "board_automation_origin": bg.get("automation"),
            "board_recommended_threshold_verbatim": bg.get("recommended_threshold"),
            "board_residual_carry_verbatim": bg.get("residual_carry"),
            "evidence_column_shape": EV_COLUMN_SHAPE,
            "new_evidence_refs": new_refs,
            "pending_evidence_refs": pending_refs,
            "new_blockers": new_blockers,
            "blockers_removed": removed,
            "notes": notes,
            "writeback_change": change,
            "writeback_change_basis": basis,
            "writeback_status": bg["current_status"],
            "writeback_met": False,
        })
    return rows


def build_writeback() -> dict:
    gates = build_gates({})
    met_ids = [g["gate_id"] for g in gates if g["writeback_met"]]
    pending_all = sorted({r for g in gates for r in g["pending_evidence_refs"]})
    new_all = sorted({r for g in gates for r in g["new_evidence_refs"]})
    unmapped = []
    for rel, why in TICKET_SUPPLY_EVIDENCE:
        p = TICKET / rel
        unmapped.append({
            "ref": rel,
            "exists": p.is_file(),
            "sha256": sha256_file(p),
            "side": "SUPPLY_SIDE_TICKET57_TRACK2_HOUSE",
            "rationale": why,
            "why_not_counted_in_any_gate": (
                "屬 Track2 house 供給側新 additive 批次與其品檢（多樣性／突變／洗牌／五欄對位／能力問題）；"
                "不滿足九門任何一道的門檻（不是 S3 實際組裝、不是 G4 處置、不是 166 正式執行收據、不是 AMBP 文件、"
                "不是外部消費事件、不是 30 天重判收據、不是鷹架拆除狀態收據、不是五件逐件驗收收據、不是最終組裝證據包），"
                "故只登錄存在事實，不改任何一門狀態。"
            ),
        })
    sources = []
    for rel, pinned in BOARD_PRIMARY_PINS:
        got = sha256_file(BOARD / rel)
        sources.append({
            "rel": rel,
            "path": str(BOARD / rel),
            "sha256": got,
            "pinned_sha256": pinned,
            "match": bool(got == pinned),
        })
    draft_sha = sha256_file(BOARD / "gates/CARD18-GATE-CRITERIA-DRAFT-9.json")
    pack_sha = sha256_file(BOARD / "gates/CARD18-PROPOSAL-PACK-CURRENT.json")
    body = {
        "schema": SCHEMA_WB,
        "card": "CARD18",
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": DECLARED_CLAIM_CEILING,
        "generated_at_utc": ANCHOR_UTC,
        "generated_at_utc_semantics": ANCHOR_NOTE,
        "writeback_only_owner_bytes_untouched": True,
        "not_an_assembly_authorization": True,
        "no_sunf_vnmce_claim": True,
        "gate_definition_unchanged": True,
        "evidence_column_update_is_not_nine_gate_ready": True,
        "evidence_column_update_is_not_assembly_authorization": True,
        "statement": "evidence column update != nine gates ready != assembly authorization",
        "statement_zh": "格證據更新 ≠ 九門齊備 ≠ 組裝授權",
        "gate_count": 9,
        "met_count": 0,
        "blocker_count": GE["blocker_count"],
        "all_gates_met": False,
        "met_gate_ids": met_ids,
        "nine_gate_met_list": [],
        "unmet_gate_ids": [g["gate_id"] for g in gates if not g["writeback_met"]],
        "board_gate_evaluation_as_of_utc": GE["as_of_utc"],
        "board_pack_digest": PACK.get("digest"),
        "board_pack_compiled_at_utc": PACK.get("compiled_at_utc"),
        "board_pack_recompile_count": PACK.get("recompile_count"),
        "board_proposal_status": PACK.get("proposal_status"),
        "board_owner_submission_ready": PACK.get("owner_submission_ready"),
        "source_pack": str(BOARD / "gates/CARD18-PROPOSAL-PACK-CURRENT.json"),
        "source_pack_sha256": pack_sha,
        "source_pack_sha256_match_pinned": pack_sha == "6578472c87192161952e713c231efa55e2bda509f9b9c89c76c864b374e36603",
        "source_gate_draft": str(BOARD / "gates/CARD18-GATE-CRITERIA-DRAFT-9.json"),
        "source_gate_draft_sha256": draft_sha,
        "source_gate_draft_digest_field": DRAFT.get("digest"),
        "source_gate_draft_sha256_match_pinned": draft_sha == "7896da7f2ac79a1a147562c3a2dc4dfd7256e7b0fe2b3c88a2368e310af4bc1e",
        "source_contract": str(BOARD / "gates/ASSEMBLY-EVIDENCE-CONTRACT.json"),
        "source_contract_sha256": sha256_file(BOARD / "gates/ASSEMBLY-EVIDENCE-CONTRACT.json"),
        "source_claim_wording_freeze": str(BOARD / "definition/CLAIM-WORDING-FREEZE.json"),
        "source_claim_wording_freeze_sha256": sha256_file(BOARD / "definition/CLAIM-WORDING-FREEZE.json"),
        "source_standing_authorization": str(BOARD / "ledger/CARD18-SUNF-ASSEMBLY-PROPOSAL-STANDING-AUTHORIZATION.json"),
        "source_standing_authorization_sha256": sha256_file(BOARD / "ledger/CARD18-SUNF-ASSEMBLY-PROPOSAL-STANDING-AUTHORIZATION.json"),
        "source_trigger_baseline": str(BOARD / "state/card18-trigger-baseline.json"),
        "source_trigger_baseline_sha256": sha256_file(BOARD / "state/card18-trigger-baseline.json"),
        "source_harness": str(BOARD / "harness/card18_proposal.py"),
        "source_harness_sha256": sha256_file(BOARD / "harness/card18_proposal.py"),
        "board_sources": sources,
        "board_blocker_strings_total": sum(len(g.get("gate_blockers") or []) for g in PACK_GATES),
        "board_blocker_count_semantics": "BOARD gate_evaluation.blocker_count=9 is the number of gate-level blocker rows; the blocker strings total is recorded separately.",
        "gates": gates,
        "ticket_new_evidence_refs_resolved": new_all,
        "pending_refs": pending_all,
        "pending_refs_count": len(pending_all),
        "pending_refs_note": "pending_refs 是本票預期稍後落盤的檔案；builder 執行當下不存在，故完全不計入任何 new_evidence_refs，也不改變任何一門狀態。主線落盤後重跑 builder 會自動把它們移入對應門的 new_evidence_refs。",
        "ticket_evidence_not_mapped_to_gate_thresholds": unmapped,
        "notes": [
            "本檔只做 Card18 九門『證據欄』的更新形狀與本票證據登錄；BOARD 任何 bytes 未被改寫（writeback_only_owner_bytes_untouched=true），九門定義逐字沿用 BOARD gate_evaluation（gate_definition_unchanged=true）。",
            "格證據更新 ≠ 九門齊備 ≠ 組裝授權：evidence_column_update_is_not_nine_gate_ready=true、evidence_column_update_is_not_assembly_authorization=true、not_an_assembly_authorization=true、no_sunf_vnmce_claim=true。",
            "9 門 writeback_met 全為 false、writeback_status 逐門等於 board_status_origin（皆為 NOT_MET_*），met_gate_ids=[]、nine_gate_met_list=[]、met_count=0、blocker_count=9、all_gates_met=false。",
            "BOARD gate_evaluation 仍是 166 dry-run only／12 HOLD 全開；本票雖已備妥正式 166 harness，HOLD 未關、Owner 未接受、BOARD 也未接受替代證據，故 G18-03 不宣稱 MET。",
            "G18-02：本票 G4 重評兩機制仍 DESIGN_ONLY、記帳 2/4、Owner countersign 仍 PENDING_OWNER，故不宣稱 MET。",
            "G18-09：依 gates/ASSEMBLY-EVIDENCE-CONTRACT.json，本票自身的 second-seat 與 seal 不是最終組裝證據（designated root assembly-evidence/），故即使落盤也不宣稱 MET。",
            "沒有任何仍成立的 blocker 被移除（每門 blockers_removed=[]）；blocker_count=9 為 BOARD 的 gate 級 blocker 列數，blocker 字串總數另記於 board_blocker_strings_total。",
            "未組裝前只稱 SWNF GENIE；宣稱上限 TEST_ENV_ONLY、declared_claim_ceiling DESIGN_ONLY；qualified-reference／TEST_ENV_ONLY／non-runtime 三件套不可剝離，且不得作 S3／SUNF／enforce 前提證據。",
        ],
        "writeback_scope_note": "builder 只讀 BOARD 與本票檔案，只寫 card18/ 下產物；不 import、不呼叫 BOARD harness，不呼叫任何外部程式。",
        "digest_scope": DIGEST_SCOPE,
    }
    return attach_digest(body)


def render_writeback_md(wb: dict) -> str:
    L = []
    L.append("# Card18 九門證據欄回寫包（票57／CARD18，%s）" % CLAIM_CEILING)
    L.append("")
    L.append("- **evidence column update != nine gates ready != assembly authorization**")
    L.append("- **all_gates_met=false; 0/9 met; 9 blockers remain.**")
    L.append("- 格證據更新 ≠ 九門齊備 ≠ 組裝授權：本檔只登錄本票在九門『證據欄』的證據與形狀；不改 BOARD 任何 bytes、不改九門定義、不重算 BOARD 門判準、不跑 BOARD harness、不組裝 SUNF、不宣稱 SUNF-VNMCE。")
    L.append("- 宣稱上限 `claim_ceiling=%s`；`declared_claim_ceiling=%s`；未組裝前只稱 `SWNF GENIE`。" % (wb["claim_ceiling"], wb["declared_claim_ceiling"]))
    L.append("- `writeback_only_owner_bytes_untouched=true`、`not_an_assembly_authorization=true`、`no_sunf_vnmce_claim=true`、`gate_definition_unchanged=true`。")
    L.append("- `met_gate_ids=[]`、`nine_gate_met_list=[]`、`met_count=0`、`blocker_count=9`、`all_gates_met=false`；9 門 `writeback_met` 全為 `false`，`writeback_status` 逐門等於 BOARD 現況（不宣稱 MET）。")
    L.append("- BOARD 現況（pack 編譯 %s，digest `%s`）：166 仍 dry-run only／12 個 OPEN_HOLD 全開／G4 owner_acceptance=PENDING_OWNER／S3 未實際組裝／AMBP-2、AMBP-3 未發行／外部消費事件 0／五件逐件驗收全 false／最終組裝證據包不存在。" % (wb["board_pack_compiled_at_utc"], wb["board_pack_digest"]))
    L.append("- 本票有落點的門：G18-02（G4 強錨重評，兩機制仍 DESIGN_ONLY、記帳 2/4）、G18-03（正式 166 逐件判定 harness；執行收據是否落盤見該門 new_evidence_refs／pending_evidence_refs）、G18-09（票內 second-seat／seal 屬製程證據，依 contract 非最終組裝證據）。")
    L.append("- 本票骨架新供件批次（skeleton/）屬供給側，不對應九門任何一道門檻，另列於 JSON 的 `ticket_evidence_not_mapped_to_gate_thresholds`，不改變任何一門狀態。")
    L.append("- 未移除任何仍成立的 blocker（每門 `blockers_removed=[]`；BOARD 的 9 列 gate 級 blocker、共 %d 條 blocker 字串全數保留）。" % wb["board_blocker_strings_total"])
    L.append("")
    L.append("## 九門一覽")
    L.append("")
    L.append("| gate_id | 名稱 | board_status_origin | writeback_change | writeback_status | met |")
    L.append("|---|---|---|---|---|---|")
    for g in wb["gates"]:
        L.append("| `%s` | %s | `%s` | `%s` | `%s` | `false` |" % (
            g["gate_id"], md_cell(g["name"]), md_cell(g["board_status_origin"]),
            md_cell(g["writeback_change"]), md_cell(g["writeback_status"])))
    L.append("")
    L.append("## 逐門證據欄")
    for g in wb["gates"]:
        L.append("")
        L.append("### %s — %s" % (g["gate_id"], g["name"]))
        L.append("")
        L.append("- board_status_origin／writeback_status：`%s`（board_met_origin=false、writeback_met=false）" % g["board_status_origin"])
        L.append("- writeback_change：`%s` — %s" % (g["writeback_change"], g["writeback_change_basis"]))
        L.append("- new_evidence_refs：%s" % (", ".join("`%s`" % r for r in g["new_evidence_refs"]) if g["new_evidence_refs"] else "（無）"))
        L.append("- pending_evidence_refs：%s" % (", ".join("`%s`" % r for r in g["pending_evidence_refs"]) if g["pending_evidence_refs"] else "（無）"))
        L.append("- new_blockers：%s" % ", ".join("`%s`" % b for b in g["new_blockers"]))
        L.append("- notes：%s" % g["notes"])
    L.append("")
    L.append("## 待落盤 pending_refs（不計入 new_evidence_refs）")
    L.append("")
    if wb["pending_refs"]:
        for r in wb["pending_refs"]:
            L.append("- `%s`" % r)
    else:
        L.append("- （無）")
    L.append("")
    L.append("## 機器副本")
    L.append("")
    L.append("- `CARD18-NINE-GATE-EVIDENCE-WRITEBACK.json`")
    L.append("- schema：`%s`" % wb["schema"])
    L.append("- generated_at_utc：`%s`（%s）" % (wb["generated_at_utc"], wb["generated_at_utc_semantics"]))
    L.append("- digest：`%s`" % wb["digest"])
    L.append("- 重算方式：載入 JSON → 移除鍵 `digest` → 以 `json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'))` 取 UTF-8 bytes 之 sha256，前綴 `sha256:`。")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Section 2: watcher trigger events (deterministic verification)
# ---------------------------------------------------------------------------
def extract_policy_ids(src: str):
    m = re.search(r"POLICY_TRIGGER_IDS_SUPPORTED\s*=\s*\{(.*?)\}", src, re.S)
    if not m:
        return None
    return re.findall(r'"(T18-[A-Za-z0-9\-]+)"', m.group(1))


def extract_function_src(src: str, name: str) -> str:
    marker = "def " + name + "("
    i = src.find(marker)
    if i < 0:
        return ""
    j = src.find("\ndef ", i + len(marker))
    return src[i:] if j < 0 else src[i:j]


COMPARE_SRC = extract_function_src(HARNESS_SRC, "compare_trigger_baselines")
DETECT_SRC = extract_function_src(HARNESS_SRC, "detect_triggers")
RUN_WATCH_SRC = extract_function_src(HARNESS_SRC, "run_watch")
HARNESS_POLICY_IDS = extract_policy_ids(HARNESS_SRC) or []

DEFERRAL_DUE_LITERAL = "2027-01-15T23:59:59+08:00"
DUAL_FALLBACK_LITERAL = "2027-01-28T07:43:00Z"

DETECTION_SPEC = {
    "T18-DUAL-30D": {
        "anchors": ["label_state.expires_at_utc"],
        "comparison": "date threshold only: now >= parse_dt(cur['label_state']['expires_at_utc'] or DUAL_30D_FALLBACK); DUAL_30D_FALLBACK = '%s'" % DUAL_FALLBACK_LITERAL,
        "detail_literals": ["dual-promotion expiry ", " reached"],
        "date_threshold": "label_state.expires_at_utc (fallback DUAL_30D_FALLBACK=%s)" % DUAL_FALLBACK_LITERAL,
        "notes": "compare_trigger_baselines 只在日期到點時發 T18-DUAL-30D。policy condition 寫的『or label state change』在 harness 端由 T18-LABEL-STATE（檔 sha256 變更）承接，label 檔變更本身不會發 T18-DUAL-30D。日期觸發不依賴 baseline 差異：run_watch 每次重編後雖會刷新 baseline，但時間不會倒退，故到期後每次執行都會再次觸發並重編。",
    },
    "T18-G4": {
        "anchors": ["g4.sha256"],
        "comparison": "file sha256 change: cur['g4']['sha256'] != base['g4']['sha256']",
        "detail_literals": ["G4 disposition changed"],
        "date_threshold": None,
        "notes": "只比 sha256（trigger_baseline() 即時重算 Track2 house 的 g4/G4-DISPOSITION-V4.json 檔 sha256）；summary 欄位只是快照不參與比較。本票的 g4/G4-DISPOSITION-V5.json 在票內目錄，不在 BOARD 監看路徑，故不會觸發此條。",
    },
    "T18-166": {
        "anchors": ["open_holds.sha256", "formal_166_state"],
        "comparison": "two comparisons share one trigger_id: (a) cur['open_holds']['sha256'] != base['open_holds']['sha256']; (b) cur['formal_166_state'] != base['formal_166_state'] (whole dict equality of 5 tracked acceptance file sha256s / nulls)",
        "detail_literals": ["166/HOLD summary changed", "166 formal/traceability state changed"],
        "date_threshold": None,
        "notes": "同一 trigger_id 由兩個比較產生，dedupe 只保留先命中的一句（open_holds 先於 formal_166_state）。formal_166_state 追蹤 Track2 house acceptance 下 5 個檔（FORMAL-EXECUTION-RECEIPTS.json、AC-166-FORMAL-RECEIPTS.json、FORMAL-AC-166-RESULTS.json、AC-166-TRACEABILITY-FULL.json、DRYRUN-RECEIPTS.json）的存在與 sha256，目前前三個為 null。本票的 acceptance/FORMAL-166-SUMMARY.json 等不在這 5 個監看路徑內，單獨落盤不會觸發 BOARD watcher。",
    },
    "T18-AMBP": {
        "anchors": ["ambp_docs"],
        "comparison": "dict equality: cur['ambp_docs'] != base['ambp_docs']; each side is {'AMBP-2': [abs paths], 'AMBP-3': [abs paths]} produced by _find_ambp_docs() scanning 4 roots for file names containing 'ambp' and '2'/'3' with suffix .md/.json/.tsv",
        "detail_literals": ["AMBP-2/3 document set changed"],
        "date_threshold": None,
        "notes": "偵測是檔名粗略掃描（小寫化後含 'ambp' 且含 '2' 或 '3'，且副檔名為 .md/.json/.tsv），不是內容比對；四處掃描根目前皆為空清單。",
    },
    "T18-DEFERRAL-EXPIRY": {
        "anchors": ["deferral"],
        "comparison": "two comparisons share one trigger_id: (a) cur['deferral'] != base['deferral'] (whole dict equality incl. sha256 + summary); (b) date threshold now >= parse_dt(DEFERRAL_DUE) with DEFERRAL_DUE = '%s'" % DEFERRAL_DUE_LITERAL,
        "detail_literals": ["deferral disposition changed (expiry/renewal/closure)", "deferral 2027-01-15 deadline reached"],
        "date_threshold": "DEFERRAL_DUE=%s (Asia/Taipei 2027-01-15 23:59:59)" % DEFERRAL_DUE_LITERAL,
        "notes": "到期日規則與檔案差異共用同一個 trigger_id，dedupe 後只留一句；到期後即使檔案不變，每次執行都會再觸發。",
    },
    "T18-FULL-ENFORCE": {
        "anchors": ["card5_full_enforce_enabled"],
        "comparison": "one-way transition: cur['card5_full_enforce_enabled'] is True and not base['card5_full_enforce_enabled']",
        "detail_literals": ["full enforce activated"],
        "date_threshold": None,
        "notes": "只有 False→True 會觸發；True→False 不會觸發。baseline 另有 card5_effective_state 一鍵，但 compare_trigger_baselines 完全沒有比較它（見 baseline_keys_not_compared），故只改 card5_effective_state 不會產生任何 trigger。",
    },
    "T18-LABEL-STATE": {
        "anchors": ["label_state.sha256"],
        "comparison": "file sha256 change: cur['label_state']['sha256'] != base['label_state']['sha256']",
        "detail_literals": ["label state file changed"],
        "date_threshold": None,
        "notes": "policy condition 寫『127 supply tri-label state/fingerprint changes or 30-day expiry』；harness 端只比 LABEL-STATE.json 檔 sha256（指紋若寫進該檔則檔 sha 跟著變才算），30 天到期則由 T18-DUAL-30D 另行發射。",
    },
    "T18-OWNER-DUAL-DECISION": {
        "anchors": ["request_package", "owner_dual_decision"],
        "comparison": "two dict-equality comparisons share one trigger_id: cur['request_package'] != base['request_package'] and cur['owner_dual_decision'] != base['owner_dual_decision']",
        "detail_literals": ["dual-promotion request package changed", "Owner dual-promotion decision/acceptance state changed"],
        "date_threshold": None,
        "notes": "整包等值比較（request_package 含 sha256/status；owner_dual_decision 含 acceptance_sha256/label_state/promotion_applied/owner_acceptance/promotion_status 等），任一欄位變動即觸發；dedupe 保留先命中的 request_package 那句。",
    },
    "T18-TRACK3-CONSUMER-OR-MANIFEST": {
        "anchors": ["track3_consumer_manifest"],
        "comparison": "dict equality: cur['track3_consumer_manifest'] != base['track3_consumer_manifest'] (track3_handoff pin + drift_sha256 + external_consumer_events + external_consumer_status + baseline_pack_digest + supply_manifest_sha256)",
        "detail_literals": ["Track3 consumer/baseline/supply manifest evidence changed"],
        "date_threshold": None,
        "notes": "本票 skeleton/ 新 additive 供件批次寫在票內目錄，未改 BOARD 監看的 TRACK2_CLOSURE/supply-v3/SUPPLY-MANIFEST.json 或 TRACK3 baseline PACK-DIGEST.json，故不觸發此條；若主線把新供件併入 BOARD 監看路徑，supply/drift sha 會變而觸發。",
    },
    "T18-SOAK-OR-SCAFFOLD": {
        "anchors": ["soak_scaffold"],
        "comparison": "dict equality: cur['soak_scaffold'] != base['soak_scaffold'] (soak_sha256 + soak_complete + soak_next_checkpoint_utc + s3_assembly_executed + s3_actual_assembly_pass + scaffold_state_sha256)",
        "detail_literals": ["soak/scaffold/S3 state changed"],
        "date_threshold": None,
        "notes": "soak_next_checkpoint_utc 是所讀 soak 檔內容的一部分，checkpoint 更新即觸發；scaffold_state_sha256 目前為 null（BOARD assembly-evidence/SCAFFOLD-REMOVAL-STATE.json 不存在），該檔一出現即觸發。",
    },
    "T18-REVIEW-OR-SEAL-MISMATCH": {
        "anchors": ["review_seal_mismatch.signature"],
        "comparison": "signature-only comparison: cur['review_seal_mismatch']['signature'] != base['review_seal_mismatch']['signature']; signature = sha256_json(mismatches list) canonicalised",
        "detail_literals": ["review/seal mismatch signature changed"],
        "date_threshold": None,
        "notes": "只比 signature（mismatches 清單的 canonical sha256），不比整個 dict。BOARD pack 內較舊的 baseline_snapshot 仍帶 1 筆 FAIL_CLOSED_RECEIPT_PRESENT(state/FAIL-CLOSED-CARD5.json) 與舊 signature，而現行 state baseline 是 0 筆；把 pack 快照誤當現行 baseline 會誤判此條已漂移。",
    },
}

OPERATIONAL_TRIGGERS = [
    {
        "trigger_id": "T18-INITIAL_BASELINE",
        "kind": "OPERATIONAL",
        "in_policy_trigger_ids_supported": False,
        "source": "harness/card18_proposal.py :: detect_triggers() + run_watch()",
        "fired_when": (
            "detect_triggers() 讀 state/card18-trigger-baseline.json 得 None（檔案不存在）時，"
            "append {'trigger_id':'T18-INITIAL_BASELINE','detail':'first baseline capture'} 後立即 return，"
            "此次不執行 compare_trigger_baselines（若同時 force=True，T18-FORCED_TEST 會排在其前）。"
        ),
        "detail_literals": ["first baseline capture"],
        "run_watch_effect": (
            "baseline 為 None 時：寫入新 baseline、build_proposal(triggers=[])、回傳 "
            "action=INITIAL_BASELINE_ONLY；『不』append state/card18-trigger-events.jsonl，"
            "proposal state 的 last_triggers=[]、pack 的 triggered=false。"
        ),
        "current_baseline_file_exists": (BOARD / "state/card18-trigger-baseline.json").is_file(),
    },
    {
        "trigger_id": "T18-FORCED_TEST",
        "kind": "OPERATIONAL",
        "in_policy_trigger_ids_supported": False,
        "source": "harness/card18_proposal.py :: detect_triggers(force=True) / main() --force-trigger",
        "fired_when": (
            "detect_triggers(force=True) 先 append {'trigger_id':'T18-FORCED_TEST','detail':'forced test trigger'}，"
            "再照常執行 compare_trigger_baselines；card18_proposal.py 的 --force-trigger（run_watch 路徑，含 --watch）"
            "與 monitor.py --watcher W-CARD18-PROPOSAL-DAILY --force-trigger 都走這條。"
            "CLI 的 --build --force-trigger 則直接合成 {'trigger_id':'T18-FORCED_TEST','detail':'operator forced build'} 進 build_proposal。"
        ),
        "detail_literals": ["forced test trigger", "operator forced build"],
        "run_watch_effect": (
            "T18-FORCED_TEST 不在排除名單（只有 T18-INITIAL_BASELINE 被排除），故被視為 meaningful："
            "重編呈請包、append trigger-events 一行、刷新 baseline，回傳 action=RECOMPILED_ON_TRIGGER。"
        ),
        "current_baseline_file_exists": (BOARD / "state/card18-trigger-baseline.json").is_file(),
    },
]


def build_watcher_events() -> dict:
    ledger_sha = sha256_file(BOARD / "ledger/CARD18-SUNF-ASSEMBLY-PROPOSAL-STANDING-AUTHORIZATION.json")
    harness_sha = sha256_file(BOARD / "harness/card18_proposal.py")
    rules = LEDGER.get("trigger_rules") or []
    entries = []
    for idx, rule in enumerate(rules):
        tid = rule.get("trigger_id")
        cond = rule.get("condition")
        spec = DETECTION_SPEC.get(tid)
        anchors = list(spec["anchors"]) if spec else []
        anchor_values = {a: get_path(BASELINE, a) for a in anchors}
        anchor_roots = [a.split(".")[0] for a in anchors]
        detail_literals = list(spec["detail_literals"]) if spec else []
        detail_ok = bool(spec) and all(lit in COMPARE_SRC for lit in detail_literals)
        anchors_ok = bool(spec) and all(
            (root in COMPARE_SRC) and (root in BASELINE) for root in anchor_roots
        )
        entries.append({
            "order": idx + 1,
            "kind": "POLICY",
            "trigger_id": tid,
            "title": None,
            "title_note": (
                "BOARD ledger trigger_rules 的每條只有 trigger_id 與 condition 兩個欄位，沒有 title 欄位；"
                "不以自創文字充當 title，description 逐字沿用 condition。"
            ),
            "verbatim_fields_available": sorted(rule.keys()),
            "description_verbatim": cond,
            "condition_verbatim": cond,
            "policy_source_path": str(BOARD / "ledger/CARD18-SUNF-ASSEMBLY-PROPOSAL-STANDING-AUTHORIZATION.json"),
            "policy_source_sha256": ledger_sha,
            "policy_source_json_pointer": "/trigger_rules/%d" % idx,
            "in_policy_trigger_ids_supported": bool(tid in HARNESS_POLICY_IDS),
            "detection": {
                "harness_function": "compare_trigger_baselines",
                "verified_from_harness": bool(anchors_ok and detail_ok),
                "baseline_anchors": anchors,
                "baseline_anchor_root_keys": anchor_roots,
                "current_baseline_values": anchor_values,
                "comparison": spec["comparison"] if spec else "UNVERIFIED",
                "detail_literals_in_harness": detail_literals,
                "detail_literals_verified_in_harness": detail_ok,
                "date_threshold": spec["date_threshold"] if spec else None,
                "notes": spec["notes"] if spec else "UNVERIFIED",
            },
        })
    for k, op in enumerate(OPERATIONAL_TRIGGERS):
        src_fn = DETECT_SRC if "INITIAL_BASELINE" in op["trigger_id"] else (DETECT_SRC + RUN_WATCH_SRC)
        entries.append({
            "order": len(rules) + k + 1,
            "trigger_id": op["trigger_id"],
            "kind": "OPERATIONAL",
            "title": None,
            "title_note": "操作型 trigger 由 harness 內部常數直接產生，BOARD ledger 無此條目、亦無 title。",
            "description_verbatim": None,
            "policy_source_path": None,
            "policy_source_sha256": None,
            "in_policy_trigger_ids_supported": False,
            "operational": {
                "source": op["source"],
                "fired_when": op["fired_when"],
                "detail_literals": op["detail_literals"],
                "detail_literals_verified_in_harness": all(lit in HARNESS_SRC for lit in op["detail_literals"]),
                "run_watch_effect": op["run_watch_effect"],
                "current_baseline_file_exists": op["current_baseline_file_exists"],
            },
        })

    # Baseline key usage, derived from the harness source text (not guessed).
    used_keys = [k for k in sorted(BASELINE.keys()) if k in COMPARE_SRC]
    unused_keys = [k for k in sorted(BASELINE.keys()) if k not in COMPARE_SRC]

    # Baseline snapshot diff: BOARD pack snapshot vs current state baseline.
    snap = PACK.get("baseline_snapshot") or {}
    cur_keys = sorted(BASELINE.keys())
    snap_keys = sorted(snap.keys())
    missing_in_snapshot = [k for k in cur_keys if k not in snap]
    extra_in_snapshot = [k for k in snap_keys if k not in BASELINE]
    diff_shared = [k for k in cur_keys if k in snap and BASELINE.get(k) != snap.get(k)]
    diff_details = {}
    for k in diff_shared:
        diff_details[k] = {"current_state_baseline": BASELINE.get(k), "pack_baseline_snapshot": snap.get(k)}

    # Monitor registry binding for the BOARD Card18 watcher.
    reg_binding = {}
    for w in MONITOR_REGISTRY.get("watchers") or []:
        if w.get("watcher_id") == "W-CARD18-PROPOSAL-DAILY":
            reg_binding = {
                "watcher_id": w.get("watcher_id"),
                "watcher_name": w.get("name"),
                "cadence": w.get("cadence"),
                "rrule": w.get("rrule"),
                "runner": w.get("runner"),
                "heartbeat_file": w.get("heartbeat_file"),
                "max_heartbeat_age_seconds": w.get("max_heartbeat_age_seconds"),
                "scheduler_binding": w.get("scheduler_binding"),
            }
    expiry_binding = {}
    for w in MONITOR_REGISTRY.get("watchers") or []:
        if w.get("watcher_id") == "W-EXPIRY-DAILY":
            expiry_binding = w.get("scheduler_binding") or {}
    card18_bind = (reg_binding.get("scheduler_binding") or {})
    naming_inconsistency = bool(
        card18_bind.get("name") and reg_binding.get("watcher_name")
        and card18_bind.get("name") != ("BOARD " + str(reg_binding.get("watcher_name")))
    )
    shared_automation = bool(
        card18_bind.get("automation_id")
        and card18_bind.get("automation_id") == expiry_binding.get("automation_id")
        and card18_bind.get("name") == expiry_binding.get("name")
    )

    # CARD5 sibling watcher (read-only comparison).
    c5_runner = CARD5 / "harness/watcher_runner.py"
    c5_wrapper = CARD5 / "monitoring/scheduled-wrappers/run-W-CARD18-PROPOSAL-DAILY.ps1"
    c5_hb_path = CARD5 / "monitoring/heartbeats/W-CARD18-PROPOSAL-DAILY.latest.json"
    c5_runner_src = read_text(c5_runner) if c5_runner.is_file() else ""
    c5_wrapper_src = read_text(c5_wrapper) if c5_wrapper.is_file() else ""
    c5_hb = read_json(c5_hb_path) if c5_hb_path.is_file() else {}

    card5_block = {
        "role": "對照用唯讀參考：CARD5-GUARDRAIL-BINDING 的 W-CARD18-PROPOSAL-DAILY scheduled wrapper 只寫 CARD5_WATCHER_HEARTBEAT，不是 BOARD Card18 trigger/recompile watcher 的證據。",
        "refs": [
            {
                "path": str(c5_runner),
                "sha256": sha256_file(c5_runner),
                "observed_facts": [
                    "run_card18(as_of, trigger_source, scheduler_task) 只讀 BOARD gates/CARD18-PROPOSAL-PACK-CURRENT.json 的 sha256（card18_pack_sha256）作為唯讀檢查",
                    "寫出的心跳 kind 為 CARD5_WATCHER_HEARTBEAT/1，落到 CARD5-GUARDRAIL-BINDING-2026-12-29/monitoring/heartbeats/W-CARD18-PROPOSAL-DAILY.jsonl 與 .latest.json",
                    "不 import、不呼叫 BOARD 的 card18_proposal（無 detect_triggers／compare_trigger_baselines／run_watch／build_proposal）",
                ],
                "mentions_board_card18_proposal_module": "card18_proposal" in c5_runner_src.replace("card18_proposal.py", ""),
                "calls_detect_triggers": "detect_triggers" in c5_runner_src,
                "mentions_triggers_state_jsonl": "card18-trigger-events" in c5_runner_src,
            },
            {
                "path": str(c5_wrapper),
                "sha256": sha256_file(c5_wrapper),
                "observed_facts": [
                    "設定環境變數 SWNF_SCHEDULER_TASK=SWNF-CARD5-W-CARD18-PROPOSAL-DAILY 後呼叫 CARD5 watcher_runner.py --watcher W-CARD18-PROPOSAL-DAILY --trigger-source scheduled",
                    "stdout/stderr 只導向 CARD5 自己的 state/scheduler-runs 日誌",
                    "呼叫的是 CARD5 watcher_runner.py，不是 BOARD harness/monitor.py",
                ],
                "invokes_card5_watcher_runner": "CARD5-GUARDRAIL-BINDING-2026-12-29" in c5_wrapper_src and "watcher_runner.py" in c5_wrapper_src,
                "invokes_board_harness": ("BOARD-STANDING-AUTH-2026-12-29" in c5_wrapper_src) or ("card18_proposal" in c5_wrapper_src),
            },
            {
                "path": str(c5_hb_path),
                "sha256": sha256_file(c5_hb_path),
                "observed_kind": c5_hb.get("kind"),
                "observed_schema": c5_hb.get("schema"),
                "observed_watcher_id": c5_hb.get("watcher_id"),
                "observed_trigger_source": c5_hb.get("trigger_source"),
                "observed_scheduler_task": c5_hb.get("scheduler_task"),
                "observed_heartbeat_at_utc": c5_hb.get("heartbeat_at_utc"),
                "observed_card18_pack_sha256": (c5_hb.get("checks") or {}).get("card18_pack_sha256"),
                "observed_has_checks_watch": "watch" in (c5_hb.get("checks") or {}),
                "observed_has_triggers": "triggers" in (c5_hb.get("checks") or {}),
                "note": "此檔即使 trigger_source=scheduled 且 checks.card18_pack_sha256 相符，仍只是 CARD5 心跳：它不含 BOARD watch/triggers 欄位，也不是 BOARD state/card18-trigger-events.jsonl 或 state/card18-proposal-state.json 的寫入來源。",
            },
        ],
        "is_board_card18_trigger_recompile_watcher": False,
        "is_evidence_of_board_trigger_detection": False,
        "is_evidence_of_board_recompile": False,
        "writes_board_state": False,
        "board_registry_binding_first_scheduled_heartbeat_observed": card18_bind.get("first_scheduled_heartbeat_observed"),
        "first_scheduled_heartbeat_observed": bool(card18_bind.get("first_scheduled_heartbeat_observed")),
        "first_scheduled_heartbeat_observed_note": (
            "BOARD monitoring/MONITOR-REGISTRY.json 對 W-CARD18-PROPOSAL-DAILY 的 scheduler_binding "
            "first_scheduled_heartbeat_observed=false（binding_note：automation ID registered; manual runner "
            "heartbeat verified; first scheduled tick still pending）；BOARD 自家心跳最新一筆 trigger_source="
            + str(BOARD_HB.get("trigger_source")) + "。CARD5 對照心跳的 trigger_source="
            + str(c5_hb.get("trigger_source")) + " 不能回填成 BOARD watcher 已由排程觸發的證據。"
        ),
    }

    proposal_state_observed = {
        "path": str(BOARD / "state/card18-proposal-state.json"),
        "sha256": sha256_file(BOARD / "state/card18-proposal-state.json"),
        "content": PROPOSAL_STATE,
    }
    board_hb_observed = {
        "path": str(HB_PATH),
        "sha256": sha256_file(HB_PATH),
        "kind": BOARD_HB.get("kind"),
        "watcher_id": BOARD_HB.get("watcher_id"),
        "trigger_source": BOARD_HB.get("trigger_source"),
        "heartbeat_at_utc": BOARD_HB.get("heartbeat_at_utc"),
        "status": BOARD_HB.get("status"),
        "checks_watch": (BOARD_HB.get("checks") or {}).get("watch"),
    }

    body = {
        "schema": SCHEMA_WJ,
        "card": "CARD18",
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": DECLARED_CLAIM_CEILING,
        "generated_at_utc": ANCHOR_UTC,
        "generated_at_utc_semantics": ANCHOR_NOTE,
        "purpose": (
            "票57 對 BOARD Card18 watcher（W-CARD18-PROPOSAL-DAILY）觸發事件的確定性查核：逐條列出 ledger 的 11 條 "
            "trigger_rules、實際從 harness/card18_proposal.py 讀出的偵測對應與事件形狀、操作型 trigger、"
            "以及現行 baseline 13 keys 與 BOARD pack 較舊 baseline_snapshot 的差異。本檔只讀不寫 BOARD。"
        ),
        "sources": {
            "standing_authorization": {
                "path": str(BOARD / "ledger/CARD18-SUNF-ASSEMBLY-PROPOSAL-STANDING-AUTHORIZATION.json"),
                "sha256": ledger_sha,
                "digest_field": LEDGER.get("digest"),
                "trigger_rules_count": len(rules),
            },
            "harness": {
                "path": str(BOARD / "harness/card18_proposal.py"),
                "sha256": harness_sha,
                "policy_trigger_ids_supported_extracted": sorted(HARNESS_POLICY_IDS),
                "policy_trigger_ids_supported_count": len(HARNESS_POLICY_IDS),
                "functions_inspected": ["trigger_baseline", "compare_trigger_baselines", "detect_triggers", "run_watch", "build_proposal"],
            },
            "trigger_baseline": {
                "path": str(BOARD / "state/card18-trigger-baseline.json"),
                "sha256": sha256_file(BOARD / "state/card18-trigger-baseline.json"),
                "key_count": len(cur_keys),
            },
            "proposal_state": proposal_state_observed,
            "pack": {
                "path": str(BOARD / "gates/CARD18-PROPOSAL-PACK-CURRENT.json"),
                "sha256": sha256_file(BOARD / "gates/CARD18-PROPOSAL-PACK-CURRENT.json"),
                "compiled_at_utc": PACK.get("compiled_at_utc"),
                "digest": PACK.get("digest"),
                "recompile_count": PACK.get("recompile_count"),
                "triggers_this_compile": PACK.get("triggers_this_compile"),
                "triggered": PACK.get("triggered"),
            },
            "monitor_registry": {
                "path": str(BOARD / "monitoring/MONITOR-REGISTRY.json"),
                "sha256": sha256_file(BOARD / "monitoring/MONITOR-REGISTRY.json"),
                "card18_watcher_entry": reg_binding,
            },
            "board_heartbeat_latest": board_hb_observed,
            "live_state_note": "BOARD 心跳與 monitor registry 屬 live 檔，sha256 每次心跳會變；本檔只記錄本次讀到的值。",
        },
        "trigger_rules_policy": [e for e in entries if e["kind"] == "POLICY"],
        "trigger_rules_operational": [e for e in entries if e["kind"] == "OPERATIONAL"],
        "trigger_entries_ordered": entries,
        "trigger_id_checks": {
            "ledger_trigger_rule_ids_in_order": [r.get("trigger_id") for r in rules],
            "harness_policy_trigger_ids_supported_sorted": sorted(HARNESS_POLICY_IDS),
            "ledger_equals_harness_policy_set": bool(
                sorted([r.get("trigger_id") for r in rules]) == sorted(HARNESS_POLICY_IDS)
                and len(rules) == 11
            ),
            "policy_count": len(rules),
            "operational_ids": [e["trigger_id"] for e in entries if e["kind"] == "OPERATIONAL"],
            "operational_ids_in_policy_set": [
                e["trigger_id"] for e in entries
                if e["kind"] == "OPERATIONAL" and e["in_policy_trigger_ids_supported"]
            ],
        },
        "baseline_keys_not_compared": {
            "baseline_keys_compared_by_compare_trigger_baselines": used_keys,
            "baseline_keys_not_compared": unused_keys,
            "method": "以 harness 原始碼的 compare_trigger_baselines 函式本文為準，逐一檢查 13 個 baseline 頂層 key 是否出現在該函式內（純字串存在檢查，不執行 harness）。",
            "note": (
                "card5_effective_state 存在於 baseline 但 compare_trigger_baselines 從未比較；"
                "T18-FULL-ENFORCE 只看 card5_full_enforce_enabled 的 False→True 單向轉移。"
            ),
        },
        "event_shapes": {
            "trigger_element": {
                "shape": {"trigger_id": "str", "detail": "str"},
                "produced_by": "compare_trigger_baselines / detect_triggers",
                "notes": "detail 為 harness 內固定英文字串（少數含格式化值，如 T18-DUAL-30D 的到期字串）。",
            },
            "trigger_events_jsonl_append_line": {
                "board_path": str(BOARD / "state/card18-trigger-events.jsonl"),
                "exists_now": (BOARD / "state/card18-trigger-events.jsonl").is_file(),
                "written_when": "run_watch()：baseline 存在且 meaningful（triggers 去掉 T18-INITIAL_BASELINE 後非空）→ build_proposal → 刷新 baseline → append_jsonl 一行",
                "shape": {
                    "at_utc": "str，lib.now_utc() 的 %Y-%m-%dT%H:%M:%SZ",
                    "triggers": "list[{'trigger_id': str, 'detail': str}]（meaningful，已 dedupe，保留 compare 順序，force 時 T18-FORCED_TEST 在最前）",
                    "recompiled": "true（此檔 append 必為 true）",
                    "pack_digest": "str，本次重編呈請包的 digest（'sha256:...'）",
                },
                "shape_example_placeholder_only": {
                    "at_utc": "<UTC_TIMESTAMP_NOT_WRITTEN_BY_THIS_TICKET>",
                    "triggers": [{"trigger_id": "<T18-ID>", "detail": "<harness detail literal>"}],
                    "recompiled": True,
                    "pack_digest": "<pack digest>",
                },
                "notes": "本票不寫 BOARD；placeholder 範例只示形狀。目前 BOARD 尚無此檔（exists_now=false），因為歷次執行皆 NO_TRIGGER。",
            },
            "heartbeat_checks_watch": {
                "board_path": str(HB_PATH),
                "produced_by": "harness/monitor.py watch_card18() → record_heartbeat(... checks={'prior_freshness','lapsed_before_run','watch','proposal_state'})",
                "watch_shape": {
                    "action": "NO_TRIGGER | RECOMPILED_ON_TRIGGER | INITIAL_BASELINE_ONLY",
                    "triggers": "list[{'trigger_id','detail'}]（RECOMPILED_ON_TRIGGER 時為 meaningful；NO_TRIGGER 時為 []）",
                    "pack_digest": "str or null（NO_TRIGGER 時取現有 pack digest；初始 baseline 時為新編 pack digest）",
                    "owner_submission_ready": "bool（僅 RECOMPILED_ON_TRIGGER 回傳時附帶）",
                },
                "observed_now": board_hb_observed.get("checks_watch"),
            },
            "proposal_state_last_triggers": {
                "board_path": str(BOARD / "state/card18-proposal-state.json"),
                "shape": {"last_triggers": "list[str]（build_proposal 寫入 [t.get('trigger_id') for t in triggers]）"},
                "observed_now": PROPOSAL_STATE.get("last_triggers"),
                "related_fields_observed": {
                    "last_compiled_at_utc": PROPOSAL_STATE.get("last_compiled_at_utc"),
                    "last_pack_digest": PROPOSAL_STATE.get("last_pack_digest"),
                    "recompile_count": PROPOSAL_STATE.get("recompile_count"),
                    "owner_submission_ready": PROPOSAL_STATE.get("owner_submission_ready"),
                },
            },
            "pack_triggers_this_compile": {
                "shape": {
                    "triggers_this_compile": "list[{'trigger_id','detail'}]",
                    "triggered": "bool = bool(triggers)",
                    "owner_submission_ready": "bool = structurally_complete and triggered",
                },
                "observed_now": {
                    "triggers_this_compile": PACK.get("triggers_this_compile"),
                    "triggered": PACK.get("triggered"),
                    "owner_submission_ready": PACK.get("owner_submission_ready"),
                },
            },
            "run_watch_actions": {
                "NO_TRIGGER": "{'action':'NO_TRIGGER','triggers':[],'pack_digest':<現有 pack digest>}（不 append 事件檔、不重編）",
                "RECOMPILED_ON_TRIGGER": "{'action':'RECOMPILED_ON_TRIGGER','triggers':<meaningful>,'pack_digest':<新 digest>,'owner_submission_ready':bool}",
                "INITIAL_BASELINE_ONLY": "{'action':'INITIAL_BASELINE_ONLY','triggers':[<T18-INITIAL_BASELINE>],'pack_digest':<新 digest>}（不 append 事件檔）",
            },
        },
        "watcher_does_not_accept_external_event_json": {
            "is_true": True,
            "statement": (
                "The BOARD Card18 watcher does not accept any external event JSON. "
                "BOARD Card18 watcher 不接受任何外部事件 JSON：detect_triggers(as_of=None, force=False) 每次都 "
                "base=_read(BASELINE) 後即時重算 cur=trigger_baseline()，再 compare_trigger_baselines(base, cur, now)；"
                "run_watch(as_of=None, force=False) 只吃 as_of 與 force 兩個參數；monitor.py watch_card18(as_of, force) "
                "也只轉傳兩者。沒有任何事件檔、stdin、佇列或 webhook 入口。"
            ),
            "harness_evidence": {
                "detect_triggers_reads_baseline_file": "base = _read(BASELINE)" in DETECT_SRC,
                "detect_triggers_recomputes_live_baseline": "cur = trigger_baseline()" in DETECT_SRC,
                "detect_triggers_calls_compare": "compare_trigger_baselines(base, cur, now)" in DETECT_SRC,
                "run_watch_calls_detect_only": "detect_triggers(as_of=as_of, force=force)" in RUN_WATCH_SRC,
                "run_watch_appends_event_log_only_on_meaningful": "append_jsonl(" in RUN_WATCH_SRC and "TRIGGER_LOG" in RUN_WATCH_SRC,
            },
            "implication": (
                "要讓 BOARD watcher 觸發，唯一有效途徑是改動 trigger_baseline() 所讀真實檔案的內容/sha256"
                "（或讓 as_of 跨過日期門檻）；手寫 event JSON 不會被讀取，也不會造成重編。"
            ),
        },
        "baseline_snapshot_summary": {
            "current_state_baseline": {
                "path": str(BOARD / "state/card18-trigger-baseline.json"),
                "sha256": sha256_file(BOARD / "state/card18-trigger-baseline.json"),
                "key_count": len(cur_keys),
                "keys": cur_keys,
                "matches_pinned_13_keys": bool(cur_keys == sorted(PINNED_BASELINE_KEYS)),
                "key_canonical_sha256": {k: sha256_text(canonical(BASELINE[k])) for k in cur_keys},
                "values": {k: BASELINE[k] for k in cur_keys},
            },
            "pack_baseline_snapshot": {
                "path": str(BOARD / "gates/CARD18-PROPOSAL-PACK-CURRENT.json"),
                "compiled_at_utc": PACK.get("compiled_at_utc"),
                "sha256_of_pack_file": sha256_file(BOARD / "gates/CARD18-PROPOSAL-PACK-CURRENT.json"),
                "key_count": len(snap_keys),
                "keys": snap_keys,
                "missing_keys_vs_current": missing_in_snapshot,
                "extra_keys_vs_current": extra_in_snapshot,
                "diff_keys_shared": diff_shared,
                "diff_details": diff_details,
                "stale_vs_current_state_baseline": bool(missing_in_snapshot or extra_in_snapshot or diff_shared),
            },
            "verdict": (
                "BOARD pack 的 baseline_snapshot 是 %s 編譯當時的快照（%d keys，缺 %s），在共用 key 上與現行 "
                "state/card18-trigger-baseline.json（%d keys）有 %d 個不同：%s。pack 快照較舊，不得當作現行 baseline "
                "或用來宣稱後續沒有觸發；以 state baseline 為準。"
            ) % (
                str(PACK.get("compiled_at_utc")), len(snap_keys), missing_in_snapshot,
                len(cur_keys), len(diff_shared), diff_shared,
            ),
            "live_recompute_vs_current_baseline": "NOT_EVALUATED_BY_THIS_BUILDER",
            "live_recompute_note": (
                "本 builder 依規定不 import、不呼叫 BOARD harness（trigger_baseline() 未執行）；"
                "『此刻實況重算 vs 現行 baseline』是否會產生 trigger，未由本檔評估。"
            ),
        },
        "card5_scheduled_wrapper_distinction": card5_block,
        "traps_and_board_discrepancies": [
            "BOARD pack 內 baseline_snapshot 只有 12 keys 且較舊（缺 formal_166_state），在 label_state、owner_dual_decision、review_seal_mismatch、soak_scaffold 四鍵與現行 13-key state baseline 不同；快照仍記著舊的 FAIL_CLOSED_RECEIPT_PRESENT mismatch，現行 baseline mismatches 已為空。",
            "baseline 的 card5_effective_state 不被 compare_trigger_baselines 比較；T18-FULL-ENFORCE 只偵測 card5_full_enforce_enabled 的 False→True 單向轉移，降回 false 不觸發。",
            "T18-DUAL-30D 只由日期門檻發射；label 檔 sha256 變更發的是 T18-LABEL-STATE，與 ledger condition 的字面描述（'or label state change'）對應到不同 trigger_id。",
            "T18-166 與 T18-OWNER-DUAL-DECISION 各由兩個比較餵同一個 trigger_id，dedupe 後 detail 只保留先命中的那一句。",
            "兩個日期門檻（2027-01-15T23:59:59+08:00、label_state.expires_at_utc）到期後，baseline 刷新無法阻止重複觸發：到期後每次執行都會重編並 append 一行事件。",
            "T18-INITIAL_BASELINE 與 T18-FORCED_TEST 不在 POLICY_TRIGGER_IDS_SUPPORTED（該集合固定 11 條），且 T18-INITIAL_BASELINE 觸發時不 append state/card18-trigger-events.jsonl。",
            "BOARD state/card18-trigger-events.jsonl 目前不存在（歷次執行皆 NO_TRIGGER）；BOARD 最新心跳 trigger_source=manual。",
            "BOARD MONITOR-REGISTRY 對 W-CARD18-PROPOSAL-DAILY 的 scheduler_binding：name 為 'BOARD W-CARD18-EXPIRY-DAILY'（與 watcher_name 'Board Card18 Proposal Trigger Watcher' 不一致），automation_id 與 W-EXPIRY-DAILY 的 scheduler_binding 相同，first_scheduled_heartbeat_observed=false；此綁定是否確實指向 Card18 trigger watcher 屬 UNVERIFIED（registry 內部命名與 ID 重複）。",
            "CARD5-GUARDRAIL-BINDING 的 run-W-CARD18-PROPOSAL-DAILY.ps1 → watcher_runner.py 只寫 CARD5_WATCHER_HEARTBEAT（kind=CARD5_WATCHER_HEARTBEAT/1），對 BOARD 呈請包只做唯讀 sha256 讀取，不呼叫 detect_triggers/run_watch；其 trigger_source=scheduled 不能當作 BOARD Card18 watcher 已排程觸發或已重編的證據。",
        ],
        "digest_scope": DIGEST_SCOPE,
    }
    return attach_digest(body)


def render_watcher_md(wj: dict) -> str:
    L = []
    L.append("# Card18 watcher 觸發事件清單（確定性查核，票57，%s）" % wj["claim_ceiling"])
    L.append("")
    L.append("- 對象：BOARD `W-CARD18-PROPOSAL-DAILY`（`harness/monitor.py --watcher W-CARD18-PROPOSAL-DAILY` → `harness/card18_proposal.py`）。本檔只讀 BOARD，不寫 BOARD、不執行 BOARD harness。")
    L.append("- ledger 有 11 條 policy `trigger_rules`（T18-*），與 `harness/card18_proposal.py` 的 `POLICY_TRIGGER_IDS_SUPPORTED` 集合 11/11 完全一致（`%s`）。" % str(wj["trigger_id_checks"]["ledger_equals_harness_policy_set"]))
    L.append("- 另有 2 條操作型 trigger：`T18-INITIAL_BASELINE`（無 baseline 時）、`T18-FORCED_TEST`（force 時）；兩者都不在 `POLICY_TRIGGER_IDS_SUPPORTED`。")
    L.append("- **watcher does not accept external event JSON（不接受外部事件 JSON）**：`detect_triggers()` 每次都 `base=_read(BASELINE)` 後即時重算 `cur=trigger_baseline()`，再 `compare_trigger_baselines(base, cur, now)`；`run_watch()` 只吃 `as_of`、`force`。手寫 event JSON 無效，唯一有效途徑是改動 baseline 所指真實檔案（或跨過日期門檻）。")
    L.append("- **CARD5 對照組不是證據**：`CARD5-GUARDRAIL-BINDING-2026-12-29` 的 scheduled wrapper 只呼叫 CARD5 `watcher_runner.py`，只寫 `CARD5_WATCHER_HEARTBEAT`（kind=`CARD5_WATCHER_HEARTBEAT/1`），對 BOARD 呈請包僅唯讀 sha256，不呼叫 `detect_triggers`／`run_watch`；BOARD registry 的 `first_scheduled_heartbeat_observed=false`。")
    L.append("- 現行 `state/card18-trigger-baseline.json` 為 %d keys；BOARD pack 內 `baseline_snapshot` 是較舊的 %d keys 快照（缺 `formal_166_state`），在 %d 個共用 key 上與現行 baseline 不同，不得當現行 baseline。" % (
        wj["baseline_snapshot_summary"]["current_state_baseline"]["key_count"],
        wj["baseline_snapshot_summary"]["pack_baseline_snapshot"]["key_count"],
        len(wj["baseline_snapshot_summary"]["pack_baseline_snapshot"]["diff_keys_shared"]),
    ))
    L.append("")
    L.append("## 11 條 policy trigger（ledger 順序，condition 逐字）")
    L.append("")
    L.append("| # | trigger_id | condition（ledger 逐字） | baseline 對應 | 日期門檻 | detail（harness） |")
    L.append("|---|---|---|---|---|---|")
    for e in wj["trigger_rules_policy"]:
        det = e["detection"]
        L.append("| %d | `%s` | %s | %s | %s | %s |" % (
            e["order"], e["trigger_id"], md_cell(e["condition_verbatim"]),
            md_cell(", ".join("`%s`" % a for a in det["baseline_anchors"])),
            md_cell(det["date_threshold"] or "—"),
            md_cell(" / ".join("`%s`" % x for x in det["detail_literals_in_harness"])),
        ))
    L.append("")
    L.append("## 操作型 trigger")
    L.append("")
    for e in wj["trigger_rules_operational"]:
        op = e["operational"]
        L.append("- `%s`（kind=%s、in_policy_trigger_ids_supported=false）" % (e["trigger_id"], e["kind"]))
        L.append("  - 何時發：%s" % op["fired_when"])
        L.append("  - detail 字串：%s（harness 內存在：%s）" % (", ".join("`%s`" % x for x in op["detail_literals"]), op["detail_literals_verified_in_harness"]))
        L.append("  - run_watch 效果：%s" % op["run_watch_effect"])
    L.append("")
    L.append("## 事件形狀")
    L.append("")
    L.append("- trigger 元素：`{\"trigger_id\": str, \"detail\": str}`")
    L.append("- `state/card18-trigger-events.jsonl` 追加行：`{\"at_utc\": str, \"triggers\": [{\"trigger_id\", \"detail\"}], \"recompiled\": true, \"pack_digest\": str}`（僅 `run_watch()` 在 meaningful 觸發時 append；目前該檔存在=%s）" % str(wj["event_shapes"]["trigger_events_jsonl_append_line"]["exists_now"]))
    L.append("- heartbeat `checks.watch`：`{\"action\": \"NO_TRIGGER|RECOMPILED_ON_TRIGGER|INITIAL_BASELINE_ONLY\", \"triggers\": [...], \"pack_digest\": str|null}`（本次觀測：action=`%s`、triggers=`%s`）" % (
        (wj["event_shapes"]["heartbeat_checks_watch"]["observed_now"] or {}).get("action"),
        (wj["event_shapes"]["heartbeat_checks_watch"]["observed_now"] or {}).get("triggers"),
    ))
    L.append("- `state/card18-proposal-state.json` 的 `last_triggers`：`list[str]`（本次觀測：`%s`）" % str(wj["event_shapes"]["proposal_state_last_triggers"]["observed_now"]))
    L.append("- 呈請包 `triggers_this_compile`：`list[{\"trigger_id\",\"detail\"}]` + `triggered: bool`（本次觀測：`%s`、triggered=`%s`）" % (
        wj["event_shapes"]["pack_triggers_this_compile"]["observed_now"]["triggers_this_compile"],
        wj["event_shapes"]["pack_triggers_this_compile"]["observed_now"]["triggered"],
    ))
    L.append("")
    L.append("## baseline 快照摘要（現行 13 keys vs pack 較舊 12-key 快照）")
    L.append("")
    L.append("- 現行 `state/card18-trigger-baseline.json`：%d keys、sha256 `%s`（與釘定的 13 keys 相符=%s）" % (
        wj["baseline_snapshot_summary"]["current_state_baseline"]["key_count"],
        wj["baseline_snapshot_summary"]["current_state_baseline"]["sha256"],
        str(wj["baseline_snapshot_summary"]["current_state_baseline"]["matches_pinned_13_keys"]),
    ))
    ps = wj["baseline_snapshot_summary"]["pack_baseline_snapshot"]
    L.append("- pack `baseline_snapshot`（compiled_at_utc `%s`）：%d keys、缺 `%s`、共用 key 差異 `%s`" % (
        ps["compiled_at_utc"], ps["key_count"], ps["missing_keys_vs_current"], ps["diff_keys_shared"]))
    L.append("- 判定：%s" % wj["baseline_snapshot_summary"]["verdict"])
    L.append("- `compare_trigger_baselines` 未比較的 baseline key：`%s`" % str(wj["baseline_keys_not_compared"]["baseline_keys_not_compared"]))
    L.append("- 實況重算比對：`%s`（本 builder 不執行 BOARD harness）" % wj["baseline_snapshot_summary"]["live_recompute_vs_current_baseline"])
    L.append("")
    L.append("## CARD5 scheduled wrapper 區分")
    L.append("")
    cb = wj["card5_scheduled_wrapper_distinction"]
    L.append("- `is_board_card18_trigger_recompile_watcher=false`、`is_evidence_of_board_recompile=false`、`first_scheduled_heartbeat_observed=false`（BOARD registry 綁定）、`board_registry_binding_first_scheduled_heartbeat_observed=%s`" % str(cb["board_registry_binding_first_scheduled_heartbeat_observed"]))
    L.append("- %s" % cb["first_scheduled_heartbeat_observed_note"])
    for r in cb["refs"]:
        L.append("- 參考檔 `%s`（sha256 `%s`）" % (r["path"], r["sha256"]))
        if "observed_kind" in r:
            L.append("  - 觀測：kind=`%s`、trigger_source=`%s`、scheduler_task=`%s`、has_checks_watch=`%s`、has_triggers=`%s`" % (
                r.get("observed_kind"), r.get("observed_trigger_source"), r.get("observed_scheduler_task"),
                r.get("observed_has_checks_watch"), r.get("observed_has_triggers")))
        else:
            for f in r.get("observed_facts", []):
                L.append("  - %s" % f)
    L.append("")
    L.append("## 陷阱與 BOARD 現況差異")
    L.append("")
    for t in wj["traps_and_board_discrepancies"]:
        L.append("- %s" % t)
    L.append("")
    L.append("## 機器副本")
    L.append("")
    L.append("- `WATCHER-TRIGGER-EVENTS.json`")
    L.append("- schema：`%s`" % wj["schema"])
    L.append("- generated_at_utc：`%s`（%s）" % (wj["generated_at_utc"], wj["generated_at_utc_semantics"]))
    L.append("- digest：`%s`" % wj["digest"])
    L.append("- 重算方式：載入 JSON → 移除鍵 `digest` → canonical JSON（`sort_keys=True, separators=(',', ':'), ensure_ascii=False`）→ sha256 hex → 前綴 `sha256:`。")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# Section 3: deterministic check receipt
# ---------------------------------------------------------------------------
def walk_forbidden_true(obj, hits: list, trail: str) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            here = trail + "/" + str(k)
            if k in FORBIDDEN_TRUE_KEYS and v is True:
                hits.append(here)
            walk_forbidden_true(v, hits, here)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk_forbidden_true(v, hits, trail + "/" + str(i))


def scan_py_source(root: Path):
    substr_hits = []
    import_hits = []
    files = sorted(root.rglob("*.py"))
    for p in files:
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for tok in SCAN_SUBSTRINGS:
            if tok in text:
                substr_hits.append({"file": str(p), "token_index": SCAN_SUBSTRINGS.index(tok)})
        for mod in SCAN_IMPORTS:
            if re.search(r"(?m)^\s*(?:import|from)\s+" + re.escape(mod) + r"\b", text):
                import_hits.append({"file": str(p), "module": mod})
    return files, substr_hits, import_hits


def build_receipt(wb: dict, wj: dict) -> dict:
    checks = []

    def chk(cid, ok, detail):
        checks.append({"id": cid, "ok": bool(ok), "detail": detail})

    # c01 primary BOARD sources
    primary = []
    all_ok = True
    for rel, pinned in BOARD_PRIMARY_PINS:
        got = sha256_file(BOARD / rel)
        m = bool(got == pinned)
        all_ok = all_ok and m
        primary.append({"rel": rel, "sha256": got, "pinned": pinned, "match": m})
    chk("c01_board_primary_sources_sha256_recomputed", all_ok,
        {"count": len(primary), "pinned_expected_from_truth_brief": 8, "pinned_expected_plus_md_tsv": len(primary), "sources": primary})

    # c02 secondary pinned + live sources recorded
    extra = []
    ok2 = True
    for rel, pinned in BOARD_PINNED_EXTRA:
        got = sha256_file(BOARD / rel)
        m = bool(got == pinned)
        ok2 = ok2 and m
        extra.append({"rel": rel, "sha256": got, "pinned": pinned, "match": m})
    live = []
    for rel in BOARD_LIVE_SOURCES:
        p = BOARD / rel
        live.append({"rel": rel, "exists": p.is_file(), "sha256": sha256_file(p)})
        ok2 = ok2 and p.is_file()
    c5refs = []
    for rel in CARD5_REF_SOURCES + CARD5_LIVE_SOURCES:
        p = CARD5 / rel
        c5refs.append({"rel": rel, "exists": p.is_file(), "sha256": sha256_file(p)})
        ok2 = ok2 and p.is_file()
    chk("c02_board_secondary_and_live_sources", ok2,
        {"pinned_extra": extra, "board_live_recorded_not_pinned": live, "card5_reference_files": c5refs})

    # c03 internal BOARD digests recompute
    internal = []
    ok3 = True
    for rel in [
        "gates/CARD18-PROPOSAL-PACK-CURRENT.json",
        "gates/CARD18-GATE-CRITERIA-DRAFT-9.json",
        "definition/CLAIM-WORDING-FREEZE.json",
        "ledger/CARD18-SUNF-ASSEMBLY-PROPOSAL-STANDING-AUTHORIZATION.json",
        "monitoring/MONITOR-REGISTRY.json",
    ]:
        d = read_json(BOARD / rel)
        claimed, calc, match = recompute_digest(d)
        ok3 = ok3 and match
        internal.append({"rel": rel, "claimed": claimed, "recomputed": calc, "match": match})
    chk("c03_board_internal_digests_recompute_match", ok3, {"digests": internal})

    # c04 pack gate_evaluation shape
    pack_met = [g["gate_id"] for g in PACK_GATES if g.get("met") is True]
    pack_ok = (
        len(PACK_GATES) == 9
        and [g["gate_id"] for g in PACK_GATES] == PINNED_GATE_IDS
        and len(pack_met) == 0
        and GE.get("all_gates_met") is False
        and GE.get("blocker_count") == 9
        and len(GE.get("blockers") or []) == 9
        and all((g.get("gate_blockers") or []) for g in PACK_GATES)
        and all(bool(g.get("name")) for g in PACK_GATES)
    )
    chk("c04_board_pack_gate_evaluation_met0_blocker9", pack_ok, {
        "gate_count": len(PACK_GATES),
        "gate_ids_in_order": [g["gate_id"] for g in PACK_GATES],
        "met_count_computed": len(pack_met),
        "blocker_count": GE.get("blocker_count"),
        "blockers_rows": len(GE.get("blockers") or []),
        "all_gates_met": GE.get("all_gates_met"),
        "blocker_strings_total": sum(len(g.get("gate_blockers") or []) for g in PACK_GATES),
    })

    # c05 writeback rows mirror BOARD
    wb_gates = wb["gates"]
    rows = []
    ok5 = len(wb_gates) == 9
    for g in wb_gates:
        bg = BOARD_GATE_BY_ID.get(g["gate_id"], {})
        m = {
            "gate_id": g["gate_id"] == bg.get("gate_id"),
            "name": g["name"] == bg.get("name"),
            "board_status_origin": g["board_status_origin"] == bg.get("current_status"),
            "board_met_origin": g["board_met_origin"] == bool(bg.get("met")),
            "board_gate_blockers_origin": g["board_gate_blockers_origin"] == list(bg.get("gate_blockers") or []),
            "recommended_threshold_verbatim": g["board_recommended_threshold_verbatim"] == bg.get("recommended_threshold"),
            "residual_carry_verbatim": g["board_residual_carry_verbatim"] == bg.get("residual_carry"),
        }
        ok5 = ok5 and all(m.values())
        rows.append({"gate_id": g["gate_id"], "match": m})
    ok5 = ok5 and [g["gate_id"] for g in wb_gates] == PINNED_GATE_IDS
    chk("c05_writeback_gate_ids_and_names_verbatim_match_board", ok5, {"rows": rows})

    # c06 writeback never MET
    wmet = [g["gate_id"] for g in wb_gates if g["writeback_met"] is not False]
    wstat_bad = [
        g["gate_id"] for g in wb_gates
        if g["writeback_status"] != g["board_status_origin"]
        or str(g["writeback_status"]).startswith("MET")
        or str(g["writeback_status"]) == "MET"
    ]
    ok6 = not wmet and not wstat_bad and all(str(g["writeback_status"]).startswith("NOT_MET_") for g in wb_gates)
    chk("c06_writeback_met_all_false_and_status_equals_board_origin", ok6, {
        "writeback_met_true_gate_ids": wmet,
        "status_mismatch_or_met_claim_gate_ids": wstat_bad,
        "writeback_status_by_gate": {g["gate_id"]: g["writeback_status"] for g in wb_gates},
    })

    # c07 no gate declared met
    ok7 = (
        wb["met_gate_ids"] == []
        and wb["nine_gate_met_list"] == []
        and wb["met_count"] == 0
        and wb["all_gates_met"] is False
        and wb["gate_count"] == 9
        and wb["blocker_count"] == 9
        and wb["unmet_gate_ids"] == PINNED_GATE_IDS
    )
    chk("c07_met_gate_ids_empty_and_counts_consistent", ok7, {
        "met_gate_ids": wb["met_gate_ids"],
        "nine_gate_met_list": wb["nine_gate_met_list"],
        "met_count": wb["met_count"],
        "all_gates_met": wb["all_gates_met"],
        "gate_count": wb["gate_count"],
        "blocker_count": wb["blocker_count"],
        "unmet_gate_ids": wb["unmet_gate_ids"],
    })

    # c08 honesty flags
    flags = {
        "claim_ceiling": wb["claim_ceiling"],
        "declared_claim_ceiling": wb["declared_claim_ceiling"],
        "card": wb["card"],
        "writeback_only_owner_bytes_untouched": wb["writeback_only_owner_bytes_untouched"],
        "not_an_assembly_authorization": wb["not_an_assembly_authorization"],
        "no_sunf_vnmce_claim": wb["no_sunf_vnmce_claim"],
        "gate_definition_unchanged": wb["gate_definition_unchanged"],
        "evidence_column_update_is_not_nine_gate_ready": wb["evidence_column_update_is_not_nine_gate_ready"],
        "evidence_column_update_is_not_assembly_authorization": wb["evidence_column_update_is_not_assembly_authorization"],
        "statement": wb["statement"],
        "generated_at_utc_equals_pack_compiled_at_utc": wb["generated_at_utc"] == PACK["compiled_at_utc"],
    }
    ok8 = (
        flags["claim_ceiling"] == "TEST_ENV_ONLY"
        and flags["declared_claim_ceiling"] == "DESIGN_ONLY"
        and flags["card"] == "CARD18"
        and flags["writeback_only_owner_bytes_untouched"] is True
        and flags["not_an_assembly_authorization"] is True
        and flags["no_sunf_vnmce_claim"] is True
        and flags["gate_definition_unchanged"] is True
        and flags["evidence_column_update_is_not_nine_gate_ready"] is True
        and flags["evidence_column_update_is_not_assembly_authorization"] is True
        and flags["statement"] == "evidence column update != nine gates ready != assembly authorization"
        and flags["generated_at_utc_equals_pack_compiled_at_utc"] is True
    )
    chk("c08_writeback_honesty_flags_and_ceilings", ok8, flags)

    # c09 blockers retained
    block_rows = []
    ok9 = True
    for g in wb_gates:
        origin = set(g["board_gate_blockers_origin"])
        now = set(g["new_blockers"])
        retained = sorted(origin - now)
        ok9 = ok9 and (not retained) and g["blockers_removed"] == [] and bool(g["new_blockers"])
        block_rows.append({
            "gate_id": g["gate_id"],
            "board_blockers": len(origin),
            "new_blockers": len(now),
            "removed": retained,
        })
    chk("c09_no_board_blocker_removed", ok9, {"rows": block_rows})

    # c10 new_evidence_refs exist and are ticket-relative
    ref_rows = []
    ok10 = True
    for g in wb_gates:
        for r in g["new_evidence_refs"]:
            pr = Path(r)
            bad = pr.is_absolute() or (".." in pr.parts) or (":" in r)
            exists = (TICKET / r).is_file()
            ok10 = ok10 and exists and not bad
            ref_rows.append({"gate_id": g["gate_id"], "ref": r, "exists": exists, "bad_path": bad})
    ok10 = ok10 and len(ref_rows) > 0
    chk("c10_new_evidence_refs_all_exist", ok10, {"checked": len(ref_rows), "refs": ref_rows})

    # c11 pending refs are absent and separated
    pend_rows = []
    ok11 = True
    for g in wb_gates:
        overlap = sorted(set(g["new_evidence_refs"]) & set(g["pending_evidence_refs"]))
        ok11 = ok11 and not overlap
        for r in g["pending_evidence_refs"]:
            exists = (TICKET / r).is_file()
            ok11 = ok11 and not exists
            pend_rows.append({"gate_id": g["gate_id"], "ref": r, "exists_now": exists, "also_in_new_refs": r in g["new_evidence_refs"]})
    union_pending = sorted({r for g in wb_gates for r in g["pending_evidence_refs"]})
    ok11 = ok11 and sorted(wb["pending_refs"]) == union_pending
    chk("c11_pending_refs_absent_and_not_mixed_into_new_refs", ok11, {
        "pending_count": len(pend_rows),
        "pending_refs": wb["pending_refs"],
        "rows": pend_rows,
    })

    # c12 writeback on-disk digest recompute
    wb_disk = read_json(WB_JSON)
    c, calc, m12 = recompute_digest(wb_disk)
    chk("c12_writeback_digest_recomputes_from_disk", m12, {"claimed": c, "recomputed": calc})

    # c13 writeback md required sentences
    wb_md_text = read_text(WB_MD) if WB_MD.is_file() else ""
    need_sentences = [
        "evidence column update != nine gates ready != assembly authorization",
        "all_gates_met=false; 0/9 met; 9 blockers remain",
    ]
    gate_rows_in_md = sum(1 for gid in PINNED_GATE_IDS if ("| `%s` |" % gid) in wb_md_text)
    ok13 = WB_MD.is_file() and all(s in wb_md_text for s in need_sentences) and gate_rows_in_md >= 9
    chk("c13_writeback_md_contains_required_honesty_sentences", ok13, {
        "md_exists": WB_MD.is_file(),
        "sentences_present": {s: (s in wb_md_text) for s in need_sentences},
        "gate_rows_found": gate_rows_in_md,
    })

    # c14 forbidden true keys
    hits = []
    scanned = []
    for p in [WB_JSON, WJ_JSON]:
        d = read_json(p)
        walk_forbidden_true(d, hits, p.name)
        scanned.append({"file": p.name, "scope": "on_disk"})
    walk_forbidden_true({k: v for k, v in wb.items() if k != "digest"}, hits, "WRITEBACK_IN_MEMORY")
    walk_forbidden_true({k: v for k, v in wj.items() if k != "digest"}, hits, "WATCHER_IN_MEMORY")
    receipt_probe = {"schema": SCHEMA_RC, "overall_ok": checks_so_far_ok(checks), "checks": checks}
    walk_forbidden_true(receipt_probe, hits, "RECEIPT_IN_MEMORY")
    scanned.append({"file": RC_JSON.name, "scope": "in_memory_probe_before_digest"})
    chk("c14_no_forbidden_key_true_in_card18_json", not hits, {
        "forbidden_keys_checked": FORBIDDEN_TRUE_KEYS,
        "hits": hits,
        "scanned": scanned,
    })

    # c15 forbidden claim wording in card18 markdown
    forbidden_phrases = [str(x) for x in (CLAIM_FREEZE.get("forbidden_always") or [])]
    phrase_hits = []
    md_files = [WB_MD, WJ_MD]
    for p in md_files:
        txt = (read_text(p) if p.is_file() else "").lower()
        for ph in forbidden_phrases:
            if ph.lower() in txt:
                phrase_hits.append({"file": p.name, "phrase": ph})
    chk("c15_no_forbidden_claim_wording_in_card18_markdown", not phrase_hits and len(forbidden_phrases) > 0, {
        "forbidden_phrases_checked": forbidden_phrases,
        "hits": phrase_hits,
        "files": [p.name for p in md_files],
    })

    # c16 trigger ids 11/11 vs harness POLICY_TRIGGER_IDS_SUPPORTED
    ledger_ids = [r.get("trigger_id") for r in (LEDGER.get("trigger_rules") or [])]
    wj_policy_ids = [e["trigger_id"] for e in wj["trigger_rules_policy"]]
    ok16 = (
        len(ledger_ids) == 11
        and sorted(ledger_ids) == sorted(HARNESS_POLICY_IDS)
        and len(HARNESS_POLICY_IDS) == 11
        and wj_policy_ids == ledger_ids
        and sorted(wj_policy_ids) == sorted(PINNED_POLICY_TRIGGER_IDS)
    )
    chk("c16_policy_trigger_ids_11_of_11_match_harness", ok16, {
        "ledger_ids_in_order": ledger_ids,
        "harness_policy_ids_supported": sorted(HARNESS_POLICY_IDS),
        "watcher_json_policy_ids_in_order": wj_policy_ids,
        "count": len(wj_policy_ids),
    })

    # c17 conditions verbatim + source sha/pointer
    cond_rows = []
    ok17 = True
    ledger_sha_now = sha256_file(BOARD / "ledger/CARD18-SUNF-ASSEMBLY-PROPOSAL-STANDING-AUTHORIZATION.json")
    for i, e in enumerate(wj["trigger_rules_policy"]):
        rule = (LEDGER.get("trigger_rules") or [])[i]
        m = (
            e["condition_verbatim"] == rule.get("condition")
            and e["description_verbatim"] == rule.get("condition")
            and e["policy_source_sha256"] == ledger_sha_now
            and e["policy_source_json_pointer"] == "/trigger_rules/%d" % i
            and e["title"] is None
            and e["in_policy_trigger_ids_supported"] is True
            and e["order"] == i + 1
        )
        ok17 = ok17 and m
        cond_rows.append({"trigger_id": e["trigger_id"], "verbatim_match": e["condition_verbatim"] == rule.get("condition"), "sha_match": e["policy_source_sha256"] == ledger_sha_now, "pointer": e["policy_source_json_pointer"], "title_is_null": e["title"] is None})
    chk("c17_trigger_conditions_verbatim_and_source_pinned", ok17, {"rows": cond_rows})

    # c18 detections verified from harness
    det_rows = []
    ok18 = True
    for e in wj["trigger_rules_policy"]:
        det = e["detection"]
        roots = det["baseline_anchor_root_keys"]
        roots_in_src = all(r in COMPARE_SRC for r in roots)
        roots_in_baseline = all(r in BASELINE for r in roots)
        m = det["verified_from_harness"] and roots_in_src and roots_in_baseline and det["detail_literals_verified_in_harness"]
        ok18 = ok18 and m
        det_rows.append({
            "trigger_id": e["trigger_id"],
            "anchors": det["baseline_anchors"],
            "roots_in_harness_compare_fn": roots_in_src,
            "roots_in_current_baseline": roots_in_baseline,
            "details_in_harness": det["detail_literals_verified_in_harness"],
            "verified": m,
        })
    date_consts_ok = (
        ("DEFERRAL_DUE = \"%s\"" % DEFERRAL_DUE_LITERAL) in HARNESS_SRC
        and ("DUAL_30D_FALLBACK = \"%s\"" % DUAL_FALLBACK_LITERAL) in HARNESS_SRC
    )
    ok18 = ok18 and date_consts_ok
    chk("c18_trigger_detections_verified_against_harness_source", ok18, {
        "rows": det_rows,
        "date_constants_present": {
            "DEFERRAL_DUE=%s" % DEFERRAL_DUE_LITERAL: ("DEFERRAL_DUE = \"%s\"" % DEFERRAL_DUE_LITERAL) in HARNESS_SRC,
            "DUAL_30D_FALLBACK=%s" % DUAL_FALLBACK_LITERAL: ("DUAL_30D_FALLBACK = \"%s\"" % DUAL_FALLBACK_LITERAL) in HARNESS_SRC,
        },
    })

    # c19 operational triggers
    ops = wj["trigger_rules_operational"]
    ops_ok = (
        [o["trigger_id"] for o in ops] == ["T18-INITIAL_BASELINE", "T18-FORCED_TEST"]
        and all(o["in_policy_trigger_ids_supported"] is False for o in ops)
        and all(o["operational"]["detail_literals_verified_in_harness"] for o in ops)
        and len(wj["trigger_rules_policy"]) + len(ops) == 13
        and [e["order"] for e in wj["trigger_entries_ordered"]] == list(range(1, 14))
    )
    chk("c19_operational_triggers_documented_and_not_in_policy_set", ops_ok, {
        "operational_ids": [o["trigger_id"] for o in ops],
        "detail_literals_verified": {o["trigger_id"]: o["operational"]["detail_literals_verified_in_harness"] for o in ops},
        "policy_count": len(wj["trigger_rules_policy"]),
        "entries_total": len(wj["trigger_entries_ordered"]),
    })

    # c20 baseline 13 keys
    cur_keys = sorted(BASELINE.keys())
    ok20 = cur_keys == sorted(PINNED_BASELINE_KEYS) and len(cur_keys) == 13
    chk("c20_baseline_exactly_13_pinned_keys", ok20, {"key_count": len(cur_keys), "keys": cur_keys, "pinned": sorted(PINNED_BASELINE_KEYS)})

    # c21 snapshot diff recorded and accurate
    snap = PACK.get("baseline_snapshot") or {}
    computed_diff = [k for k in cur_keys if k in snap and BASELINE.get(k) != snap.get(k)]
    computed_missing = [k for k in cur_keys if k not in snap]
    bss = wj["baseline_snapshot_summary"]
    pss = bss["pack_baseline_snapshot"]
    ok21 = (
        pss["diff_keys_shared"] == computed_diff
        and pss["missing_keys_vs_current"] == computed_missing
        and pss["key_count"] == len(snap)
        and pss["stale_vs_current_state_baseline"] is True
        and sorted(pss["diff_details"].keys()) == computed_diff
        and bss["current_state_baseline"]["key_count"] == 13
    )
    chk("c21_baseline_snapshot_staleness_and_diff_recorded", ok21, {
        "current_key_count": len(cur_keys),
        "pack_snapshot_key_count": len(snap),
        "computed_diff_shared_keys": computed_diff,
        "computed_missing_in_snapshot": computed_missing,
        "recorded": {"diff_keys_shared": pss["diff_keys_shared"], "missing_keys_vs_current": pss["missing_keys_vs_current"], "stale": pss["stale_vs_current_state_baseline"]},
    })

    # c22 unused baseline key derived from harness text
    computed_unused = [k for k in cur_keys if k not in COMPARE_SRC]
    ok22 = wj["baseline_keys_not_compared"]["baseline_keys_not_compared"] == computed_unused and computed_unused == ["card5_effective_state"]
    chk("c22_baseline_key_not_compared_identified", ok22, {
        "computed_unused_keys": computed_unused,
        "recorded_unused_keys": wj["baseline_keys_not_compared"]["baseline_keys_not_compared"],
        "compared_keys": wj["baseline_keys_not_compared"]["baseline_keys_compared_by_compare_trigger_baselines"],
    })

    # c23 external event json not accepted statement + evidence
    ev = wj["watcher_does_not_accept_external_event_json"]
    ok23 = (
        ev["is_true"] is True
        and all(bool(v) for v in ev["harness_evidence"].values())
        and "does not accept" in ev["statement"]
    )
    chk("c23_watcher_does_not_accept_external_event_json", ok23, {
        "is_true": ev["is_true"],
        "harness_evidence": ev["harness_evidence"],
    })

    # c24 card5 wrapper distinction
    cb = wj["card5_scheduled_wrapper_distinction"]
    c5_kind = cb["refs"][2].get("observed_kind")
    c5_checks = cb["refs"][2]
    reg_bind = (wj["sources"]["monitor_registry"]["card18_watcher_entry"].get("scheduler_binding") or {})
    ok24 = (
        cb["is_board_card18_trigger_recompile_watcher"] is False
        and cb["is_evidence_of_board_recompile"] is False
        and cb["first_scheduled_heartbeat_observed"] is False
        and reg_bind.get("first_scheduled_heartbeat_observed") is False
        and c5_kind == "CARD5_WATCHER_HEARTBEAT"
        and cb["refs"][0]["calls_detect_triggers"] is False
        and cb["refs"][0]["mentions_triggers_state_jsonl"] is False
        and cb["refs"][1]["invokes_card5_watcher_runner"] is True
        and cb["refs"][1]["invokes_board_harness"] is False
        and c5_checks.get("observed_has_checks_watch") is False
    )
    chk("c24_card5_wrapper_is_not_board_card18_trigger_evidence", ok24, {
        "card5_heartbeat_kind": c5_kind,
        "card5_heartbeat_trigger_source": c5_checks.get("observed_trigger_source"),
        "card5_heartbeat_scheduler_task": c5_checks.get("observed_scheduler_task"),
        "board_registry_binding": {
            "name": reg_bind.get("name"),
            "automation_id": reg_bind.get("automation_id"),
            "status": reg_bind.get("status"),
            "first_scheduled_heartbeat_observed": reg_bind.get("first_scheduled_heartbeat_observed"),
        },
        "board_heartbeat_latest_trigger_source": wj["sources"]["board_heartbeat_latest"].get("trigger_source"),
        "flags": {
            "is_board_card18_trigger_recompile_watcher": cb["is_board_card18_trigger_recompile_watcher"],
            "is_evidence_of_board_recompile": cb["is_evidence_of_board_recompile"],
            "first_scheduled_heartbeat_observed": cb["first_scheduled_heartbeat_observed"],
        },
    })

    # c25 watcher json digest from disk
    wj_disk = read_json(WJ_JSON)
    c25, calc25, m25 = recompute_digest(wj_disk)
    chk("c25_watcher_trigger_events_digest_recomputes_from_disk", m25, {"claimed": c25, "recomputed": calc25})

    # c26 watcher md required lines
    wj_md_text = read_text(WJ_MD) if WJ_MD.is_file() else ""
    need_tokens = list(PINNED_POLICY_TRIGGER_IDS) + [
        "T18-INITIAL_BASELINE", "T18-FORCED_TEST", "CARD5_WATCHER_HEARTBEAT",
        "first_scheduled_heartbeat_observed=false", "does not accept",
    ]
    missing_tokens = [t for t in need_tokens if t not in wj_md_text]
    ok26 = WJ_MD.is_file() and not missing_tokens
    chk("c26_watcher_md_contains_required_sections_and_ids", ok26, {
        "md_exists": WJ_MD.is_file(),
        "missing_tokens": missing_tokens,
        "tokens_checked": len(need_tokens),
    })

    # c27 python source constraint scan (card18 + whole ticket)
    c18_files, c18_sub, c18_imp = scan_py_source(OUT_DIR)
    tk_files, tk_sub, tk_imp = scan_py_source(TICKET)
    ok27 = (not c18_sub) and (not c18_imp) and (not tk_sub) and (not tk_imp)
    chk("c27_python_source_constraint_scan", ok27, {
        "card18_py_files": [str(p) for p in c18_files],
        "card18_substring_hits": c18_sub,
        "card18_import_hits": c18_imp,
        "ticket_py_file_count": len(tk_files),
        "ticket_substring_hits": tk_sub,
        "ticket_import_hits": tk_imp,
        "tokens_scanned": len(SCAN_SUBSTRINGS) + len(SCAN_IMPORTS),
        "note": "tokens are assembled from fragments inside the builder so the builder itself never contains them literally",
    })

    # c28 no pem/key files under card18
    bad_files = []
    for p in sorted(OUT_DIR.rglob("*")):
        if p.is_file() and p.suffix.lower() in (".pem", ".key"):
            bad_files.append(str(p))
    chk("c28_no_pem_or_key_files_in_card18", not bad_files, {"hits": bad_files, "dir": str(OUT_DIR)})

    # c29 outputs confined to card18
    produced = []
    confined = True
    for p in [BUILDER_PATH, WB_JSON, WB_MD, WJ_JSON, WJ_MD]:
        inside_ok = inside(p, OUT_DIR)
        confined = confined and inside_ok
        produced.append({"path": str(p), "inside_card18": inside_ok, "exists": p.is_file(), "sha256": sha256_file(p)})
    confined = confined and inside(OUT_DIR, TICKET) and inside(TICKET, SWNF_ROOT)
    chk("c29_all_outputs_confined_to_card18", confined, {"outputs": produced, "receipt_path": str(RC_JSON)})

    # c30 time anchor deterministic
    ok30 = (
        wb["generated_at_utc"] == PACK["compiled_at_utc"]
        and wj["generated_at_utc"] == PACK["compiled_at_utc"]
        and wb["generated_at_utc"] == wj["generated_at_utc"]
    )
    chk("c30_timestamps_are_deterministic_anchor_not_wallclock", ok30, {
        "anchor": PACK["compiled_at_utc"],
        "writeback_generated_at_utc": wb["generated_at_utc"],
        "watcher_generated_at_utc": wj["generated_at_utc"],
        "anchored_to": "BOARD CARD18-PROPOSAL-PACK-CURRENT.json compiled_at_utc",
    })

    passed = sum(1 for c in checks if c["ok"])
    failed = len(checks) - passed
    body = {
        "schema": SCHEMA_RC,
        "card": "CARD18",
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": DECLARED_CLAIM_CEILING,
        "generated_at_utc": ANCHOR_UTC,
        "generated_at_utc_semantics": ANCHOR_NOTE,
        "purpose": "由 card18/build_card18_writeback.py 內的唯讀確定性檢查產生；只重算、只比對，不寫 BOARD、不改任何門定義。",
        "builder": {
            "path": str(BUILDER_PATH),
            "sha256": sha256_file(BUILDER_PATH),
            "stdlib_only": True,
            "imports": sorted(re.findall(r"(?m)^import\s+([A-Za-z0-9_]+)", read_text(BUILDER_PATH))),
            "spawns_external_program": False,
            "reads_only_outside_writable_dir": True,
            "writes_only_under": str(OUT_DIR),
        },
        "overall_ok": bool(failed == 0),
        "checks_total": len(checks),
        "checks_passed": passed,
        "checks_failed": failed,
        "checks": checks,
        "artifacts": [
            {"name": WB_JSON.name, "sha256": sha256_file(WB_JSON), "digest": wb["digest"], "bytes": WB_JSON.stat().st_size},
            {"name": WB_MD.name, "sha256": sha256_file(WB_MD), "bytes": WB_MD.stat().st_size},
            {"name": WJ_JSON.name, "sha256": sha256_file(WJ_JSON), "digest": wj["digest"], "bytes": WJ_JSON.stat().st_size},
            {"name": WJ_MD.name, "sha256": sha256_file(WJ_MD), "bytes": WJ_MD.stat().st_size},
        ],
        "not_covered_here": [
            "byte-identical rerun across two builder invocations (verified outside by the worker comparing sha256 of both runs; the builder itself cannot observe its own determinism)",
            "BOARD harness behaviour at run time (builder never executes BOARD harness)",
            "truth of ticket evidence content other than file existence and sha256",
        ],
        "digest_scope": DIGEST_SCOPE,
    }
    return attach_digest(body)


def checks_so_far_ok(checks) -> bool:
    return all(c["ok"] for c in checks)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    if not inside(OUT_DIR, TICKET):
        print(json.dumps({"ok": False, "error": "OUT_DIR_NOT_UNDER_TICKET"}, ensure_ascii=False))
        return 2
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    wb = build_writeback()
    write_text_lf(WB_JSON, dump_json(wb))
    write_text_lf(WB_MD, render_writeback_md(wb))

    wj = build_watcher_events()
    write_text_lf(WJ_JSON, dump_json(wj))
    write_text_lf(WJ_MD, render_watcher_md(wj))

    rc = build_receipt(wb, wj)
    write_text_lf(RC_JSON, dump_json(rc))

    summary = {
        "ok": bool(rc["overall_ok"]),
        "checks_total": rc["checks_total"],
        "checks_passed": rc["checks_passed"],
        "checks_failed": rc["checks_failed"],
        "failed_check_ids": [c["id"] for c in rc["checks"] if not c["ok"]],
        "artifacts": {
            WB_JSON.name: sha256_file(WB_JSON),
            WB_MD.name: sha256_file(WB_MD),
            WJ_JSON.name: sha256_file(WJ_JSON),
            WJ_MD.name: sha256_file(WJ_MD),
            RC_JSON.name: sha256_file(RC_JSON),
        },
        "gate_writeback": {
            g["gate_id"]: {"change": g["writeback_change"], "status": g["writeback_status"], "met": g["writeback_met"]}
            for g in wb["gates"]
        },
        "pending_refs": wb["pending_refs"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if rc["overall_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
