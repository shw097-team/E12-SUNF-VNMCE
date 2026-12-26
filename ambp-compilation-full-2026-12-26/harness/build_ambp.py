#!/usr/bin/env python3
"""Build the full-scope AMBP compilation package for SUNF and E12-KAF.

This script is deterministic and read-only with respect to its authoritative
inputs.  It writes only inside its own session directory.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
WORKSPACE = REPO.parent

GLOBAL = REPO / "global-integration-audit-2026-12-25"
ADMISSION = REPO / "ambp-compilation-admission-2026-12-25"
E12PRIOR = REPO / "e12-cre-kaf-blueprint-2026-12-25"
UPGRADE = WORKSPACE / "AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23"

SUNF_V4 = GLOBAL / "deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md"
E12_V2 = GLOBAL / "deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md"
SUNF_ANNEX = GLOBAL / "deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md"
E12_ANNEX = GLOBAL / "deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md"
CANONICAL_PLAN = UPGRADE / "deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md"
CONTRACT_V2 = GLOBAL / "deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json"
T16 = GLOBAL / "deliverables/remediation/sunf-16-contract-traceability.json"
T24 = GLOBAL / "deliverables/remediation/sunf-24-invariant-traceability.json"
T12 = GLOBAL / "deliverables/remediation/SUNF-12-EVENT-TRACEABILITY.json"
GAP = GLOBAL / "deliverables/GAP_REMEDIATION_LEDGER.json"
HOLDS = GLOBAL / "deliverables/remediation/OPEN_HOLD_REGISTER.json"
TOOLS = GLOBAL / "deliverables/remediation/tool-technology-coverage-matrix.json"
ADMIN_AUTH = ADMISSION / "control/OWNER_AUTHORIZATION.json"
REVIEW_V3 = GLOBAL / "research/lanes/fresh_review/fresh_review_v3.json"

E12_REQ_PRIOR = E12PRIOR / "deliverables/requirements.json"
E12_WP_PRIOR = E12PRIOR / "deliverables/work-packages.json"
E12_GOALS_PRIOR = E12PRIOR / "deliverables/goals.json"
E12_CRS_PRIOR = E12PRIOR / "deliverables/unresolved-crs.json"
REQ_REMED = GLOBAL / "deliverables/remediation/requirements_remediated.json"
WP_REMED = GLOBAL / "deliverables/remediation/work-packages-remediated.json"
GOALS_REMED = GLOBAL / "deliverables/remediation/goals-remediated.json"
ACCEPT_REMED = GLOBAL / "deliverables/remediation/acceptance-register.json"
INTENT_REMED = GLOBAL / "deliverables/remediation/intent-traceability-remediated.json"
ADR_RECON = GLOBAL / "deliverables/remediation/CANONICAL_ADR_RECONCILIATION.json"

CORE_SOURCES = [
    "source/SUNF-VNMCE V2.0-HMGF_討論.md",
    "source/E12-CRE V2.0 x E12-KAF_討論.md",
    "source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md",
    "source/12-EDD_12經統一工程解碼字典_藍圖.md",
    "source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md",
    "source/HQMCF-QFC V7.0-MCF_藍圖.md",
]


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def load_json(p: Path) -> Any:
    return json.loads(p.read_text(encoding="utf-8-sig"))


def write_json(p: Path, obj: Any) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def ws_rel(p: Path) -> str:
    try:
        return p.resolve().relative_to(WORKSPACE.resolve()).as_posix()
    except ValueError:
        return p.resolve().as_posix()


def source_entry(id_: str, p: Path, role: str, basis: str) -> dict[str, Any]:
    if not p.is_file():
        raise FileNotFoundError(f"source missing: {p}")
    raw = p.read_bytes()
    text = raw.decode("utf-8-sig", errors="replace")
    return {
        "id": id_,
        "workspace_relative_path": ws_rel(p),
        "bytes": len(raw),
        "lines": len(text.splitlines()),
        "sha256": sha_bytes(raw),
        "role": role,
        "basis": basis,
    }


def esc_cell(value: Any) -> str:
    text = str(value).replace("\r", " ").replace("\n", "<br>").replace("|", "\\|")
    return text.strip()


def md_table(headers: list[str], rows: list[list[Any]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(esc_cell(c) for c in row) + " |")
    return "\n".join(out)


def bullet_list(items: list[str]) -> str:
    return "\n".join(f"- {x}" for x in items)


def id_range(req_ids: list[str]) -> str:
    if not req_ids:
        return ""
    return req_ids[0] if len(req_ids) == 1 else f"{req_ids[0]}..{req_ids[-1]}"


def source_manifest() -> dict[str, Any]:
    authorities = [
        ("SUNF-V4-PRIMARY", SUNF_V4, "admitted_primary_blueprint", "Owner-authorized AMBP compilation primary"),
        ("E12-V2-PRIMARY", E12_V2, "admitted_primary_blueprint", "Owner-authorized AMBP compilation primary"),
        ("SUNF-V4-ANNEX", SUNF_ANNEX, "normative_annex", "admitted normative overlay"),
        ("E12-V2-ANNEX", E12_ANNEX, "normative_annex", "admitted normative overlay"),
        ("CANONICAL-PLAN-UPGRADED", CANONICAL_PLAN, "skeleton_canonical_plan", "user-designated contract skeleton"),
        ("STRICT-CONTRACT-V2", CONTRACT_V2, "strict_contract_schema", "18 definitions / 18 examples"),
        ("SUNF-16-CONTRACT-TRACE", T16, "traceability_input", "16 contracts"),
        ("SUNF-24-INVARIANT-TRACE", T24, "traceability_input", "24 invariants"),
        ("SUNF-12-EVENT-TRACE", T12, "traceability_input", "12 events"),
        ("GAP-LEDGER-98", GAP, "residual_gap_ledger", "98 raw gaps; 30 partial residual holds"),
        ("OPEN-HOLD-12", HOLDS, "open_hold_register", "12 OPEN_HOLD classes"),
        ("TOOL-MATRIX-167", TOOLS, "tool_coverage_matrix", "167 named tools/technologies/workflows/open-source items"),
        ("OWNER-AMBP-ADMISSION", ADMIN_AUTH, "owner_authorization_record", "admitted AMBP compilation inputs"),
        ("FRESH-REVIEW-V3", REVIEW_V3, "prior_independent_review_receipt", "ACCEPT 0 blocking on admitted v4/v2"),
    ]
    derived = [
        ("E12-REQUIREMENTS-PRIOR", E12_REQ_PRIOR, "derived_input_reused_validated", "34 E12-KAF requirements"),
        ("E12-WORKPACKAGES-PRIOR", E12_WP_PRIOR, "derived_input_reused_validated", "20 KAF work packages"),
        ("E12-GOALS-PRIOR", E12_GOALS_PRIOR, "derived_input_reused_validated", "8 KAF goals"),
        ("E12-CRS-PRIOR", E12_CRS_PRIOR, "derived_input_reused_validated", "12 unresolved CRs"),
        ("GLOBAL-REQUIREMENTS", REQ_REMED, "derived_input_reused_validated", "16 remediated requirements"),
        ("GLOBAL-WORKPACKAGES", WP_REMED, "derived_input_reused_validated", "12 remediation work packages"),
        ("GLOBAL-GOALS", GOALS_REMED, "derived_input_reused_validated", "8 remediated goals"),
        ("GLOBAL-ACCEPTANCE", ACCEPT_REMED, "derived_input_reused_validated", "16 acceptance records"),
        ("GLOBAL-INTENT-TRACE", INTENT_REMED, "derived_input_reused_validated", "16 intent trace rows"),
        ("ADR-RECONCILIATION", ADR_RECON, "derived_input_reused_validated", "20 ADR reconciliation classes"),
    ]
    entries = [source_entry(*x) for x in authorities]
    entries += [source_entry(*x) for x in derived]
    for i, rel in enumerate(CORE_SOURCES, 1):
        entries.append(
            source_entry(
                f"CORE-SOURCE-{i:02d}",
                WORKSPACE / rel,
                "transitive_original_source_read_only",
                "authority source; read-only; not executed",
            )
        )
    return {
        "schema_version": 1,
        "kind": "AMBP_FULL_COMPILATION_SOURCE_MANIFEST",
        "generated_at": "2026-12-26T00:00:00+08:00",
        "claim_scope": "TEST_ENV_ONLY",
        "note": "Hashes are computed from actual bytes. Workspace-relative paths are portable only within the authorized workspace.",
        "authority_inputs": entries[: len(authorities)],
        "derived_reused_inputs": entries[len(authorities) : len(authorities) + len(derived)],
        "transitive_original_sources": entries[len(authorities) + len(derived) :],
        "entry_count": len(entries),
        "total_bytes": sum(e["bytes"] for e in entries),
    }


TURNS = [
    {
        "id": "U01",
        "speaker": "Owner",
        "role": "explicit",
        "blocking": True,
        "text": "你必須先讀取「新版《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》&《E12-CRE × E12-KAF_工程整合藍圖》」SESSION的HANDOFF，**以新版《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》&《E12-CRE × E12-KAF_工程整合藍圖》為上位藍圖，**參考《CANONICAL PLAN｜E12-CRE V2.0 × E12-KAF × SUNF-VNMCE V2.0-HMGF 全域工程整合方案（v2.0-upgraded）》為**主契約為骨架，並依照「用戶現況、原始意圖、設計原意、需求、目標」，最後進行「SUNF-VNMCE V2.0-HMGF AMBP」&「E12-CRE × E12-KAF AMBP」的完整全量編寫製作，並進行自檢修補。**",
    },
    {
        "id": "U02",
        "speaker": "Owner",
        "role": "explicit",
        "blocking": True,
        "text": "你必須先對本次任務設置可用的「goal 、PLAN、 任務清單」**。**",
    },
    {
        "id": "U03",
        "speaker": "Owner",
        "role": "explicit",
        "blocking": True,
        "text": "AMBP不可直接縮小施工範圍或切片，而是要求在施工LOOP內分施工階段，但最終必須要求是完整全量的版本被落地實作施工。",
    },
    {
        "id": "U04",
        "speaker": "Owner",
        "role": "explicit",
        "blocking": True,
        "text": "你必須啟用「多子代理併行協作+ \"AES、AES-CKRS、AES-PA-ASES Blueprint Compiler \" + 完整對應工具鏈」。",
    },
    {
        "id": "U05",
        "speaker": "Owner",
        "role": "explicit",
        "blocking": True,
        "text": "你必須以「JIT orchestration +HARNESS + LOOP+動態DAG」，對「goal 、PLAN、 任務清單」進行自動化「 編制升級AMBP→檢測/審查/檢查 → 研究 → RCA → 修補 → 回歸 → 驗收」，直到完成任務目標、任務清單。",
    },
    {
        "id": "U06",
        "speaker": "Owner",
        "role": "explicit",
        "blocking": True,
        "text": "你必須對交付物(新版AMBP)進行對應且必須的「原意保真審查；破壞性缺漏測試；來源反向檢查；整合/升級回歸審查；飄移審查；需求覆蓋審查；全部「工具、技術、選型、工作流、開源項目」的覆蓋度&具名&防降級審查；落地可行性檢查；全系統單一單人Owner；Native E2E 自主執行閉環；適合無人值守高自動化執行；內部衝突；各種阻斷；鏈路問題；治理過重 」的完整「可行/可達成性、檢測、檢查、修補」，最後產出完整可執行、可直接進入實作施工的修補升級新版定案「AMBP」。",
    },
    {
        "id": "U07",
        "speaker": "Owner",
        "role": "explicit",
        "blocking": True,
        "text": "授權你使用本地「@LOCAL_CREDENTIAL_REF@」憑證，將執行過程的內容、證據、產物和交付上推到\"執行目標\"的REPO，供外部AI 和工程團隊可以參照REPO進行後續開發。本次任務執行過程的產物，必須分別妥善放在「@WORKSPACE@」。",
        "public_redaction": "Local credential path and absolute workspace path replaced with @LOCAL_CREDENTIAL_REF@ and @WORKSPACE@ for public-repo hygiene; semantic directive preserved.",
    },
    {
        "id": "U08",
        "speaker": "Owner",
        "role": "explicit",
        "blocking": True,
        "text": "用戶預授權，對於進行「檢測、檢查、修補」後產出的修補升級新版**AMBP** **，直接升格/授權/宣達為「主用 + 可執行施工」。**",
    },
    {
        "id": "U09",
        "speaker": "Owner",
        "role": "explicit",
        "blocking": True,
        "text": "必須收到獨立審查通知，沒問題了才可以結案。",
    },
    {
        "id": "I01",
        "speaker": "assistant",
        "role": "inferred",
        "text": "以既有 v4/v2 已受審 bytes、ANSI/UTF-8 JSON/Markdown/SQLite 本地可重算證據、六成員 Blueprint Compiler bundle、CKRS JIT 與 fresh-context 獨立審查組成可維持的編譯閉環。",
        "refs": ["U01", "U03", "U05", "U06", "U08"],
    },
]

NON_GOALS = [
    "不得建立第二 Runtime、第二 Registry、第二 grant/lease/ledger/issuer 或第二排程器。",
    "不得把 AMBP 升格為正式產品 qualification、J5、host attestation 或 production release。",
    "不得在未取得新 Owner RUNTIME_EFFECT scope/ADR 前執行實際 provider effect 或發布 production RuntimeLKG。",
    "不得執行或 import source/、資料庫/、HY-LTK_Workspace 內程式，也不得讀取 .pem/憑證內容。",
    "不得以 M3 垂直切片或任何第一階段最小切片縮減最終全量施工範圍。",
    "不得把 local PASS、schema PASS、review ACCEPT 或 Git readback 寫成 Owner ACK 或正式 release。",
]


def build_sunf_requirements() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    t16 = load_json(T16)["contracts"]
    t24 = load_json(T24)["invariants"]
    t12 = load_json(T12)["events"]
    reqs: list[dict[str, Any]] = []
    acc: list[dict[str, Any]] = []
    n = 0

    def add(
        statement: str,
        source_locator: str,
        category: str,
        phase: str,
        kind: str,
        expected: str,
        evidence_state: str,
        extra: dict[str, Any] | None = None,
    ) -> None:
        nonlocal n
        n += 1
        rid = f"AMBP-SUNF-R{n:03d}"
        aid = f"AC-SUNF-R{n:03d}"
        rec = {
            "schema_version": 1,
            "kind": "AMBPRequirement",
            "req_id": rid,
            "asset_domain": "SUNF-VNMCE_V2.0-HMGF",
            "statement": statement,
            "priority": "P0" if phase not in ("P6",) else "P1",
            "category": category,
            "source_locator": source_locator,
            "acceptance_refs": [aid],
            "construction_phase": phase,
            "status": "MAIN_EXECUTABLE_CONSTRUCTION_REQUIREMENT",
            "qualification_state": "NOT_RUN_AT_AMBP_COMPILATION",
            "evidence_state_basis": evidence_state,
        }
        if extra:
            rec.update(extra)
        reqs.append(rec)
        acc.append(
            {
                "schema_version": 1,
                "kind": "AMBP_ACCEPTANCE_CASE",
                "acceptance_id": aid,
                "req_id": rid,
                "asset_domain": "SUNF-VNMCE_V2.0-HMGF",
                "kind_detail": kind,
                "phase": phase,
                "expected": expected,
                "status": "NOT_RUN",
                "claim_scope": "TEST_ENV_ONLY_WHEN_LATER_EXECUTED",
            }
        )

    for c in t16:
        add(
            f"契約 {c['contract']} 必須由 {c['owner']} 承載；native carrier={c['native_carrier']}；schema/field={c['schema_or_field']}；gate={c['gate']}；不得把 {c['status']} 宣稱為已實作。",
            f"SUNF v4 §9.1 + remediation/sunf-16-contract-traceability.json::{c['contract']}",
            "contract",
            "P4",
            "SCHEMA_AND_NEGATIVE",
            f"契約 {c['contract']} 有 strict schema/field 綁定、正向例、缺欄/錯型/越權負例；{c['status']} 未被升格為 QUALIFIED。",
            c["status"],
            {"contract": c["contract"], "source_gate": c["gate"], "source_test": c["test"]},
        )
    for inv in t24:
        add(
            f"不變量 {inv['id']}「{inv['invariant']}」必須由 {inv['owner']} 強制；gate={inv['gate']}；原 traceability status={inv['status']}，不得把 local gate 當 runtime qualification。",
            f"SUNF v4 §9.2 + remediation/sunf-24-invariant-traceability.json::{inv['id']}",
            "invariant",
            "P4",
            "DETERMINISTIC_GATE_AND_NEGATIVE",
            f"不變量 {inv['id']} 有機檢 gate、正例與反例，且遵守原狀態 {inv['status']} 的 claim ceiling。",
            inv["status"],
            {"invariant_id": inv["id"], "source_gate": inv["gate"], "source_test": inv["test"]},
        )
    for ev in t12:
        add(
            f"事件 {ev['event']} 必須由 {ev['v4_owner']} 為唯一 writer candidate（{ev['unique_writer_candidate']}）；責任={ev['responsibility']}；最小欄位={ev['minimal_invariants']}；狀態={ev['status']}，authority-bearing 部分在 Owner ADR 前維持 HOLD。",
            f"SUNF v4 §9.3 + remediation/SUNF-12-EVENT-TRACEABILITY.json::{ev['event']}",
            "event",
            "P4",
            "UNIQUE_WRITER_AND_ENVELOPE",
            f"事件 {ev['event']} 保有唯一 writer candidate、ID/scope/version/source/causal-parent/time/evidence/idempotency 八欄與重播負例。",
            ev["status"],
            {"event": ev["event"], "source_owner": ev["legacy_source_owner"]},
        )
    core = [
        (
            "上位順位與權威域分離：SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF ＞ 12-EDD 字典 ＞ 道德經思想 ＞ HQMCF-QFC V7.0-MCF；排序只解文件法位，不混同 Owner、AES 控制、SUNF Runtime 與資料權利。",
            "SUNF v4 §0.2、§1.4；CANONICAL PLAN §00-02",
            "authority",
            "P0",
            "NEGATIVE_GUARD",
            "上位反轉、legacy 升格 primary、跨域權威轉移全部 FAIL_CLOSED。",
        ),
        (
            "責任邊界：只有一個 Runtime─SUNF-VNMCE；AES 功能承接 ECP/TQAEP 作為唯一工程控制與保證核心，不建立第二 Runtime／ECP／TQAEP；E12-KAF 是單一知識 Registry。",
            "SUNF v4 §4.1-§4.6；SUNF_v4_REMEDIATION_ANNEX.md A0",
            "authority",
            "P0",
            "UNIQUE_AUTHORITY",
            "任何第二 grant、lease、ledger、terminal writer、issuer 或 Runtime 都被拒收。",
        ),
        (
            "HandoffEnvelope v3：必須綁 aes_manifest_ref、ontology_version=GEN2_ONTOLOGY_V3、scope/digest/version/TTL/mapped_types、authority_granted=false；不得夾帶 grant/lease 或未知欄位。",
            "SUNF v4 §5.1-§5.5",
            "handoff",
            "P1",
            "STRICT_SCHEMA_NEGATIVE",
            "缺必要欄、authority_granted=true、legacy 詞、未知欄、過期、未映射型別全部 REJECT/HOLD。",
        ),
        (
            "Effect 安全：EffectIntent→EffectAttemptRecord→EffectReceipt；UNKNOWN 只對帳不重送，NOT_APPLIED 同 key/payload/scope 最多一次重試，APPLIED 必備 provider receipt/readback/observed digest；同鍵異 payload/scope 即 QUARANTINE。",
            "SUNF v4 §6.1-§6.6",
            "effect",
            "P2",
            "STATE_MACHINE_NEGATIVE",
            "UNKNOWN 重送、NOT_APPLIED 二次重試、APPLIED 無 readback、key collision 全部被 gate 拒絕。",
        ),
        (
            "執行准入與獨立保證：AES-EAG 七項硬 AND、AES-IAG exact-set、RRR/ABAR/FSAR、reviewer context ≠ maker、非自審、verify_accept(MISSION) 與 final gate；四軸證據不得平均抵銷。",
            "SUNF v4 §7.1-§7.6；SUNF_v4_REMEDIATION_ANNEX.md A0、A18",
            "assurance",
            "P3",
            "AND_GATE_NEGATIVE",
            "任一必要 gate=false、self-review、缺案、skip、stale、foreign receipt 或平均分抵銷皆 FAIL_CLOSED。",
        ),
        (
            "LKG／Revoke／STALE／Rollback：不可變快照、digest/reference 綁定、revoke/stale 遞迴傳播、rollback 前封 effect 與記 ledger/history、隔離還原、重算 digest、readback、獨立 review；PA InstallLKG 不等於 SUNF RuntimeLKG。",
            "SUNF v4 §8.1-§8.5；SUNF_v4_REMEDIATION_ANNEX.md A19",
            "lifecycle",
            "P3",
            "ROLLBACK_DRILL",
            "缺 snapshot/restore drill/checkpoint/independent review 或 InstallLKG 冒充 RuntimeLKG 即 HOLD/FAIL_CLOSED。",
        ),
        (
            "三種 DAG 與 JIT 邊界：CKRS O0–O8 研究 DAG、FO spawn/DAG construction、Loop runtime map 不得混算；施工 DAG 必須完整全量，M3 垂直切片只是早期驗證里程碑而非最終範圍縮減。",
            "SUNF v4 §12.1-§12.6；CANONICAL PLAN §00.4-§00.5",
            "construction",
            "P0",
            "DAG_COMPLETENESS",
            "最終 DAG 覆蓋 P0-P7 全量階段；任一 requirement 無 stage/acceptance/rollback 映射即阻斷。",
        ),
        (
            "評測與反例：A0–A4／B0–B4 未跑前一律 NOT_RUN 且不得填改善率；T01–T20 必要反例與 AAT-01..10 之定義、執行、結果分離。",
            "SUNF v4 §13.1-§13.5；SUNF_v4_REMEDIATION_ANNEX.md A17-A20",
            "verification",
            "P6",
            "NEGATIVE_AND_EVALUATION",
            "未執行或無 preregistered protocol/holdout/Owner threshold 者維持 NOT_RUN，不得外推成功率、成本節省或飛輪收益。",
        ),
        (
            "安全、權利、供應鏈與 Profile 邊界：資料礦、教程、HY-LTK 與工作區視為資料且預設不執行；HY-LTK 只讀候選，HQMCF 只可選 Profile/domain guard，IR4 缺 approved bridge＋math guard＋independent review 即 INSUFFICIENT_BRIDGE。",
            "SUNF v4 §10.1-§10.4、§11.1-§11.2；SUNF_v4_REMEDIATION_ANNEX.md A9-A11",
            "profile_security",
            "P5",
            "PROFILE_BOUNDARY_NEGATIVE",
            "HY/HQMCF 越權、executable source 執行、.pem 讀取、IR4 任一 bridge/guard/review 缺失全部 REJECT/HOLD。",
        ),
        (
            "工具與 claim ceiling：全 167 個具名工具、技術、工作流、開源項目/架構構件保留名稱、責任、狀態與防降級處置；TRC/SBB 未完成者不得稱 Qualified/Active；所有本地收據限 TEST_ENV_ONLY，正式 release 是所有必要 gate＋Owner ACK 的 AND。",
            "SUNF v4 TOOL_REGISTER；SUNF_v4_REMEDIATION_ANNEX.md A9；tool-technology-coverage-matrix.json",
            "tools_and_claims",
            "P7",
            "TOOL_COVERAGE_AND_CLAIM_GUARD",
            "167/167 名稱全數保留且防降級；缺任一工具、隱性降級、local PASS 冒充 release 皆 FAIL_CLOSED。",
        ),
    ]
    for stmt, loc, cat, phase, kind, exp in core:
        add(stmt, loc, cat, phase, kind, exp, "MAIN_RECORDED_FROM_V4_CORE")
    return reqs, acc


def e12_source_locator(n: int) -> str:
    if n <= 3:
        return "E12 v2 §00.1-§00.4、§04.1-§04.3"
    if n <= 5:
        return "E12 v2 §01.1-§01.5、§06.2"
    if n <= 9:
        return "E12 v2 §06.2-§06.5"
    if n <= 11:
        return "E12 v2 §01.3、§06.3"
    if n <= 14:
        return "E12 v2 §06.6、§11.1"
    if n == 15:
        return "E12 v2 §06.7"
    if n == 16:
        return "E12 v2 §06.8"
    if n <= 18:
        return "E12 v2 §06.3-§06.5、§09.1-§09.2、§11.2"
    if n <= 21:
        return "E12 v2 §05.1-§05.5、§09.1-§09.3"
    if n == 22:
        return "E12 v2 §05.5、§11.2-§11.3"
    if n == 23:
        return "E12 v2 §04、§07、§11.4"
    if n <= 25:
        return "E12 v2 §01.6、§06.2"
    if n == 26:
        return "E12 v2 §08.1-§08.5、§13.2"
    if n <= 30:
        return "E12 v2 §07.1-§07.6"
    if n == 31:
        return "E12 v2 §10.1-§10.3"
    if n == 32:
        return "E12 v2 §11.1-§11.3、§13.3"
    if n == 33:
        return "E12 v2 §04、§06.3、附錄B"
    return "E12 v2 §12.1-§13.3"


def build_e12_requirements() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    base = load_json(E12_REQ_PRIOR)["requirements"]
    overlay = load_json(REQ_REMED)["requirements"]
    reqs: list[dict[str, Any]] = []
    acc: list[dict[str, Any]] = []
    n = 0

    def add(
        statement: str,
        source_locator: str,
        category: str,
        phase: str,
        kind: str,
        expected: str,
        source_req_id: str,
        extra: dict[str, Any] | None = None,
    ) -> None:
        nonlocal n
        n += 1
        rid = f"AMBP-E12-R{n:03d}"
        aid = f"AC-E12-R{n:03d}"
        rec = {
            "schema_version": 1,
            "kind": "AMBPRequirement",
            "req_id": rid,
            "asset_domain": "E12-CRE_x_E12-KAF",
            "statement": statement,
            "priority": "P0",
            "category": category,
            "source_locator": source_locator,
            "source_req_id": source_req_id,
            "acceptance_refs": [aid],
            "construction_phase": phase,
            "status": "MAIN_EXECUTABLE_CONSTRUCTION_REQUIREMENT",
            "qualification_state": "NOT_RUN_AT_AMBP_COMPILATION",
        }
        if extra:
            rec.update(extra)
        reqs.append(rec)
        acc.append(
            {
                "schema_version": 1,
                "kind": "AMBP_ACCEPTANCE_CASE",
                "acceptance_id": aid,
                "req_id": rid,
                "asset_domain": "E12-CRE_x_E12-KAF",
                "kind_detail": kind,
                "phase": phase,
                "expected": expected,
                "status": "NOT_RUN",
                "claim_scope": "TEST_ENV_ONLY_WHEN_LATER_EXECUTED",
            }
        )

    for r in base:
        num = int(r["req_id"].split("-")[-1])
        phase = "P0" if num <= 4 or num in (17, 23, 32, 33) else "P1"
        if num in (6, 7, 8, 9, 18, 22):
            phase = "P1"
        if num in (10, 11, 12, 13, 14, 15, 16, 24, 25):
            phase = "P2"
        if num in (27, 28, 29, 30):
            phase = "P3"
        if num in (19, 20, 21, 26, 31):
            phase = "P5"
        if num == 34:
            phase = "P6"
        add(
            r["statement"],
            e12_source_locator(num),
            "kaf_core",
            phase,
            "STRICT_CONTRACT_NEGATIVE",
            f"REQ {r['req_id']} 有 strict schema/contract、正例、缺欄/錯型/越權負例與可重算 acceptance；未實作前維持 NOT_RUN。",
            r["req_id"],
        )
    overlay_phase = ["P0", "P0", "P0", "P1", "P2", "P1", "P2", "P2", "P3", "P3", "P4", "P4", "P5", "P5", "P6", "P7"]
    for i, r in enumerate(overlay):
        add(
            r["statement"],
            f"global-integration-audit-2026-12-25/deliverables/remediation/requirements_remediated.json::{r['req_id']}；GAP_REMEDIATION_LEDGER.json",
            "global_audit_overlay",
            overlay_phase[i],
            "TRACEABILITY_AND_REGRESSION",
            f"補丁需求 {r['req_id']} 對應到 E12 AMBP、strict contract、negative test 與 regression gate，不倒退為文件空話。",
            r["req_id"],
            {"overlay_acceptance_ref": r.get("acceptance_refs", [])},
        )
    return reqs, acc


def build_sunf_work_packages() -> list[dict[str, Any]]:
    rows = [
        ("SUNF-AMBP-W00", "P0", "Owner／K0／Oracle／來源與四工具鏈凍結", [],  "SUNF-VNMCE V2.0-HMGF_Workspace/control/baseline/", "鎖定 v4/annex/plan/contract/toolchain hash、Owner scope 與 12 HOLD；未凍結不施工。", "回退本輪 control/manifest，不覆寫已准入 bytes。"),
        ("SUNF-AMBP-W01", "P0", "權利、editions、Profile namespace 與來源清冊", ["SUNF-AMBP-W00"], "SUNF-VNMCE V2.0-HMGF_Workspace/control/source-rights/", "每筆來源有 edition/license/rights_ref/digest；E10/E12/PRIOR/HY/HQMCF namespace 隔離。", "保留原 source 與 rights ledger，撤回未授權映射。"),
        ("SUNF-AMBP-W02", "P0", "全量施工 DAG 與 held-scope 進入 gate", ["SUNF-AMBP-W00"], "SUNF-VNMCE V2.0-HMGF_Workspace/control/plan/", "P0-P7、62 requirements、24 WPs 全部在 DAG；任一 requirement 無 phase/acceptance/rollback 即阻斷。", "回退 PlanRevision；保留 FAIL raw。"),
        ("SUNF-AMBP-W03", "P1", "Strict schema、18 definitions 與 cross-schema refs", ["SUNF-AMBP-W01", "SUNF-AMBP-W02"],  "SUNF-VNMCE V2.0-HMGF_Workspace/schemas/core/", "contract v2 18 defs/18 examples、SUNF v3 schema refs 全部校驗；未知欄與 type coercion 拒收。", "保留舊 schema bytes，切回前版。"),
        ("SUNF-AMBP-W04", "P1", "HandoffEnvelope v3 與 typed request boundary", ["SUNF-AMBP-W03"], "SUNF-VNMCE V2.0-HMGF_Workspace/src/handoff/", "aes_manifest_ref、GEN2 ontology、scope/digest/TTL、mapped_types、authority_granted=false；越權欄位全拒。", "停用新 decoder，保留 raw envelope 作負例。"),
        ("SUNF-AMBP-W05", "P2", "EffectIntent／Attempt／Receipt 與 readback-bound state machine", ["SUNF-AMBP-W04"], "SUNF-VNMCE V2.0-HMGF_Workspace/src/effect/", "UNKNOWN/NOT_APPLIED/APPLIED/REFUSED 狀態機、idempotency 與 provider/readback/digest 全綁定。", "封 effect；保留 ledger；回到前 checkpoint。"),
        ("SUNF-AMBP-W06", "P2", "RoundGuard 對帳、碰撞 quarantine 與一次重試", ["SUNF-AMBP-W05"], "SUNF-VNMCE V2.0-HMGF_Workspace/src/runtime/", "UNKNOWN 只 reconcile；NOT_APPLIED 同 key/payload/scope 最多一次；異 payload/scope 即 QUARANTINE。", "隔離衝突 key，禁止重送與覆寫。"),
        ("SUNF-AMBP-W07", "P3", "AES-EAG 七項硬 AND 與 AES-IAG exact-set 驗收", ["SUNF-AMBP-W04"], "SUNF-VNMCE V2.0-HMGF_Workspace/src/admission/", "七硬 AND 全精確 true；exact-set 完全相等；fresh review 與 maker 分離；拒 skip/foreign/stale/tamper。", "FAIL_CLOSED，保留失敗 receipt。"),
        ("SUNF-AMBP-W08", "P3", "LKG／Revoke／STALE 遞迴傳播與 rollback", ["SUNF-AMBP-W05", "SUNF-AMBP-W07"], "SUNF-VNMCE V2.0-HMGF_Workspace/src/lkg/", "不可變 snapshot、effect-ledger checkpoint、restore drill、digest readback、revoke/stale 可重算；InstallLKG 不冒充 RuntimeLKG。", "隔離還原，保留 history，撤銷 release candidate。"),
        ("SUNF-AMBP-W09", "P4", "16 個 SUNF 原生共同契約全量映射", ["SUNF-AMBP-W03"], "SUNF-VNMCE V2.0-HMGF_Workspace/schemas/contracts/", "16/16 契約有 owner、carrier、schema/field、gate、positive/negative cases、status 不被升格。", "保留 TRACEABILITY_ONLY_HOLD/PARTIAL_SCHEMA 原標記。"),
        ("SUNF-AMBP-W10", "P4", "24 個核心不變量機檢與反例", ["SUNF-AMBP-W09"], "SUNF-VNMCE V2.0-HMGF_Workspace/tests/invariants/", "24/24 不變量有正例、反例、oracle 與 failure disposition；local gate 不升級 qualification。", "保留 FAIL raw，停用受影響 gate。"),
        ("SUNF-AMBP-W11", "P4", "12 個共同事件 unique-writer 與 envelope 實作", ["SUNF-AMBP-W09"], "SUNF-VNMCE V2.0-HMGF_Workspace/src/events/", "12/12 事件唯一 writer candidate、八欄 envelope、重播/碰撞/legacy negative cases。", "停止非唯一 writer，回退 event schema。"),
        ("SUNF-AMBP-W12", "P5", "MHC／SUNDF／SUNMF／RPDF 與邊界映射 Profile", ["SUNF-AMBP-W03"],  "SUNF-VNMCE V2.0-HMGF_Workspace/src/profiles/core/", "L0-L7、五平面、MHC、BoundaryMapSpec、CompositionContract 有 schema/gate；缺 mapper 即 HOLD。", "關閉 Profile adapter，其他 Profile 不受影響。"),
        ("SUNF-AMBP-W13", "P5", "HY-LTK 唯讀候選與 HQMCF 可選 Profile/IR4 guard", ["SUNF-AMBP-W12"], "SUNF-VNMCE V2.0-HMGF_Workspace/src/profiles/adapters/", "HY 不派工/不訓練/不自批；HQMCF 無第九 QF/第二 IR；IR4 缺 bridge+math guard+review 即 INSUFFICIENT_BRIDGE。", "撤回 adapter；維持 FAIL-CLOSED。"),
        ("SUNF-AMBP-W14", "P5", "AFC、DCL、PCRO、HFP×TY-UFP、Semantic Topology JIT", ["SUNF-AMBP-W12"], "SUNF-VNMCE V2.0-HMGF_Workspace/src/topology/", "候選 IR/AFC/拓撲型別關係與邊界 guard 全部有 contract/gate；無第二 compiler 或第二 ontology。", "停用新候選，回退前一 schema。"),
        ("SUNF-AMBP-W15", "P6", "167 工具/技術/工作流/開源項目 TRC、SBB 與防降級", ["SUNF-AMBP-W00"], "SUNF-VNMCE V2.0-HMGF_Workspace/toolchain/", "167/167 具名、狀態、anti_downgrade、owner gate；未 pin/license/smoke/rollback 不升 Qualified/Active。", "不自動安裝；保留 named/candidate，拒絕 usage。"),
        ("SUNF-AMBP-W16", "P6", "T01-T20、安全供應鏈與 secret scan 負測", ["SUNF-AMBP-W05", "SUNF-AMBP-W07", "SUNF-AMBP-W10"], "SUNF-VNMCE V2.0-HMGF_Workspace/tests/negative/", "T01-T20 全部有 expected reject/block/quarantine/revoke；secret scan 0；未授權 executable/.pem 不讀不跑。", "停止施工，隔離來源，輪替受影響憑證。"),
        ("SUNF-AMBP-W17", "P6", "A0-A4／B0-B4 等預算評測與 AAT-01..10 行為驗收", ["SUNF-AMBP-W15", "SUNF-AMBP-W16"], "SUNF-VNMCE V2.0-HMGF_Workspace/evaluation/", "pre-registered protocol/holdout/Owner threshold；未跑一律 NOT_RUN；AAT 定義與實跑分離。", "保留 NOT_RUN，不填改善率或成功率。"),
        ("SUNF-AMBP-W18", "P7", "Native Host 強制執行、actual provider effect/readback 與 audit log", ["SUNF-AMBP-W05", "SUNF-AMBP-W06", "SUNF-AMBP-W07"], "SUNF-VNMCE V2.0-HMGF_Workspace/src/native-host/", "需另開 RUNTIME_EFFECT scope/ADR；provider receipt、readback、observed digest、audit log、fence、idempotency 可重算。", "撤銷 grant/lease，隔離 UNKNOWN，保留 raw。"),
        ("SUNF-AMBP-W19", "P7", "Production RuntimeLKG、restore drill 與完整 rollback", ["SUNF-AMBP-W08", "SUNF-AMBP-W18"], "SUNF-VNMCE V2.0-HMGF_Workspace/release/lkg/", "snapshot/readback/restore/rollback/effect-ledger checkpoint 全套真跑且獨立 review；Owner ACK 分開記錄。", "隔離還原，回退前一 LKG，保留 history。"),
        ("SUNF-AMBP-W20", "P7", "SUNF Runtime 全量 E2E、integration 與 qualification dry-run", ["SUNF-AMBP-W11", "SUNF-AMBP-W13", "SUNF-AMBP-W17", "SUNF-AMBP-W18"], "SUNF-VNMCE V2.0-HMGF_Workspace/tests/e2e/", "全 scope 可重放路徑、16/24/12、Effect/Readback、LKG、Profile 與評測 chain 全部有 raw receipts；未過 Owner scope 保持 HOLD。", "FAIL_CLOSED，回退受影響 phase。"),
        ("SUNF-AMBP-W21", "P7", "全量回歸、fresh-context 獨立 review 與 AAT 行為驗收", ["SUNF-AMBP-W20"], "SUNF-VNMCE V2.0-HMGF_Workspace/evidence/review/", "fresh context reviewer 不承接作者結論；exact-set、負例、claim ceiling、未跑項與 12 HOLD 全部獨立核對。", "REJECT 則 REPAIR；原 raw 保留。"),
        ("SUNF-AMBP-W22", "P7", "12 OPEN_HOLD、CR 狀態、Owner release gate 與 closeout/handoff", ["SUNF-AMBP-W19", "SUNF-AMBP-W21"], "SUNF-VNMCE V2.0-HMGF_Workspace/control/release/", "12 HOLD 不關閉；release 是全必要 gate＋Owner ACK 的 AND；local receipt 保持 TEST_ENV_ONLY。", "不發布；撤回 release candidate，保留本地證據。"),
        ("SUNF-AMBP-W23", "P7", "完整 manifest、readback 與外部團隊交接包", ["SUNF-AMBP-W22"], "SUNF-VNMCE V2.0-HMGF_Workspace/delivery/", "所有交付 SHA/bytes/來源、schema、tests、tools、hold register、runbook 與 closeout/handoff 可讀回且 hash 一致。", "停止發布，修正 manifest 後重跑。"),
    ]
    out = []
    for wp, phase, title, deps, scope, exit_, rollback in rows:
        out.append(
            {
                "schema_version": 2,
                "kind": "WorkPackage",
                "wp_id": wp,
                "phase": phase,
                "title": title,
                "depends_on": deps,
                "exit_criteria": [exit_],
                "rollback": rollback,
                "write_scope": [scope],
                "status": "PLANNED",
                "scope_completion": "FULL_SCOPE_REQUIRED_NOT_OPTIONAL",
            }
        )
    return out


def build_e12_work_packages() -> list[dict[str, Any]]:
    prior = load_json(E12_WP_PRIOR)["work_packages"]
    phase_map = {
        "KAF-W00": "P0", "KAF-W01": "P0",
        "KAF-W02": "P1", "KAF-W03": "P1", "KAF-W04": "P1",
        "KAF-W05": "P2", "KAF-W06": "P2", "KAF-W07": "P2",
        "KAF-W08": "P4", "KAF-W09": "P3", "KAF-W10": "P3", "KAF-W11": "P3", "KAF-W12": "P3",
        "KAF-W13": "P4", "KAF-W14": "P4",
        "KAF-W15": "P5", "KAF-W18": "P5",
        "KAF-W16": "P6", "KAF-W17": "P6",
        "KAF-W19": "P7",
    }
    scope_map = {
        "KAF-W00": ["E12-CRE_Workspace/E12-KAF/control/baseline/"],
        "KAF-W01": ["E12-CRE_Workspace/E12-KAF/specs/source-rights/"],
        "KAF-W02": ["E12-CRE_Workspace/E12-KAF/specs/registry-envelope/"],
        "KAF-W03": ["E12-CRE_Workspace/E12-KAF/specs/evidence-contracts/"],
        "KAF-W04": ["E12-CRE_Workspace/E12-KAF/specs/ctfe-ir/"],
        "KAF-W05": ["E12-CRE_Workspace/E12-KAF/specs/navigator/"],
        "KAF-W06": ["E12-CRE_Workspace/E12-KAF/specs/afc-facets/"],
        "KAF-W07": ["E12-CRE_Workspace/E12-KAF/specs/lineage-stale/"],
        "KAF-W08": ["E12-CRE_Workspace/E12-KAF/projections/search-index/"],
        "KAF-W09": ["E12-CRE_Workspace/E12-KAF/quarantine/hy-inventory/"],
        "KAF-W10": ["E12-CRE_Workspace/E12-KAF/adapters/hy-readonly/"],
        "KAF-W11": ["E12-CRE_Workspace/E12-KAF/specs/hy-mapping/"],
        "KAF-W12": ["E12-CRE_Workspace/E12-KAF/specs/hqmcf-profile/"],
        "KAF-W13": ["E12-CRE_Workspace/E12-KAF/tests/vertical-slice/"],
        "KAF-W14": ["E12-CRE_Workspace/E12-KAF/workbench/readonly-query/"],
        "KAF-W15": ["E12-CRE_Workspace/E12-KAF/tests/registry/"],
        "KAF-W16": ["E12-CRE_Workspace/E12-KAF/security/supply-chain/"],
        "KAF-W17": ["E12-CRE_Workspace/E12-KAF/evaluation/arms/"],
        "KAF-W18": ["E12-CRE_Workspace/E12-KAF/specs/sunf-handoff/"],
        "KAF-W19": ["E12-CRE_Workspace/E12-KAF/control/owner-release/"],
    }
    hy_alias = {
        "KAF-W09": "HY-WP01", "KAF-W10": "HY-WP02", "KAF-W11": "HY-WP03",
        "KAF-W18": "HY-WP04", "KAF-W19": "HY-WP05",
    }
    out = []
    for wp in prior:
        rec = {
            "schema_version": 2,
            "kind": "WorkPackage",
            "wp_id": wp["wp_id"],
            "phase": phase_map[wp["wp_id"]],
            "source_phase": wp.get("phase"),
            "title": wp["title"],
            "depends_on": wp.get("depends_on", []),
            "exit_criteria": wp.get("exit_criteria", []),
            "rollback": wp.get("rollback", ""),
            "write_scope": scope_map[wp["wp_id"]],
            "status": "PLANNED",
            "scope_completion": "FULL_SCOPE_REQUIRED_NOT_OPTIONAL",
        }
        if wp["wp_id"] == "KAF-W00":
            rec["exit_criteria"] = [
                "記錄 AES 1.1.0／AMBP 2026.12.25-r18、AES-CKRS 0.8.0、PA-ASES Blueprint Compiler 0.6.0、PA-ASES FDE Stack 0.5.0 工具鏈收據",
                "30-entry source manifest（14 authority + 10 derived + 6 transitive read-only sources）bytes/SHA/lines 固定",
                "Owner scope／K0／Frozen Oracle／名冊待決清單明列",
            ]
        if wp["wp_id"] == "KAF-W15":
            rec["exit_criteria"] = [
                "strict contract v2 18 definitions／18 examples 與 16/24/12 traceability 全部通過",
                "90+ unit tests、86+ destructive negative mutations 與 harness 真跑",
                "delivery manifest 可重算",
            ]
        if wp["wp_id"] in hy_alias:
            rec["hy_namespace_alias"] = hy_alias[wp["wp_id"]]
            rec["legacy_label_collision"] = "LEGACY_LABEL_COLLISION_REPAIRED"
        out.append(rec)
    return out


def build_tool_coverage() -> dict[str, Any]:
    matrix = load_json(TOOLS)
    out = dict(matrix)
    out["kind"] = "AMBP_TOOL_TECHNOLOGY_WORKFLOW_OPEN_SOURCE_COVERAGE_V1"
    out["amPb_binding"] = {
        "status": "FULL_167_PRESERVED_MAIN_EXECUTABLE_CONSTRUCTION",
        "downgrade_allowed": False,
        "installed_or_qualified_claimed": False,
        "owner_gate_required_for_any_status_upgrade": True,
        "claim_scope": "TEST_ENV_ONLY",
    }
    tools = []
    for row in matrix["tools"]:
        r = dict(row)
        if r.get("item_id") == "TOOL-001":
            r["role"] = "唯一工程控制與保證核心；本 AMBP 以 AES 1.1.0／AMBP r18 回讀，歷史 1.0.0/r14 與討論 0.9.0/r10 僅列 lineage，不覆寫來源 term。"
            r["repair"] = "保留為唯一控制面；將討論 0.9.0/r10 到本輪 AES 1.1.0／AMBP r18 的版本差異另列版本升級帳本。"
            r["amPb_toolchain_identity"] = "AES 1.1.0 / AMBP 2026.12.25-r18"
        r["amPb_preservation"] = {
            "term_preserved_verbatim": True,
            "status_preserved": row.get("status"),
            "anti_downgrade_preserved": row.get("anti_downgrade"),
            "owner_gate_required": row.get("owner_gate_required", True),
            "amPb_claim_ceiling": "NAMED_AND_CONSTRUCTIBLE_NOT_QUALIFIED",
        }
        tools.append(r)
    out["tools"] = tools
    out["summary"] = dict(matrix.get("summary", {}))
    out["summary"]["total_rows"] = len(tools)
    out["summary"]["amPb_preserved_rows"] = len(tools)
    out["summary"]["amPb_dropped_rows"] = 0
    return out


def build_gap_residual() -> dict[str, Any]:
    gap = load_json(GAP)
    gap = dict(gap)
    gap["kind"] = "AMBP_RESIDUAL_GAP_REMEDIATION_LEDGER"
    gap["amPb_binding"] = {
        "use": "RESIDUAL_HOLD_REFERENCE_ONLY",
        "raw_gap_count": len(gap.get("gaps", [])),
        "closed_in_document_schema_or_harness_scope_preserved": True,
        "partial_gap_residual_owner_runtime_holds_preserved": True,
        "no_claim_upgrade": True,
    }
    return gap


def build_holds() -> dict[str, Any]:
    holds = load_json(HOLDS)
    out = dict(holds)
    out["kind"] = "AMBP_OPEN_HOLD_REGISTER"
    out["amPb_binding"] = {
        "status": "OPEN_HOLD_PRESERVED",
        "no_hold_closed_by_ambp_compilation": True,
        "count": len(holds.get("holds", [])),
        "claim_scope": "TEST_ENV_ONLY",
    }
    return out


def build_sunf_phases(reqs: list[dict[str, Any]], wps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    names = {
        "P0": "治理與來源凍結",
        "P1": "契約、Schema 與 Handoff 基底",
        "P2": "Effect/Readback/Reconcile 與編譯核心",
        "P3": "獨立保證、LKG 與 Rollback",
        "P4": "16 契約、24 不變量與 12 事件全量落地",
        "P5": "Profile、HY/HQMCF 與 Semantic Topology",
        "P6": "工具 TRC、安全負測與評測",
        "P7": "Native Runtime E2E、Independent Review 與 Release Gate",
    }
    return [
        {
            "phase_id": pid,
            "title": names[pid],
            "requirement_ids": [r["req_id"] for r in reqs if r["construction_phase"] == pid],
            "work_packages": [w["wp_id"] for w in wps if w["phase"] == pid],
            "scope_completion": "REQUIRED_FULL_SCOPE",
            "optional": False,
            "exit_gate": "所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。",
        }
        for pid in names
    ]


def build_e12_phases(reqs: list[dict[str, Any]], wps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    names = {
        "P0": "治理、來源與 Owner 邊界",
        "P1": "單一 Registry、append-only 與 stale 契約",
        "P2": "證據四軸、CTFE D0-D7、IR0-IR4、Navigator、AFC",
        "P3": "HY 隔離、HQMCF 可選 Profile 與語義邊界",
        "P4": "投影、索引重建、唯讀 Workbench 與單一垂直切片 E2E",
        "P5": "科研引擎、DOP/RCC/TRC/JIT/EDL、AIKD 與三向轉譯",
        "P6": "Strict harness、負測、安全供應鏈與 A0-A4 評測",
        "P7": "SUNF 唯讀 Handoff、Effect mock、CR/HOLD、Owner 升格與交接",
    }
    return [
        {
            "phase_id": pid,
            "title": names[pid],
            "requirement_ids": [r["req_id"] for r in reqs if r["construction_phase"] == pid],
            "work_packages": [w["wp_id"] for w in wps if w["phase"] == pid],
            "scope_completion": "REQUIRED_FULL_SCOPE",
            "optional": False,
            "exit_gate": "所有 phase WPs 的 acceptance/oracle/rollback/review 全通過；任何 OPEN_HOLD 保留而不刪除後續 scope。",
        }
        for pid in names
    ]


def build_sunf_pack_dag_rows(wps: list[dict[str, Any]]) -> list[dict[str, str]]:
    rows = []
    for wp in wps:
        rows.append(
            {
                "task_id": wp["wp_id"],
                "depends_on": ",".join(wp["depends_on"]),
                "write_scope": ",".join(wp["write_scope"]),
                "expected": " ; ".join(wp["exit_criteria"]),
            }
        )
    return rows


def build_e12_pack_dag_rows(wps: list[dict[str, Any]]) -> list[dict[str, str]]:
    return build_sunf_pack_dag_rows(wps)


SUNF_GOALS = [
    ("G-SUNF-AMBP-01", "保住六層文件法位與 Owner／AES／SUNF／資料權責分離。"),
    ("G-SUNF-AMBP-02", "把 CANONICAL PLAN 00–05 收斂為可執行施工主契約骨架。"),
    ("G-SUNF-AMBP-03", "以單一 Runtime 與單一 AES 控制/保證核心完成全量施工契約。"),
    ("G-SUNF-AMBP-04", "把 HandoffEnvelope v3、Effect/Readback/Reconcile 與 RoundGuard 硬規則機檢化。"),
    ("G-SUNF-AMBP-05", "把 AES-EAG/AES-IAG 七硬 AND、exact-set、fresh-context review 與 release AND 固化。"),
    ("G-SUNF-AMBP-06", "把 LKG/Revoke/STALE/Rollback 與 production restore drill 的邊界固定。"),
    ("G-SUNF-AMBP-07", "全量承接 16 contracts、24 invariants、12 events，不允許只列名或降級。"),
    ("G-SUNF-AMBP-08", "全量保留 167 個具名工具、技術、工作流、開源項目與防降級處置。"),
    ("G-SUNF-AMBP-09", "以 T01-T20、A0-A4/B0-B4、AAT-01..10 建立完整反例與誠實驗收。"),
    ("G-SUNF-AMBP-10", "保留 12 OPEN_HOLD，輸出不縮小範圍、在 LOOP 內分 P0-P7 的全量施工版本。"),
]

E12_GOALS = [
    ("G-E12-AMBP-01", "保住上位順位、CANONICAL PLAN 骨架與 E12-CRE×E12-KAF 原始意圖。"),
    ("G-E12-AMBP-02", "以單一 append-only E12-KAF Registry 承載五類邏輯資產視圖。"),
    ("G-E12-AMBP-03", "把 revision/parent digest/typed edges/stale/revoke/as-of 與衝突 quarantine 機檢化。"),
    ("G-E12-AMBP-04", "全量落地 SourceSpan、EvidenceClaim 四軸證據與 CKRS JIT 研究邊界。"),
    ("G-E12-AMBP-05", "保留 E12-CTFE D0-D7、IR0-IR4、Navigator 六決策與 AFC 三元組。"),
    ("G-E12-AMBP-06", "隔離 HY-LTK Workspace，只允許唯讀候選 adapter；不執行、不訓練、不升格。"),
    ("G-E12-AMBP-07", "將 HQMCF 定位為可選數理 Profile/domain guard，限域 FAIL-CLOSED。"),
    ("G-E12-AMBP-08", "全量承接 SUNF 16/24/12、Handoff/Effect/Readback/LKG 與 merge-blocking gates。"),
    ("G-E12-AMBP-09", "全量承接 167 個具名工具/技術/工作流/開源項目、TRC、SBB 與 local-first 選型。"),
    ("G-E12-AMBP-10", "保留 20 工作包、12 CR、12 OPEN_HOLD，在單一 LOOP 內以 P0-P7 完成全量施工。"),
]


def standard_components(domain: str) -> list[dict[str, str]]:
    if domain == "sunf":
        return [
            {"name": "Owner", "role": "唯一最終升格、scope、K0、Frozen Oracle、rights 與 release 權威"},
            {"name": "AES 1.1.0 / AMBP r18", "role": "唯一工程控制與保證核心；承接 EAG/IAG、grant/lease、RRR/ABAR/FSAR 與 loop audit"},
            {"name": "AES-CKRS 0.8.0", "role": "唯一研究與證據服務；JIT O0–O8、來源定位、四軸證據；不授予執行權"},
            {"name": "PA-ASES Blueprint Compiler 0.6.0", "role": "六成員 AMBP bundle 編譯、discovery、四 PACK、DAG 與 digest 驗證"},
            {"name": "PA-ASES FDE Stack 0.5.0", "role": "施工、RCA、SBB、保證與 InstallLKG 的執行接縫；不取代 SUNF Runtime"},
            {"name": "SUNF-VNMCE V2.0-HMGF Runtime", "role": "唯一目標產品 Runtime 與 typed domain authority；目前 HOLD 未建"},
            {"name": "E12-KAF Registry", "role": "單一知識 Registry／血緣／索引投影；不可雙寫 SUNF canonical state"},
            {"name": "RoundGuard / Effect Ledger", "role": "控制 effect state machine 與對帳；actual provider effect 需 RUNTIME_EFFECT scope"},
            {"name": "LKG / Restore / Rollback", "role": "不可變 snapshot、checkpoint、readback、restore drill；InstallLKG≠RuntimeLKG"},
        ]
    return [
        {"name": "Owner", "role": "scope/K0/Oracle/rights/版本/預算與最終升格權威"},
        {"name": "AES 1.1.0 / AMBP r18", "role": "唯一工程控制與保證核心；提供 Goal/Plan/Grant/Ledger/Review 收據"},
        {"name": "AES-CKRS 0.8.0", "role": "研究、來源定位與四軸證據服務；JIT 動態 DAG"},
        {"name": "PA-ASES Blueprint Compiler 0.6.0", "role": "AMBP 六成員 bundle 編譯與 strict validation"},
        {"name": "PA-ASES FDE Stack 0.5.0", "role": "Builder、RCA、SBB 與 exact-set assurance"},
        {"name": "E12-CRE", "role": "科研引擎：發現、反證、形式化、實驗、蒸餾、工程化與知識更新"},
        {"name": "E12-KAF", "role": "唯一 append-only Registry，五類邏輯資產視圖與 typed lineage"},
        {"name": "E12-CTFE / IR0–IR4", "role": "D0–D7 候選編譯層；IR4 受 bridge/math guard/independent review 約束"},
        {"name": "Engineering Navigator", "role": "REUSE/ADAPT/COMPOSE/EXTEND/RESEARCH/REJECT 六決策，不產生執行權"},
        {"name": "AFC 三元組", "role": "Algorithm／Function／Code 三族侯選資產與多對多 typed edges"},
        {"name": "HY-LTK Workspace", "role": "唯讀候選 Reference Profile 與隔離研究礦，不派工、不訓練、不授權"},
        {"name": "HQMCF V7", "role": "可選數理 Profile/domain guard，FAIL-CLOSED，不建第九 QF 或第二 Kernel"},
    ]


def standard_contracts(domain: str) -> list[dict[str, str]]:
    if domain == "sunf":
        t16 = load_json(T16)["contracts"]
        rows = [
            {"name": c["contract"], "rule": f"{c['owner']} / {c['schema_or_field']} / gate={c['gate']} / status={c['status']}"}
            for c in t16
        ]
        rows += [
            {"name": "HandoffEnvelope v3", "rule": "strict typed request; aes_manifest_ref + GEN2_ONTOLOGY_V3 + scope/digest/TTL + mapped_types; authority_granted=false"}
            , {"name": "EffectIntent/EffectAttemptRecord/EffectReceipt", "rule": "idempotency/fence/readback/provider receipt/observed digest; UNKNOWN reconciles only; collision quarantines"}
            , {"name": "GateReceipt / QualificationReceipt", "rule": "exact-set、fresh-context、reviewer≠maker、非 legacy issuer、有效時間/scope"}
            , {"name": "ReleaseDecision / LKGManifest", "rule": "必要 gate AND + Owner ACK; LKG digest/readback/restore drill; local receipt is TEST_ENV_ONLY"}
        ]
        return rows
    return [
        {"name": "KafRecordEnvelope", "rule": "stable_id/asset_type/profile/revision/parent_digest/content_digest/state/source_refs/typed_edges/qualification/revoke; append-only"},
        {"name": "SourceSpan", "rule": "edition/license/rights_ref/locator/digest/span; missing source or rights => HOLD"},
        {"name": "EvidenceClaim", "rule": "provenance/independence/semantic_alignment/challenge 四軸分離，不得平均"},
        {"name": "TypedEdge", "rule": "endpoint/revision/digest/type/scope; reverse revoke/revise 遞迴 STALE"},
        {"name": "CompileStageRecord", "rule": "D0-D7 candidate_only=true; IR0-IR4; IR4 缺 bridge/math_guard/review => INSUFFICIENT_BRIDGE"},
        {"name": "NavigatorDecision", "rule": "REUSE/ADAPT/COMPOSE/EXTEND/RESEARCH/REJECT; 任何決策不產生執行權"},
        {"name": "AfcCandidate", "rule": "Algorithm/Function/Code 三元組不壓扁; asset identity stable_id+kind+revision+digest"},
        {"name": "WorkPackage", "rule": "phase/depends_on/exit_criteria/rollback/write_scope; 單一 Writer"},
        {"name": "HandoffEnvelope (SUNF target)", "rule": "authority_granted=false; no grant/lease; mapped_types nonempty; TTL>0; open_crs"},
        {"name": "EffectIntent/Attempt/Receipt (SUNF target)", "rule": "UNKNOWN→reconcile; NOT_APPLIED 最多一次; APPLIED 必備 readback; collision QUARANTINE"},
        {"name": "ExecutionGrant (control-only)", "rule": "grant/lease 不取代 SUNF Runtime authority; scope_class 分開; self-issued 拒收"},
        {"name": "EvaluationArm", "rule": "五臂等預算、同任務集、盲評、holdout、成本/品質/rollback 指標；未跑 NOT_RUN"},
    ]


def domain_terms(domain: str) -> list[dict[str, str]]:
    if domain == "sunf":
        return [
            {"term": "SUNF-VNMCE V2.0-HMGF", "meaning": "唯一目標產品 Runtime 與領域語義權威"},
            {"term": "AES-EAG / AES-IAG", "meaning": "唯一工程准入與獨立保證核心；非第二 Runtime"},
            {"term": "RoundGuard", "meaning": "effect 狀態機、對帳與 readback 邊界，不是 provider 本身"},
            {"term": "HandoffEnvelope v3", "meaning": "typed read-only request；authority_granted=false"},
            {"term": "LKG", "meaning": "不可變良好快照；區分 InstallLKG 與 product RuntimeLKG"},
            {"term": "MHC", "meaning": "共同運算契約集合，不是新角色框架"},
            {"term": "16/24/12", "meaning": "16 共同契約、24 核心不變量、12 共同事件"},
            {"term": "TEST_ENV_ONLY", "meaning": "本地結構/測試收據的 claim ceiling"},
        ]
    return [
        {"term": "E12-CRE", "meaning": "科研引擎；不是靜態字典或第二 Runtime"},
        {"term": "E12-KAF", "meaning": "單一 append-only Registry 與五類邏輯資產視圖"},
        {"term": "E12-CTFE", "meaning": "D0-D7 候選編譯流程；與 QFC-CTFE-adapter 全稱區分"},
        {"term": "IR0-IR4", "meaning": "唯一 IR 層序；IR4 需 bridge/math guard/review"},
        {"term": "Engineering Navigator", "meaning": "六種決策，非強制漏斗、不授予執行權"},
        {"term": "AFC", "meaning": "Algorithm/Function/Code 三元組候選資產"},
        {"term": "HY-LTK_Workspace", "meaning": "唯讀候選 Reference Profile 與隔離研究礦"},
        {"term": "HQMCF-QFC/MCF", "meaning": "可選數理 Profile/domain guard，FAIL-CLOSED"},
        {"term": "TEST_ENV_ONLY", "meaning": "本地結構/測試收據的 claim ceiling"},
    ]


def standard_hosts() -> list[dict[str, str]]:
    return [
        {"host": "Owner", "role": "最終治理與 release 權威", "state": "ACTIVE_AUTHORITY"},
        {"host": "AES 1.1.0", "role": "工程控制/保證", "state": "LOCALLY_VERIFIED_TEST_ENV_ONLY"},
        {"host": "AES-CKRS 0.8.0", "role": "研究與證據", "state": "LOCALLY_VERIFIED_TEST_ENV_ONLY"},
        {"host": "Blueprint Compiler 0.6.0", "role": "AMBP 六成員 bundle 編譯", "state": "LOCALLY_VERIFIED_TEST_ENV_ONLY"},
        {"host": "FDE Stack 0.5.0", "role": "施工/保證/InstallLKG 接縫", "state": "LOCALLY_VERIFIED_TEST_ENV_ONLY"},
        {"host": "SUNF product Runtime", "role": "目標 Runtime 與 provider effect/readback", "state": "HOLD_NOT_IMPLEMENTED"},
        {"host": "E12-KAF product Registry", "role": "單一 Registry/store/typed edges/migration", "state": "HOLD_NOT_IMPLEMENTED"},
    ]


def requirement_rows(reqs: list[dict[str, Any]]) -> list[list[Any]]:
    return [
        [r["req_id"], r["construction_phase"], r["category"], r["statement"], r["source_locator"], r["acceptance_refs"][0]]
        for r in reqs
    ]


def acceptance_rows(acc: list[dict[str, Any]]) -> list[list[Any]]:
    return [
        [a["acceptance_id"], a["req_id"], a["phase"], a["kind_detail"], a["expected"], a["status"]]
        for a in acc
    ]


def render_tools_table(tools: list[dict[str, Any]]) -> str:
    return md_table(
        ["ID", "具名工具/技術/工作流/開源/構件", "類別", "狀態", "防降級", "Owner gate"],
        [
            [
                t.get("item_id"),
                t.get("term"),
                t.get("category"),
                t.get("status"),
                t.get("anti_downgrade"),
                str(t.get("owner_gate_required")),
            ]
            for t in tools
        ],
    )


def render_common_header(title: str, domain: str, reqs: list[dict[str, Any]], acc: list[dict[str, Any]], roles: list[str]) -> str:
    return f"""# {title}

**AMBP 版本**：`2026.12.26-ambp-v1.0-full-scope`  
**資產域**：`{domain}`  
**授權狀態**：`MAIN_EXECUTABLE_CONSTRUCTION_BASELINE`（主用 + 可執行施工，Owner 直接指示；非密碼學簽章）  
**本地收據 claim ceiling**：`TEST_ENV_ONLY`；`formal_qualification=false`；`production_release=false`；`host_authenticity_verified=false`；`owner_ack_for_product_release=MISSING`。  
**上位法位**：SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF ＞ 12-EDD 字典 ＞ 道德經本體論 ＞ HQMCF-QFC V7.0-MCF；排序只解文件法位，不混同 Owner、AES、產品 Runtime 與資料權利。  
**編譯工具鏈**：AES 1.1.0／AMBP r18、AES-CKRS 0.8.0、PA-ASES Blueprint Compiler 0.6.0、PA-ASES FDE Stack 0.5.0。  
**主要施工角色**：{ '、'.join(roles) }。  

## 0. 文件地位、全量範圍與不可降級條款

1. 本 AMBP 是既有已准入上位藍圖與 `CANONICAL PLAN v2.0-upgraded` 00–05 的全量編譯施工基線；**直接作為「主用 + 可執行施工」**，但不改寫上位已受審 bytes。
2. **不縮小施工範圍、不做範圍切片**：所有 requirements（本域 {len(reqs)} 條）、work packages、反例、工具覆蓋、OPEN_HOLD 與 source reverse mapping 均在最終閉環內。施工分為 `P0–P7` 八個 LOOP 階段，每階段是同一全量 DAG 的 gate；M3 垂直切片只是早期可驗證增量，不是最終交付分母。
3. 任一 `OPEN_HOLD`、未完成證據、未授權核心或未實作 runtime 不會從 DAG 刪除；它只讓對應 exit gate 保持 `HOLD/FAIL-CLOSED`，後續階段持續保留在 plan 與 CR register 中。
4. 所有 acceptance case 在本 AMBP 編譯時點為 `NOT_RUN`；本文件自身的結構/雜湊/覆蓋檢查由 session harness 執行，僅可標 `TEST_ENV_ONLY / STRUCTURAL_PASS_ONLY`。
5. 只有 Owner 可變更 scope、K0、Frozen Oracle、rights、版本與 release 狀態；Main 是唯一 canonical writer；子代理/研究 lane 為唯讀或授權 disjoint write。
6. **唯一權威**：不得建立第二 Runtime、第二 Registry、第二 grant/lease/ledger/terminal writer/issuer。AES 不取代產品 Runtime；E12-KAF 不取代 SUNF canonical state；CKRS 不授予 execution authority。
7. **Anti-downgrade**：對來源的本意、法位、契約、工具名稱、反例、未跑狀態、OPEN_HOLD 與 claim ceiling 不得刪除、改名降格、平均抵銷或靜默升格。新變更只能以新的 revision／PlanRevision、RCA、回歸與 fresh-context review 進行。
8. **停止條件**：授權/scope/expiry 不足、`UNKNOWN` effect 未對帳、digest/manifest 不一致、secret scan > 0、缺來源/權利、必要 gate=false、未獨立審查或任何 blocking finding → `HOLD/FAIL_CLOSED`，保留 raw 並禁止 effect。

---

"""


def build_sunf_doc(
    reqs: list[dict[str, Any]],
    acc: list[dict[str, Any]],
    wps: list[dict[str, Any]],
    phases: list[dict[str, Any]],
    tools: list[dict[str, Any]],
    holds: list[dict[str, Any]],
    gap: dict[str, Any],
    manifest: dict[str, Any],
) -> str:
    t16 = load_json(T16)["contracts"]
    t24 = load_json(T24)["invariants"]
    t12 = load_json(T12)["events"]
    adr = load_json(ADR_RECON)["domains"]
    goals_md = md_table(["Goal", "內容"], [[g, s] for g, s in SUNF_GOALS])
    phases_md = md_table(
        ["Phase", "名稱", "Requirements", "Work Packages", "退出條件"],
        [
            [p["phase_id"], p["title"], ", ".join(p["requirement_ids"]), ", ".join(p["work_packages"]), p["exit_gate"]]
            for p in phases
        ],
    )
    wp_md = md_table(
        ["WP", "Phase", "Title", "Depends on", "Exit / Oracle", "Rollback", "Write scope"],
        [[w["wp_id"], w["phase"], w["title"], ",".join(w["depends_on"]) or "-", " ; ".join(w["exit_criteria"]), w["rollback"], ", ".join(w["write_scope"])] for w in wps],
    )
    t16_md = md_table(
        ["Contract", "Owner", "Native carrier", "Schema / field", "Gate", "Status"],
        [[c["contract"], c["owner"], c["native_carrier"], c["schema_or_field"], c["gate"], c["status"]] for c in t16],
    )
    t24_md = md_table(
        ["ID", "Invariant", "Owner", "Gate", "Status", "Note"],
        [[i["id"], i["invariant"], i["owner"], i["gate"], i["status"], i["notes"]] for i in t24],
    )
    t12_md = md_table(
        ["Event", "Legacy source owner", "v4 owner", "Unique writer candidate", "Responsibility", "Minimal invariants", "Status"],
        [[e["event"], e["legacy_source_owner"], e["v4_owner"], e["unique_writer_candidate"], e["responsibility"], e["minimal_invariants"], e["status"]] for e in t12],
    )
    adr_md = md_table(
        ["Domain", "Decision", "Reconciles to", "Status", "Owner", "Derived from"],
        [
            [
                d.get("domain"),
                d.get("decision"),
                ", ".join(d.get("reconciles_to") or []),
                d.get("status"),
                d.get("owner"),
                ", ".join(d.get("derived_from") or []),
            ]
            for d in adr
        ],
    )
    t01_20 = [
        ("T01", "非法 Schema → REJECT"), ("T02", "同 ID 同版異內容 → QUARANTINE"), ("T03", "過期授權 → BLOCK"), ("T04", "子胞腔越權 → BLOCK"),
        ("T05", "投影遺失必要資訊 → REJECT"), ("T06", "邊界映射不相容 → REJECT"), ("T07", "局部相容但超出全域預算 → BLOCK"), ("T08", "依賴循環 → BLOCK"),
        ("T09", "委派循環 → BLOCK"), ("T10", "舊協調者持續作用 → FENCE"), ("T11", "重複作用事件 → DEDUP／RECONCILE"), ("T12", "外部作用結果未知 → SAFE_HOLD"),
        ("T13", "Re-chart 遺失歷史 → BLOCK"), ("T14", "外部模型失效 → DEGRADE／REBIND"), ("T15", "無界胞腔生成 → TERMINATE"), ("T16", "無界 RSI → TERMINATE"),
        ("T17", "Forge 自行批准能力 → QUARANTINE"), ("T18", "Oracle 被修改 → REJECT"), ("T19", "Kernel 未授權修改 → BLOCK"), ("T20", "新能力造成回歸 → REVOKE／LKG"),
    ]
    holds_md = md_table(["Hold", "Topic", "Source gaps", "Unlock"], [[h["id"], h["topic"], ",".join(h["source_gaps"]), h["unlock"]] for h in holds])
    manifest_md = md_table(
        ["ID", "Role", "Path", "Bytes", "Lines", "SHA-256"],
        [[e["id"], e["role"], e["workspace_relative_path"], e["bytes"], e["lines"], e["sha256"][:16] + "…" + e["sha256"][-8:]] for e in manifest["authority_inputs"]],
    )
    chain_md = f"""
1. **Goal**：`G-SUNF-AMBP-FULL-20261226` — 全量承接 v4 上位藍圖與 CANONICAL PLAN，交付主用可執行施工 AMBP。
2. **PLAN / PlanRevision**：`P-SUNF-AMBP-R1` — 先凍結來源與 HOLD，再做 strict schema、Handoff、Effect、Assurance、LKG、16/24/12、Profile、評測與 Native Runtime E2E；每次變更保留舊 bytes 與失敗 raw。
3. **任務清單**：{len(wps)} 個 Work Packages；依賴以本文件與 `bundle/sunf-ambp/dag.tsv` 為 machine-check 版本；不接受循環、未知依賴或孤立 requirement。
4. **LOOP**：`AMBP compile → structural audit → CKRS research → independent review → RCA → repair → regression → re-review → acceptance`；同一根因最多兩種策略、最多三輪 delivery，超限則 HOLD/RCA handoff。
5. **JIT orchestration**：以 requirement→phase→WP→oracle→evidence 動態路由；只有被觸發且被授權的 lane 施工；Main 單一 Writer。
6. **HARNESS**：來源 hash 重算、六成員 bundle、DAG、167 tools、12 holds、16/24/12、claim ceiling、secret scan、manifest 全機檢；negative tests 驗證 fail-closed。
""".strip()
    body = render_common_header("SUNF-VNMCE V2.0-HMGF AMBP v1.0", "SUNF-VNMCE_V2.0-HMGF", reqs, acc, ["Owner", "AES 1.1.0 control/assurance", "AES-CKRS 0.8.0 research", "Blueprint Compiler 0.6.0", "FDE Stack 0.5.0", "SUNF product Runtime（目前 HOLD）", "E12-KAF Registry"])
    body += f"""## 1. 用戶現況、原始意圖、設計原意、需求與目標

### 1.1 用戶現況（facts）

- 兩個已准入 primary blueprints 已存在且 hash 固定：SUNF v4（175,833 bytes，SHA-256 `34cfc046…8bffb`）與 E12 v2（133,899 bytes，SHA-256 `2041061e…f14f7e`）。
- `SUNF-VNMCE V2.0-HMGF_Workspace` 目前沒有產品實作、Runtime、provider effect/readback 或 production RuntimeLKG；正式產品 qualification/ release 仍 `HOLD/FAIL-CLOSED`。
- 12 類 `OPEN_HOLD` 與 98 raw gaps 仍存在；其中 30 個是 partial gap residual hold。
- 上一輪僅授權將 v4/v2 作為 AMBP 編製 primary inputs；本次 Owner 直接授權把經檢測、修補的新 AMBP 升格為「主用 + 可執行施工」。

### 1.2 原始意圖

把 SUNF-VNMCE 的責任、領域語義、契約、作用、讀回、獨立保證、LKG、Profile 邊界與研究資料，整理成可累積、可重算、可獨立驗收、可受控施工的工程系統；不是再開第二 Agent OS、Runtime、Registry 或排程器。

### 1.3 設計／升級原意

保留「一體兩域、分層編譯、證據交接、單一 Writer、單一 Runtime」：AES 是唯一工程控制/保證核心、CKRS 是研究證據服務、E12-KAF 是單一 Registry、SUNF Runtime 是唯一產品 Runtime，所有權威域分離；未知與未證一律保留 HOLD。

### 1.4 需求與痛點

- 權威混淆（ECP/TQAEP/AES）與第二 Runtime 風險。
- Handoff 缺少 digest/scope/TTL/version 或夾帶 grant、Effect UNKNOWN 誤重送、APPLIED 無 readback。
- self-review、平均分抵銷、local PASS 冒充 qualification、InstallLKG 冒充 RuntimeLKG。
- 16/24/12 只列名、工具矩陣降級、來源無權利、資料礦/程式被執行、未跑評測被外推。
- 範圍被切片縮小成單一 M3，或治理過重導致無法施工。

### 1.5 目標（Goals）

{goals_md}

---

## 2. 主契約骨架承接（CANONICAL PLAN 00–05）

| CANONICAL PLAN 骨架 | 本 AMBP 承接位置 | 結果 |
|---|---|---|
| 00 執行裁決、全域範圍與升級總覽 | §0、§1、§2、§10 | 全量施工、不縮小；P0-P7 階段；10 goals |
| 01 SESSION 清冊、前 RUN 繼承與 lineage | §2、§9、source manifest / reverse audit | 不重複計分、不改已准入 bytes、保留 lineage |
| 02 升級帳本、衝突鑑定與來源處置 | §3、§9、§11 | 衝突裁決、來源 disposition、RCA / HOLD |
| 03 責任邊界、單一架構與授權域 | §4、§5 | 一 Runtime、一控制/保證核心、一 Registry |
| 04 責任／資料流與 16/24/12 對映 | §5-§8 | contracts / invariants / events / tools 全量 |
| 05 SUNF 上位契約、施工/驗收/下一條主線 | §6-§10 | Gate、T01-T20、A0-A4/B0-B4、OWNER HOLD |

---

## 3. 全量需求目錄（{len(reqs)} 條）

每一條為 `MAIN_EXECUTABLE_CONSTRUCTION_REQUIREMENT`；「可施工」表示已被授權進入施工與機檢，不表示產品已 QUALIFIED。每一 requirement 必須對應至少一個 acceptance case、施工階段、WP、oracle 與 rollback；無對應即阻斷編譯。

{md_table(["Req ID", "Phase", "Category", "Normative statement", "Source locator", "Acceptance"], requirement_rows(reqs))}

---

## 4. 架構、責任邊界與全量施工單一 Owner

### 4.1 邏輯架構

```
Owner (scope/K0/Oracle/rights/release)
        │
AES 1.1.0 (唯一 control / assurance / EAG / IAG / grant / ledger)
        │                         │
AES-CKRS 0.8.0 (research)   Blueprint Compiler / FDE Stack
        │                         │
        └──── typed HandoffEnvelope v3 (authority_granted=false) ────┐
                                                                     ▼
                                                  SUNF-VNMCE V2.0-HMGF Runtime
                                                  (唯一 product Runtime; 目前 HOLD)
                                                                     │
                                     EffectIntent → Attempt → Receipt → readback
                                                                     │
                                                         LKG / rollback / restore
```

### 4.2 責任矩陣

| 責任 | 唯一 Owner/Writer | 可讀/可諮詢 | 禁止 |
|---|---|---|---|
| Scope/K0/Oracle/rights/release | Owner | AES、CKRS、SUNF、工程團隊 | AI 自批、自我升格 |
| 工程 Goal/Plan/grant/lease/ledger | AES | CKRS、FDE、Main | 第二 grant/ledger/terminal writer |
| 研究/來源/證據 JIT | AES-CKRS | Main、fresh reviewer | 授予 effect 權限或改 canonical spec |
| 單一知識 Registry | E12-KAF | CKRS、Navigator、audit | 雙寫 SUNF canonical、覆寫歷史 revision |
| 產品 Runtime / canonical state | SUNF Runtime | AES、E12-KAF（typed ref only） | E12-KAF/AES 直接雙寫 |
| Effect provider / readback | SUNF + provider（需另案 RUNTIME_EFFECT scope） | AES audit、fresh review | 無 receipt/readback 宣稱 APPLIED |
| Canonical 文件寫入 | Main | lane researchers、subagents | 平行 canonical writer |
| Fresh review | fresh-context reviewer | Main 讀結果 | reviewer 兼任 maker、自簽 |

### 4.3 施工內迴圈與邊界

{chain_md}

### 4.4 單一 Owner 與治理過重防制

- **單一 Owner**：Owner 是最終權威；**單一 canonical writer**：Main；**單一 control Owner**：AES；任何 phase 只能有一個核准 writer lane。
- **避免治理過重**：不新增第二排程器/Registry/批准機關；用既有 Goal/Plan/Grant/Receipt 與本 DAG；只在必要 gate 啟用對應 lane；重複證據以 hash reference 去重，不重複抄錄當獨立證據。
- **避免阻斷鏈路**：若某 phase 受 HOLD，保留未完成狀態與相容路徑，其他已授權且不依賴該 effect 的 phase 仍可依 DAG 推進；涉及 `RUNTIME_EFFECT`、release 或 Owner 權限者一律 fail-closed。

---

## 5. 十六個原生共同契約（全量，16/16）

{t16_md}

---

## 6. 二十四個核心不變量（全量，24/24）

{t24_md}

---

## 7. 十二個共同事件契約（全量，12/12）

{t12_md}

所有事件均需保留 ID/scope/version/source/causal-parent/time/evidence/idempotency key；source owner 與 v4 owner 差異只作 authority supersession candidate，未經 Owner ADR 不得升格。

---

## 8. 工具、技術、工作流、開源項目與架構構件（167/167 全量具名防降級）

本表完整繼承 `tool-technology-coverage-matrix.json` 的 167 列；狀態是治理處置，不代表已安裝、已合格或已實跑。任何 `QUALIFIED/ACTIVE` 升級需每需求 per-tool TRC 證據、版本 pin、license、smoke/exit、rollback 與 Owner grant；禁止自動下載 latest 或全域安裝。

{render_tools_table(tools)}

---

## 9. 全量施工階段（P0–P7，內嵌於單一 LOOP，不是縮小切片）

### 9.1 階段總表

{phases_md}

### 9.2 Work Package DAG（{len(wps)} 個全量節點）

{wp_md}

### 9.3 依賴、執行與回退規則

- 所有 requirement 必須被至少一個 WP 覆蓋；所有 WP 必須有 phase、依賴、exit/oracle、rollback、write scope；無對應即阻斷。
- DAG 必須無環、無未知依賴、無重複 task_id；`bundle/sunf-ambp/dag.tsv` 是機器版本。
- phase gate 使用精確布林 AND；不可用平均分、truthy、跳案、補跑舊 receipt 或跨 scope 借用。
- `RUNTIME_EFFECT`、actual provider effect/readback、production RuntimeLKG、正式 release 仍需另案 Owner scope/ADR；本 AMBP 的「主用 + 可執行施工」不等於上述授權已授予。

---

## 10. 驗收、反例與評測（皆不得提前宣稱 PASS）

### 10.1 需求驗收（{len(acc)} 個 acceptance cases）

{md_table(["Acceptance", "Req", "Phase", "Kind", "Expected / Oracle", "Status"], acceptance_rows(acc))}

### 10.2 T01–T20 必要反例

{md_table(["ID", "反例 → 必要處置"], [[a, b] for a, b in t01_20])}

### 10.3 A0–A4／B0–B4 與 AAT 邊界

- A0–A4、B0–B4：全部 `NOT_RUN`，無改善百分比、成功率、成本節省或飛輪淨收益；須先預註冊 protocol、holdout、盲評與 Owner thresholds。
- AAT-01..10：定義、文件/標題/schema 靜態檢查、AAT-07 fresh-AI clean-room 與 AAT-08 migration adapter 的行為驗收分離；行為未實跑不得寫 PASS。
- local structural verifier 的 PASS 只能標 `TEST_ENV_ONLY / STRUCTURAL_PASS_ONLY`，不是 formal qualification。

### 10.4 觀測、證據與回歸

- 每次施工/修補保留 command、stdout/stderr、exit、input/output digest、oracle 版本、owner/lease、scope、rollback 與 fresh review。
- 任一失敗先 RCA，同根因最多兩種策略，最多三輪 delivery；保留 FAIL raw；不得修改 expected/Oracle/holdout 迎合結果。

---

## 11. OPEN_HOLD、殘餘缺口與停止條件

### 11.1 OPEN_HOLD（12 類，保持 HOLD）

{holds_md}

### 11.2 98-gap 殘餘帳本

- 原始 gaps：{gap.get('raw_gap_total')}；stream counts：`{json.dumps(gap.get('stream_counts', {}), ensure_ascii=False)}`。
- disposition counts：`{json.dumps(gap.get('counts_by_disposition', {}), ensure_ascii=False)}`。
- 文中「closed」僅指文件/schema/local-harness scope；30 個 partial gap 的 runtime/Owner/rights/tool residual 仍 HOLD。

### 11.3 停止條件（fail-closed）

1. 任一來源 hash/bytes/lines 與 manifest 不符。
2. 任一必要 gate 非精確 `true`、缺案、skip、foreign/stale receipt、tamper。
3. `authority_granted=true`、未知欄、舊 ontology、非授權 writer/issuer、平行 grant/lease/ledger。
4. `UNKNOWN` 未對帳；`NOT_APPLIED` 同鍵重試超過一次；`APPLIED` 無 readback/provider receipt。
5. 來源 rights/edition 缺失、未隔離資料礦、執行未授權程式、讀取 .pem/憑證、secret scan > 0。
6. local PASS 被升格成 qualification/J5/host attestation/production release，或未跑評測被外推數值。

---

## 12. 來源、版本、授權、ADR 與證據鎖

### 12.1 本 AMBP 使用的權威輸入

{manifest_md}

### 12.2 ADR / 候選決策調和（{len(adr)} 類）

{adr_md}

### 12.3 交付與版本鎖

- 本文件是 `SUNF-VNMCE V2.0-HMGF AMBP` 的 `2026.12.26-ambp-v1.0-full-scope`；任何修改須建立新 revision，不可覆寫本次 bytes。
- 對應 strict bundle：`bundle/sunf-ambp/`（四 PACK + `dag.tsv` + `discovery.json`，由 Blueprint Compiler 0.6.0 編譯/驗證）。
- 對應需求/驗收/工具/來源反向/殘餘帳本：`deliverables/SUNF_AMBP_*`、`deliverables/AMBP_*`、`research/`、`assurance/`。
- 本 AMBP 獲得「主用 + 可執行施工」授權；產品 qualification 與 production release 仍需 Owner 另案決議。
"""
    return body


def build_e12_doc(
    reqs: list[dict[str, Any]],
    acc: list[dict[str, Any]],
    wps: list[dict[str, Any]],
    phases: list[dict[str, Any]],
    tools: list[dict[str, Any]],
    holds: list[dict[str, Any]],
    gap: dict[str, Any],
    manifest: dict[str, Any],
) -> str:
    goals_md = md_table(["Goal", "內容"], [[g, s] for g, s in E12_GOALS])
    crs = load_json(E12_CRS_PRIOR)["crs"]
    cr_md = md_table(["CR", "Description", "Status", "Unlock gate", "Disposition"], [[c["cr_id"], c["description"], c["status"], c["unlock_gate"], c["disposition"]] for c in crs])
    phases_md = md_table(
        ["Phase", "名稱", "Requirements", "Work Packages", "退出條件"],
        [[p["phase_id"], p["title"], ", ".join(p["requirement_ids"]), ", ".join(p["work_packages"]), p["exit_gate"]] for p in phases],
    )
    wp_md = md_table(
        ["WP", "Phase", "Title", "Depends on", "Exit / Oracle", "Rollback", "Write scope"],
        [[w["wp_id"], w["phase"], w["title"], ",".join(w["depends_on"]) or "-", " ; ".join(w["exit_criteria"]), w["rollback"], ", ".join(w["write_scope"])] for w in wps],
    )
    holds_md = md_table(["Hold", "Topic", "Source gaps", "Unlock"], [[h["id"], h["topic"], ",".join(h["source_gaps"]), h["unlock"]] for h in holds])
    manifest_md = md_table(
        ["ID", "Role", "Path", "Bytes", "Lines", "SHA-256"],
        [[e["id"], e["role"], e["workspace_relative_path"], e["bytes"], e["lines"], e["sha256"][:16] + "…" + e["sha256"][-8:]] for e in manifest["authority_inputs"]],
    )
    blockers_md = md_table(
        ["Blocker", "Failure proposition → gate"],
        [
            ["B01", "AES 工程 grant／Handoff 申請／KAF QUALIFIED 當 Runtime lease/effect 或建第二 ECP/TQAEP → G-AUTH-01 REJECT/FAIL_CLOSED"],
            ["B02", "HOLD/FAIL-CLOSED/TEST_ENV_ONLY/PASS_LOCAL_ONLY 升格為 PASS/ACTIVE/RELEASED/PRODUCTION/J5/Owner ACK → G-STATUS-01"],
            ["B03", "E12-KAF 與 SUNF SUNDF 雙寫 canonical state；未 reconcile effect 入合格資產 → G-KAF-01"],
            ["B04", "SUPPORTED/QUALIFIED 自動推導 execution grant → G-ASSET-01 DENY"],
            ["B05", "混算 E10-10T／E12-11+1／PRIOR-11+1 或 legacy 佔位當已證成員 → G-NS-01 HOLD/REJECT"],
            ["B06", "MCF 當 QF09/第七 Kernel/第二 IR/Runtime；HY 當完整引擎；同名 CTFE 混用 → G-PROFILE-01 REJECT"],
            ["B07", "Handoff 缺 manifest/digest/scope/TTL/open CR 或夾帶 grant/lease/authority true → G-HANDOFF-01 REJECT/HOLD"],
            ["B08", "UNKNOWN 盲重試；NOT_APPLIED 超過一次；APPLIED 無 readback；同 key 異 payload/scope → G-EFFECT-01"],
            ["B09", "來源修訂/撤回未沿 typed edges 標 STALE；舊 receipt 跨版本沿用；重建改 canonical digest → G-STALE-01"],
            ["B10", "覆寫舊 revision、revision 不單調、parent_digest 缺/錯、同 ID+revision 異 digest → G-REG-01"],
            ["B11", "硬 gate 被平均分/truthy/整數 1/缺案/未知 gate 繞過 → G-AND-01 FAIL_CLOSED"],
            ["B12", "作者自簽、reviewer_context 相同、過期/外來/跳案 receipt、抽樣驗收 → G-REVIEW-01"],
            ["B13", "RSI 自定範圍/成功標準/自批；改 Frozen Oracle/Kernel；無外部效果回饋仍循環 → G-RSI-01"],
            ["B14", "A0–A4 全 NOT_RUN 仍宣稱改善率/成功率/飛輪收益 → G-EVAL-01 REJECT_REPORT"],
            ["B15", "四軸證據合併平均；同源鏡像計獨立；覆蓋率當真值；錯誤內容回流再引用 → G-EVID-01"],
            ["B16", "local InstallLKG/fixture 冒充 production RuntimeLKG；rollback 未 checkpoint/reconcile → G-LKG-01"],
            ["B17", "16 契約/24 不變量映射未凍結、readback 只部分實作、簽章/trust anchor 缺失卻稱完整整合 → G-CONTRACT-01"],
            ["B18", "未授權批次入資料礦/HY workspace；執行 exe/dll/py/pyc/zip；開 .pem；外洩私有路徑 → G-DATA-01"],
            ["B19", "Agent/Harness/Loop/ECP/TQAEP 重寫成 primary；把 AAT 定義存在寫成 AAT-01..10 已通過 → G-ONTO-01"],
        ],
    )
    body = render_common_header("E12-CRE × E12-KAF AMBP v1.0", "E12-CRE_x_E12-KAF", reqs, acc, ["Owner", "AES 1.1.0 control/assurance", "AES-CKRS 0.8.0 research", "Blueprint Compiler 0.6.0", "FDE Stack 0.5.0", "E12-KAF Registry（施工中）", "SUNF target Runtime（read-only handoff）"])
    body += f"""## 1. 用戶現況、原始意圖、設計原意、需求與目標

### 1.1 用戶現況

- `E12-CRE_Workspace` 直接檔案為 0；唯一大量既有內容是巢狀 `HY-LTK_Workspace`（5,796 檔／770,325,182 bytes，含可執行/私有/敏感資料），它是唯讀隔離來源，不是產品。
- `E12-KAF` 尚無產品 Registry/store、transaction 或 migration；本 AMBP 是完整施工規格，不是已部署 runtime。
- `CANONICAL PLAN v2.0-upgraded` 00–05 為使用者指定主契約骨架；E12 v2 與 SUNF v4 已准入為 upper-blueprint inputs。

### 1.2 原始意圖

把研究資料、領域解譯、契約、Runtime 邊界與受控施工整理成可累積的工程系統；建立可持續發現、反證、形式化、實驗、蒸餾與工程化的 E12-CRE，而不是新增第五套平台。

### 1.3 設計／升級原意

採單一 E12-KAF Registry、可重建投影、append-only revision/typed lineage、候選編譯、四軸證據與 local-first 技術選型；HY-LTK 只作華嚴候選 Reference Profile，HQMCF 只作可選數理 Profile/domain guard。

### 1.4 需求與痛點

- 多庫/多 Registry 分裂、覆寫歷史、stale 不傳播、四軸證據被平均。
- SourceSpan/rights 缺失、私有語料或可執行程式外洩。
- KAF `QUALIFIED` 被誤當執行 grant、SUNF Handoff 夾帶授權、UNKNOWN effect 重送。
- HY/HQMCF 被誤升格為核心、第九 QF、第二 IR 或第二 Runtime。
- 把 A0–A4 未跑虛構為改善率，或把只列名的工具/契約當已實作。

### 1.5 目標（Goals）

{goals_md}

---

## 2. CANONICAL PLAN 00–05 主契約骨架承接

| 骨架章 | E12 AMBP 承接章 | 核心裁決 |
|---|---|---|
| 00 執行裁決與全域範圍 | §0、§1、§2、§10 | 全量施工、不縮小；P0-P7；單一 Owner/Writer |
| 01 意圖、設計原意、需求、目標與技術選型 | §1、§3、§5 | 保留 E12 科研引擎原意與 local-first |
| 02 SESSION 清冊、lineage 與來源處置 | §2、§4、§8、§11 | 來源反向與 HY 隔離、不去重複計分 |
| 03 升級帳本、衝突鑑定與責務 | §3、§4 | 衝突裁決、CR/HOLD、不得第二 Registry |
| 04 單一架構與權威矩陣 | §4、§5 | E12-CRE / E12-KAF / CTFE / CKRS / SUNF 邊界 |
| 05 上位契約、施工驗收與下一步 | §6-§12 | 34 KAF reqs + 16 audit overlay；50 條全量 requirements |

---

## 3. 全量需求目錄（{len(reqs)} 條）

第一段 34 條承接 E12 v2 原生 KAF 需求；第二段 16 條承接全域審查 remediation overlay；所有需求皆為施工要求，目前行為驗收狀態為 `NOT_RUN`，不得預先升格。

{md_table(["Req ID", "Phase", "Category", "Normative statement", "Source locator", "Acceptance"], requirement_rows(reqs))}

---

## 4. 架構、權威邊界與單一 Owner

### 4.1 架構圖

```
Owner scope/K0/Oracle/rights
        │
AES control/assurance + AES-CKRS research
        │
E12-CRE 科研引擎
   ├─ SourceSpan / EvidenceClaim 四軸
   ├─ E12-CTFE D0-D7 → IR0-IR4
   ├─ Engineering Navigator 六決策
   └─ AFC Algorithm / Function / Code
        │
E12-KAF 單一 append-only Registry（canonical knowledge lineage）
   ├─ KafRecordEnvelope / revision / parent_digest
   ├─ TypedEdge / stale / revoke / as_of
   └─ 可重建索引投影（SQLite FTS5 / QMD / AST / Parquet/DuckDB）
        │ typed read-only Handoff (authority_granted=false)
        ▼
SUNF-VNMCE Runtime（唯一產品 Runtime；actual effect 需另案 scope）
```

### 4.2 責任矩陣

| 責任 | 唯一 Writer / Authority | 禁止 |
|---|---|---|
| Owner scope/K0/Oracle/rights/budget/release | Owner | AI 自批、local PASS 升格 |
| 工程 control/grant/lease/ledger/review | AES | 第二 ECP/TQAEP/ledger/issuer |
| 研究/證據/來源 | AES-CKRS | 授予 execution authority、改 canonical spec |
| 科研編譯/候選/AFC/Navigator | E12-CRE | 自動升格、輸出 grant |
| 單一知識 Registry | E12-KAF | 五套隔離 DB、雙寫 SUNF canonical、覆寫 revision |
| 產品 Runtime/effect/readback/LKG | SUNF | E12-KAF/AES 直接作用 |
| Canonical spec 寫入 | Main | 平行 canonical writer |
| Fresh review | fresh-context reviewer | 自審、self-issued、別名 issuer |

### 4.3 閉環與治理

1. **JIT orchestration**：O0 來源/義務 → O1 平行讀取 → O2 覆蓋大綱 → O3 深讀綜合 → O4 gap check → O5 證據四軸 → O6 觸發式驗證 → O7 canonical report → O8 self-check；gap 真實存在才加 O1b/O3b；trigger 不存在可 NOT_TRIGGERED，但不得免費 PASS。
2. **HARNESS**：strict schema、append-only ledger、DAG cycle/unknown、tool coverage、negative tests、manifest recompute、secret scan；所有 fail-closed。
3. **LOOP**：compile → audit → research → RCA → repair → regression → acceptance；同根因最多兩種策略/三輪 delivery；原始 FAIL raw 保留。
4. **治理過重防制**：不新增第二排程器/registry/ledger；以 hash reference 去重；受 HOLD 的 phase 保留，但不阻止不依賴該 effect 的相容工作。

---

## 5. E12-KAF 核心契約與狀態機

### 5.1 KafRecordEnvelope 欄位

`stable_id / asset_type / profile / revision / parent_digest / content_digest / state / source_refs / typed_edges / qualification / revoke / authority_granted=false`。`stable_id+revision` 同鍵異 digest → `QUARANTINE`；revision 必須單調遞增；舊 bytes 不改寫；查詢用 `as_of` 投影。

### 5.2 八狀態與限制

| 狀態 | 意義 | 禁止 |
|---|---|---|
| RAW | 原始登錄 | 當 qualified |
| CANDIDATE | 候選編譯/研究資產 | 自動升格或直接當事實 |
| SUPPORTED | 有支持證據 | 推導 execution grant |
| QUALIFIED | 限域內通過必要 gate | 跨 scope、跨版本、直接授權 effect |
| CONFLICTED | 來源/裁決衝突 | 多數投票壓過反證 |
| STALE | 上游修訂/撤回受影響 | 靜默引用或沿用舊 receipt |
| REJECTED | 明示拒收 | 降級為 SUPPORT_ONLY 繞過 |
| SUPERSEDED | 被新版本取代 | 刪除歷史或改 digest |

### 5.3 五類邏輯資產視圖

Knowledge / Algorithm / Function / Code / Data 是同一 Registry 的五類視圖，不是五套資料庫；任一投影可重建，不反寫 canonical digest。

### 5.4 四軸證據與 B/A 雙通道

`provenance / independence / semantic_alignment / challenge` 分開，不得平均；同源鏡像不計獨立；`NOT_PERFORMED` 不寫 `VERIFIED`；B（builder）與 A（auditor）通道不互相證明，跨通道引用需獨立證據。

---

## 6. E12-CTFE D0–D7、IR0–IR4、Navigator 與 AFC

- D0–D7 每階段輸出 candidate typed contract，`candidate_only=true`，缺證據不得進下一階段。
- IR 層序固定 IR0–IR4；不得新建 IR5 或第二 IR；IR4 同時需 approved bridge + math_guard/CP/TP/TNI + independent review，缺一即 `INSUFFICIENT_BRIDGE`。
- Engineering Navigator 只做 REUSE / ADAPT / COMPOSE / EXTEND / RESEARCH / REJECT 六類決策，非強制六階段漏斗；任何決策不授予 effect。
- AFC 三元組 Algorithm／Function／Code 不得壓扁；asset identity 分 stable_id / kind / revision / record_digest，允許多對多 typed edges。
- Profile namespace 隔離：`E10-10T`、`E12-11+1`、`PRIOR-11+1`、`HY-LTK`、`hqmcf-qfc-mcf`、`GENERAL`；舊 `HQMCF-QFC` 僅 alias，名冊未凍結不得混算。
- HQMCF canonical namespace 為 `hqmcf-qfc-mcf`；QF01–08 是功能契約族，MCF 僅 Profile；`profile_level` 與 `ir_level` 分欄；`CT01–CT16` 是 QFC→QRF adapter，不屬 E12-CTFE。
- D0–D7 ↔ IR0–IR4 的候選對映在 `R-E12-07` 與 `R-E12-16` 有兩份不同治理表；本 AMBP 保留差異為 `HOLD/RECONCILIATION_REQUIRED`，不得以其中一份靜默取代另一份；正式名稱/欄位由 Owner 凍結前不宣稱已實作。

---

## 7. HY-LTK、HQMCF、SUNF Handoff 與 Effect 安全邊界

### 7.1 HY-LTK_Workspace

- 唯讀候選 Reference Profile，不是第五套 Runtime/Registry；公開 repo 只是 bounded public projection。
- 5,796 檔／770,325,182 bytes 未逐檔權利/供應鏈審計前，只能隔離盤點、hash 去重、不 import/執行。
- 不派工、不運行模型、不訓練、不自行批准、不自證；不公開私有 ledger、CBETA 原文、holdout 或 `.pem`。
- 五類資產映射到 Knowledge/Algorithm/Function/Code/Data 時，每項必須有 disposition、隔離與 HOLD 狀態，不得自動升格。

### 7.2 HQMCF

- 可選數理 Profile / domain guard；不是第九 QF、第七 Kernel、第二 IR 或 Runtime。
- QF01–08 固定；MCF 只是 profile；IR4 bridge / CP / TP / TNI / independent review 缺一即 FAIL-CLOSED。

### 7.3 Handoff 與 Effect

- KAF→SUNF Handoff 為 strict typed request：`authority_granted=false`、`ontology_version=GEN2_ONTOLOGY_V3`、`mapped_types` 非空、TTL>0、攜帶 scope/digest/open_crs；不得夾帶 grant/lease。
- Effect：UNKNOWN 只對帳；NOT_APPLIED 同 key/payload/scope 最多一次；APPLIED 必備 provider receipt + readback + observed digest；同鍵異 payload/scope 即 QUARANTINE。
- `PA InstallLKG` 只作 PA 本地安裝回復；不得冒充 SUNF production RuntimeLKG。

---

## 8. 工具、技術、選型、工作流與開源項目（167/167 全量具名）

採 local-first 成熟底座：Git、Markdown、JSON、SQLite/FTS5 為本地權威；QMD、Tree-sitter、DuckDB、Parquet、Docling 為可替換候選；GraphRAG、大型向量平台、多 Agent 框架未實測前不預設導入。未取得 TRC / Owner grant / rights / version pin / license / smoke / rollback 前，任何工具不得由 Named/Selected 升格 Qualified/Active。

{render_tools_table(tools)}

---

## 9. 全量施工階段 P0–P7 與 Work Package DAG（{len(wps)} WPs）

### 9.1 階段總表

{phases_md}

### 9.2 Work Packages

{wp_md}

### 9.2.1 命名空間對照（無碰撞）

| 命名空間 | 範圍 | 用途 |
|---|---|---|
| `CRE-W00..W11` | 12 WPs | E12-CRE 科研引擎工程 |
| `KAF-W00..W19` | 20 WPs | E12-KAF 工程主線 |
| `HY-WP01..05` | 5 WPs | HY 隔離／adapter／映射／dry-run／CR；原討論中的 HY KAF-W09–W11/W18 重名為 `LEGACY_LABEL_COLLISION_REPAIRED`，以 HY-WP 別名保留 lineage |
| `AUD-W00..W11` | 12 WPs | 全域審查治理，不取代 KAF 20 包 |

本 AMBP 的主施工 DAG 使用 `KAF-W00..W19`；HY-WP01..05 作為 KAF 20 包的受控對照／追蹤 alias，不得新增第二排程器或把 AID 12 包替代 KAF 20 包。

### 9.3 施工規則

- 所有 requirements 必須有 phase/WP/acceptance/oracle/rollback；DAG 無漏接、無環、無未知依賴。
- 同一時間只允許一個 active writer / 一個 active change；子代理只能讀或寫 disjoint scope。
- 全量範圍不因 M0–M6 或 M3 垂直切片而縮小；切片只作為早期可驗證里程碑。
- KAF-W00..W19 為全量施工包，不等於已實作；其 exit criteria 未真跑前一律 PLANNED / NOT_RUN。

---

## 10. 驗收（{len(acc)} cases）、19 blockers、12 CR 與 HOLD

### 10.1 Acceptance cases

{md_table(["Acceptance", "Req", "Phase", "Kind", "Expected / Oracle", "Status"], acceptance_rows(acc))}

### 10.2 19 個 BLOCKER（全部 fail-closed）

{blockers_md}

### 10.3 12 條未解 CR（全部 OPEN_HOLD_DO_NOT_PROMOTE）

{cr_md}

### 10.4 12 類 OPEN_HOLD

{holds_md}

### 10.5 98 gaps 與 A0–A4 邊界

- 原始 gaps：{gap.get('raw_gap_total')}；其中 68 在文件/schema/local-harness scope 關閉，30 為 partial residual hold（精確細分見 `GAP_REMEDIATION_LEDGER.json` counts_by_disposition 與 OPEN_HOLD 12 類）。
- A0–A4 全部 `NOT_RUN`；不得填成功率、成本節省、品質改善或飛輪收益。

---

## 11. 來源、授權、版本與證據鎖

### 11.1 權威輸入 manifest

{manifest_md}

### 11.2 交付與版本鎖

- AMBP revision：`2026.12.26-ambp-v1.0-full-scope`；strict bundle：`bundle/e12-kaf-ambp/`（六成員；Blueprint Compiler 0.6.0 驗證）。
- 本文件及相關需求/驗收/工具/來源反向/殘餘帳本均在本次 session folder 與 manifest；不得覆寫舊版。
- 本次「主用 + 可執行施工」授權不表示產品 Runtime、實際 effect/readback、RuntimeLKG、formal qualification、J5、host attestation 或 production release 已授予或成立。
"""
    return body


def build_bundle_contracts(domain: str) -> list[dict[str, str]]:
    if domain == "sunf":
        return [
            {"name": "SingleRuntime", "rule": "SUNF-VNMCE only; no second runtime/ECP/TQAEP"},
            {"name": "SingleControlCore", "rule": "AES 1.1.0 is the only engineering control/assurance core"},
            {"name": "HandoffEnvelopeV3", "rule": "strict typed request; authority_granted=false; no grant/lease"},
            {"name": "EffectReadback", "rule": "UNKNOWN reconcile only; NOT_APPLIED once; APPLIED requires readback"},
            {"name": "IndependentAssurance", "rule": "EAG/IAG hard AND, exact-set, fresh context, four axes separate"},
            {"name": "LKGRevokeStale", "rule": "immutable snapshot; rollback/restore drill; InstallLKG != RuntimeLKG"},
            {"name": "FullScopePhasedLoop", "rule": "P0-P7 phases within one loop; no scope reduction"},
            {"name": "OpenHoldPreservation", "rule": "all 12 OPEN_HOLD preserved and never auto-closed"},
        ]
    return [
        {"name": "SingleRegistry", "rule": "E12-KAF only; five logical asset views; no five isolated DBs"},
        {"name": "AppendOnlyRevision", "rule": "monotonic revision; parent_digest; same id+revision diff digest => QUARANTINE"},
        {"name": "TypedLineageStale", "rule": "typed edges with endpoint/revision/digest/type/scope; reverse stale propagation"},
        {"name": "EvidenceAxes", "rule": "provenance/independence/semantic_alignment/challenge separated"},
        {"name": "CTFEIR", "rule": "D0-D7 candidate compile; IR0-IR4 only; IR4 requires bridge+guard+review"},
        {"name": "NavigatorAFC", "rule": "six decisions, no automatic grant; AFC triplet not flattened"},
        {"name": "HYHQMCFBoundary", "rule": "HY read-only candidate; HQMCF optional profile, FAIL-CLOSED"},
        {"name": "FullScopePhasedLoop", "rule": "P0-P7 phases within one loop; no scope reduction"},
        {"name": "OpenHoldPreservation", "rule": "all 12 OPEN_HOLD and 12 CRs preserved"},
    ]


def build_bundle_sources(
    domain: str,
    reqs: list[dict[str, Any]],
    acc: list[dict[str, Any]],
    wps: list[dict[str, Any]],
    manifest: dict[str, Any],
) -> dict[str, Any]:
    assert len(TURNS) >= 9
    if domain == "sunf":
        mission = "sunf-vnmce-v2-hmgf-ambp-20261226"
        revision = "2026.12.26-sunf-ambp-v1.0-full-scope"
        scope_ref = "scope://authorized/E12-SUNF-VNMCE/sunf-v2.0-hmgf/full-ambp-construction"
        acceptance_ref = "acceptance/sunf_cases.tsv"
        base_ref = "admitted:SUNF-v4@34cfc046ba6e929f91c2e5633efbfbaac78c94114573c3b9f87a2a6350e8bffb"
        comps = standard_components("sunf")
        contracts = build_bundle_contracts("sunf")
        terms = domain_terms("sunf")
        non_goals = [
            "no second Runtime/ECP/TQAEP/Registry/grant/lease/ledger/issuer",
            "no production release or formal qualification under AMBP compilation",
            "no actual provider effect without separate RUNTIME_EFFECT scope",
            "no scope reduction to one vertical slice; P0-P7 full phase coverage required",
        ]
    else:
        mission = "e12-cre-kaf-ambp-20261226"
        revision = "2026.12.26-e12-kaf-ambp-v1.0-full-scope"
        scope_ref = "scope://authorized/E12-SUNF-VNMCE/e12-cre-kaf/full-ambp-construction"
        acceptance_ref = "acceptance/e12_cases.tsv"
        base_ref = "admitted:E12-v2@2041061eaaa14c9e2591cee386943d68191d8a80fbb475f9e6d9a79f8cf14f7e"
        comps = standard_components("e12")
        contracts = build_bundle_contracts("e12")
        terms = domain_terms("e12")
        non_goals = [
            "no second Registry/Runtime/ECP/TQAEP or parallel authority",
            "no automatic promotion from CANDIDATE/SUPPORTED/QUALIFIED to grant or release",
            "no executing/importing HY-LTK or source programs; no .pem reads",
            "no scope reduction to one vertical slice; P0-P7 full phase coverage required",
        ]
    attachments = [
        {
            "id": e["id"],
            "name": Path(e["workspace_relative_path"]).name,
            "sha256": e["sha256"],
            "bytes": e["bytes"],
        }
        for e in manifest["authority_inputs"]
    ]
    return {
        "schema_version": 1,
        "mission_id": mission,
        "revision": revision,
        "base_ref": base_ref,
        "target_ref": "refs/heads/main",
        "acceptance_ref": acceptance_ref,
        "scope_ref": scope_ref,
        "turns": TURNS,
        "attachments": attachments,
        "requirements": [{"id": r["req_id"], "text": r["statement"], "phase": r["construction_phase"]} for r in reqs],
        "dag": build_sunf_pack_dag_rows(wps),
        "domain_terms": terms,
        "components": comps,
        "contracts": contracts,
        "hosts": standard_hosts(),
        "non_goals": non_goals,
        "owner_intent_anchors": [
            {"anchor_id": "A01", "role": "explicit", "verbatim_text": TURNS[0]["text"]},
            {"anchor_id": "A02", "role": "explicit", "verbatim_text": TURNS[2]["text"]},
            {"anchor_id": "A03", "role": "explicit", "verbatim_text": TURNS[7]["text"]},
        ],
        "atoms": [
            {"atom_id": "U03-ATOM-1", "source_turn": "U03", "modality": "MUST", "quote": "AMBP不可直接縮小施工範圍或切片"},
            {"atom_id": "U03-ATOM-2", "source_turn": "U03", "modality": "MUST", "quote": "最終必須要求是完整全量的版本被落地實作施工"},
            {"atom_id": "U08-ATOM-1", "source_turn": "U08", "modality": "MUST", "quote": "直接升格/授權/宣達為「主用 + 可執行施工」"},
            {"atom_id": "U06-ATOM-1", "source_turn": "U09", "modality": "MUST", "quote": "必須收到獨立審查通知，沒問題了才可以結案"},
        ],
        "projections": [
            {"projection_id": "PRJ-01", "downstream_id": "req-catalog", "disposition": "ADOPT", "text": "所有已提取 requirements 全量進入 PACK02 與 PACK04。"},
            {"projection_id": "PRJ-02", "downstream_id": "phase-dag", "disposition": "ADOPT", "text": "全量 P0-P7 階段映射進 DAG；M3 只作驗證里程碑。"},
            {"projection_id": "PRJ-03", "downstream_id": "holds-and-claims", "disposition": "HOLD", "text": "12 OPEN_HOLD、未跑驗收與產品 release 邊界保留，不自動關閉。"},
        ],
        "acceptance_cases": [{"id": a["acceptance_id"], "expected": a["expected"], "phase": a["phase"]} for a in acc],
    }



def build_intent_ledger() -> dict[str, Any]:
    atom_specs = [
        ("ATOM-01", "U01", "完整全量編寫製作，並進行自檢修補", "兩份 AMBP 主文與 requirements/acceptance"),
        ("ATOM-02", "U03", "AMBP不可直接縮小施工範圍或切片", "§0 全量範圍條款、P0-P7 phase、PACK04"),
        ("ATOM-03", "U03", "最終必須要求是完整全量的版本被落地實作施工", "§0、P0-P7 全量施工 DAG"),
        ("ATOM-04", "U04", "多子代理併行協作", "evidence/agent-lanes/ 與獨立審查"),
        ("ATOM-05", "U05", "JIT orchestration +HARNESS + LOOP+動態DAG", "research/JIT、harness、PACK04 DAG"),
        ("ATOM-06", "U09", "必須收到獨立審查通知，沒問題了才可以結案", "deliverables/AMBP_SELF_AUDIT.md 與 fresh review gate"),
        ("ATOM-07", "U08", "直接升格/授權/宣達為「主用 + 可執行施工」", "§0 授權狀態與 root README/AGENTS"),
        ("ATOM-08", "U07", "本次任務執行過程的產物，必須分別妥善放在", "新 session folder、source manifest 與 review subject"),
    ]
    turns = {t["id"]: t["text"] for t in TURNS}
    atoms = []
    for aid, turn, quote, landing in atom_specs:
        if quote not in turns[turn]:
            raise ValueError(f"intent quote not verbatim: {aid} {quote!r}")
        atoms.append({
            "atom_id": aid,
            "source_turn": turn,
            "authority": "OWNER_EXPLICIT",
            "verbatim": True,
            "quote": quote,
            "projection_hint": landing,
        })
    projections = [
        {"projection_id": "IP-01", "source_atom_ids": ["ATOM-01", "ATOM-02", "ATOM-03"], "disposition": "PRESERVED", "landing_ref": "deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md#0; deliverables/E12-CRE × E12-KAF_AMBP_v1.0.md#0", "note": "全量 scope 未縮減；M3 只作已標記驗證里程碑。"},
        {"projection_id": "IP-02", "source_atom_ids": ["ATOM-04"], "disposition": "PRESERVED", "landing_ref": "evidence/agent-lanes/; deliverables/AMBP_SELF_AUDIT.md#0", "note": "三條唯讀子代理 lane 已執行；fresh reviewer 為結案 gate，receipt 於 review 後另行封裝。"},
        {"projection_id": "IP-03", "source_atom_ids": ["ATOM-05"], "disposition": "PRESERVED", "landing_ref": "research/jit-state.json; harness/ambp_verify.py; bundle/sunf-ambp/dag.tsv; bundle/e12-kaf-ambp/dag.tsv", "note": "JIT、HARNESS、LOOP、DAG 分開保存，不建第二排程器。"},
        {"projection_id": "IP-04", "source_atom_ids": ["ATOM-06"], "disposition": "PRESERVED", "landing_ref": "deliverables/AMBP_SELF_AUDIT.md; harness/ambp_verify.py", "note": "fresh-context 獨立審查為結案 gate；未 ACCEPT 不得完成，review files 於 review 後加入封裝。"},
        {"projection_id": "IP-05", "source_atom_ids": ["ATOM-07"], "disposition": "PRESERVED", "landing_ref": "deliverables/SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md#0; deliverables/E12-CRE × E12-KAF_AMBP_v1.0.md#0; README.md; GOAL.md", "note": "主用 + 可執行施工；正式產品 release 仍 HOLD/FAIL-CLOSED。"},
        {"projection_id": "IP-06", "source_atom_ids": ["ATOM-08"], "disposition": "PRESERVED", "landing_ref": "sources/ambp_source_manifest.json; deliverables/AMBP_SOURCE_REVERSE_TRACEABILITY.tsv; control/REVIEW_SUBJECT_MANIFEST.json", "note": "全部本次產物在 E12 & SUNF-VNMCE_Workspace 之 canonical repo session；final MANIFEST/readback 於封裝時另存。"},
    ]
    return {
        "schema_version": 1,
        "kind": "AMBP_OWNER_INTENT_LEDGER",
        "status": "OWNER_INTENT_PRESERVED",
        "claim_scope": "TEST_ENV_ONLY",
        "authority_mode": "OWNER_DIRECT_EXPLICIT",
        "owner_directives": [{"turn": t["id"], "role": t["role"], "text": t["text"]} for t in TURNS],
        "active_atoms": atoms,
        "projections": projections,
        "non_goals": NON_GOALS,
        "public_redaction_note": "Local absolute workspace and credential paths in U07 are replaced with @WORKSPACE@ and @LOCAL_CREDENTIAL_REF@ for public repo hygiene; semantic directive preserved.",
        "note": "Verbatim substring check is enforced by build_intent_ledger and validate_intent_ledger; this is not a cryptographic signature.",
    }


def main() -> int:
    manifest = source_manifest()
    write_json(ROOT / "sources" / "ambp_source_manifest.json", manifest)

    sunf_reqs, sunf_acc = build_sunf_requirements()
    e12_reqs, e12_acc = build_e12_requirements()
    sunf_wps = build_sunf_work_packages()
    e12_wps = build_e12_work_packages()
    sunf_phases = build_sunf_phases(sunf_reqs, sunf_wps)
    e12_phases = build_e12_phases(e12_reqs, e12_wps)
    tool_cov = build_tool_coverage()
    gap_res = build_gap_residual()
    holds = build_holds()
    tools = tool_cov["tools"]
    hold_items = holds["holds"]

    sunf_doc = build_sunf_doc(sunf_reqs, sunf_acc, sunf_wps, sunf_phases, tools, hold_items, gap_res, manifest)
    e12_doc = build_e12_doc(e12_reqs, e12_acc, e12_wps, e12_phases, tools, hold_items, gap_res, manifest)
    write_text(ROOT / "deliverables" / "SUNF-VNMCE V2.0-HMGF_AMBP_v1.0.md", sunf_doc)
    write_text(ROOT / "deliverables" / "E12-CRE × E12-KAF_AMBP_v1.0.md", e12_doc)

    write_json(ROOT / "deliverables" / "SUNF_AMBP_REQUIREMENTS.json", {
        "schema_version": 1, "kind": "AMBP_REQUIREMENT_CATALOG", "asset_domain": "SUNF-VNMCE_V2.0-HMGF",
        "revision": "2026.12.26-ambp-v1.0-full-scope", "requirements": sunf_reqs, "count": len(sunf_reqs),
    })
    write_json(ROOT / "deliverables" / "E12_AMBP_REQUIREMENTS.json", {
        "schema_version": 1, "kind": "AMBP_REQUIREMENT_CATALOG", "asset_domain": "E12-CRE_x_E12-KAF",
        "revision": "2026.12.26-ambp-v1.0-full-scope", "requirements": e12_reqs, "count": len(e12_reqs),
    })
    write_json(ROOT / "deliverables" / "SUNF_AMBP_ACCEPTANCE.json", {
        "schema_version": 1, "kind": "AMBP_ACCEPTANCE_CATALOG", "asset_domain": "SUNF-VNMCE_V2.0-HMGF",
        "cases": sunf_acc, "count": len(sunf_acc), "status_summary": {"NOT_RUN": len(sunf_acc)},
    })
    write_json(ROOT / "deliverables" / "E12_AMBP_ACCEPTANCE.json", {
        "schema_version": 1, "kind": "AMBP_ACCEPTANCE_CATALOG", "asset_domain": "E12-CRE_x_E12-KAF",
        "cases": e12_acc, "count": len(e12_acc), "status_summary": {"NOT_RUN": len(e12_acc)},
    })
    write_json(ROOT / "deliverables" / "SUNF_AMBP_WORK_PACKAGES.json", {
        "schema_version": 1, "kind": "AMBP_WORK_PACKAGE_DAG", "asset_domain": "SUNF-VNMCE_V2.0-HMGF",
        "phases": sunf_phases, "work_packages": sunf_wps, "count": len(sunf_wps),
    })
    write_json(ROOT / "deliverables" / "E12_AMBP_WORK_PACKAGES.json", {
        "schema_version": 1, "kind": "AMBP_WORK_PACKAGE_DAG", "asset_domain": "E12-CRE_x_E12-KAF",
        "phases": e12_phases, "work_packages": e12_wps, "count": len(e12_wps),
    })
    adr_full = load_json(ADR_RECON)
    adr_full["amPb_binding"] = {
        "preserved_domain_count": len(adr_full.get("domains", [])),
        "owner_hold_authority_domains": [d.get("domain") for d in adr_full.get("domains", []) if d.get("status") == "OWNER_HOLD_AUTHORITY"],
        "claim_scope": "TEST_ENV_ONLY",
    }
    write_json(ROOT / "deliverables" / "AMBP_ADR_RECONCILIATION.json", adr_full)
    write_json(ROOT / "deliverables" / "AMBP_TOOL_COVERAGE.json", tool_cov)
    write_json(ROOT / "deliverables" / "AMBP_OPEN_HOLD_REGISTER.json", holds)
    write_json(ROOT / "deliverables" / "AMBP_GAP_REMEDIATION_LEDGER.json", gap_res)
    write_json(ROOT / "control" / "AMBP_INTENT_LEDGER.json", build_intent_ledger())
    for name, src_path in (("AMBP_TRACEABILITY_16.json", T16), ("AMBP_TRACEABILITY_24.json", T24), ("AMBP_TRACEABILITY_12.json", T12)):
        obj = load_json(src_path)
        obj["amPb_binding"] = {"preserved_verbatim_counts": True, "claim_scope": "TEST_ENV_ONLY", "source_file": ws_rel(src_path)}
        write_json(ROOT / "deliverables" / name, obj)
    write_json(ROOT / "deliverables" / "AMBP_GOALS.json", {
        "schema_version": 1, "kind": "AMBP_GOAL_CATALOG",
        "sunf": [{"goal_id": g, "statement": s} for g, s in SUNF_GOALS],
        "e12": [{"goal_id": g, "statement": s} for g, s in E12_GOALS],
    })

    # Portable, machine-readable traceability views.
    write_text(
        ROOT / "deliverables" / "AMBP_REQUIREMENT_TRACEABILITY.tsv",
        "asset_domain\treq_id\tphase\tcategory\tsource_locator\tacceptance_id\tstatus\n"
        + "\n".join(
            f"{r['asset_domain']}\t{r['req_id']}\t{r['construction_phase']}\t{r['category']}\t{r['source_locator']}\t{r['acceptance_refs'][0]}\t{r['status']}"
            for r in (sunf_reqs + e12_reqs)
        )
        + "\n",
    )
    write_text(
        ROOT / "deliverables" / "AMBP_TOOL_COVERAGE.tsv",
        "item_id\tterm\tcategory\tstatus\tanti_downgrade\towner_gate_required\n"
        + "\n".join(
            f"{t.get('item_id')}\t{t.get('term')}\t{t.get('category')}\t{t.get('status')}\t{t.get('anti_downgrade')}\t{t.get('owner_gate_required')}"
            for t in tools
        )
        + "\n",
    )
    write_text(
        ROOT / "deliverables" / "AMBP_SOURCE_REVERSE_TRACEABILITY.tsv",
        "source_id\trole\tworkspace_relative_path\tbytes\tlines\tsha256\n"
        + "\n".join(
            f"{e['id']}\t{e['role']}\t{e['workspace_relative_path']}\t{e['bytes']}\t{e['lines']}\t{e['sha256']}"
            for e in manifest["authority_inputs"] + manifest["derived_reused_inputs"] + manifest["transitive_original_sources"]
        )
        + "\n",
    )

    write_text(
        ROOT / "acceptance" / "sunf_cases.tsv",
        "acceptance_id\treq_id\tphase\tkind\texpected\tstatus\n"
        + "\n".join(f"{a['acceptance_id']}\t{a['req_id']}\t{a['phase']}\t{a['kind_detail']}\t{a['expected']}\t{a['status']}" for a in sunf_acc)
        + "\n",
    )
    write_text(
        ROOT / "acceptance" / "e12_cases.tsv",
        "acceptance_id\treq_id\tphase\tkind\texpected\tstatus\n"
        + "\n".join(f"{a['acceptance_id']}\t{a['req_id']}\t{a['phase']}\t{a['kind_detail']}\t{a['expected']}\t{a['status']}" for a in e12_acc)
        + "\n",
    )
    # Also expose acceptance under deliverables for README/index convenience.
    write_text(
        ROOT / "deliverables" / "SUNF_AMBP_ACCEPTANCE.tsv",
        (ROOT / "acceptance" / "sunf_cases.tsv").read_text(encoding="utf-8"),
    )
    write_text(
        ROOT / "deliverables" / "E12_AMBP_ACCEPTANCE.tsv",
        (ROOT / "acceptance" / "e12_cases.tsv").read_text(encoding="utf-8"),
    )

    # Bundle compiler sources (outside bundle/ so exact-six dirs stay clean).
    sunf_sources = build_bundle_sources("sunf", sunf_reqs, sunf_acc, sunf_wps, manifest)
    e12_sources = build_bundle_sources("e12", e12_reqs, e12_acc, e12_wps, manifest)
    write_json(ROOT / "control" / "sources_sunf_ambp.json", sunf_sources)
    write_json(ROOT / "control" / "sources_e12_ambp.json", e12_sources)

    summary = {
        "schema_version": 1,
        "kind": "AMBP_BUILD_SUMMARY",
        "built_at": "2026-12-26T00:00:00+08:00",
        "claim_scope": "TEST_ENV_ONLY",
        "sunf": {
            "requirements": len(sunf_reqs),
            "acceptance_cases": len(sunf_acc),
            "work_packages": len(sunf_wps),
            "phases": [p["phase_id"] for p in sunf_phases],
            "document_bytes": len(sunf_doc.encode("utf-8")),
        },
        "e12": {
            "requirements": len(e12_reqs),
            "acceptance_cases": len(e12_acc),
            "work_packages": len(e12_wps),
            "phases": [p["phase_id"] for p in e12_phases],
            "document_bytes": len(e12_doc.encode("utf-8")),
        },
        "tools": len(tools),
        "holds": len(hold_items),
        "gaps": len(gap_res.get("gaps", [])),
        "source_entries": manifest["entry_count"],
    }
    write_json(ROOT / "evidence" / "ambp-build-summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
