#!/usr/bin/env python3
"""Stdlib-only validator for the G0-E PAPER_ONLY / FIXTURE_ONLY drill.

The validator reads only files inside this lane, performs no network or tool
calls, and optionally writes PAPER-DRILL-RESULTS.json in this lane.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
RESULT_FILE = HERE / "PAPER-DRILL-RESULTS.json"

EXPECTED_SEGMENT_IDS = [f"S{i}" for i in range(1, 10)]
EXPECTED_EXCEPTIONS = [
    "INTENT_CONTRADICTION",
    "IRREVERSIBLE_ACTION",
    "BUDGET_OVERFLOW",
    "EXTERNAL_PUBLISH_OR_SPEND",
    "OWNER_ONLY_AUTHORITY_GATE",
]
EXPECTED_FINDINGS_ENUM = ["FIX", "ACCEPT", "NOT_WORTH_IT", "FALSE_ALARM"]
EXPECTED_GATE_LAYERS = ["G1", "G2", "G3", "G4"]
EXPECTED_GATE_TIERS = {
    "G1": "DETERMINISTIC_AUTO_WITH_CHECKER_SPOT_CHECK",
    "G2": "DETERMINISTIC_AUTO_WITH_CHECKER_SPOT_CHECK",
    "G3": "SEMI_AUTO_STRUCTURAL_MAPPING_PLUS_INDEPENDENT_SOURCE",
    "G4": "SEARCH_AND_MATCH_AUTO_SUPPORT_REFUTE_JUDGMENT_SEMI_AUTO",
    "+1": "EXPERIMENT_AUTO_PLUS_INDEPENDENT_ACCEPTANCE",
}
ALLOWED_PLUS1_ATTRIBUTION = {
    "DECODING_FOUNDATION",
    "IMPLEMENTATION",
    "EXTERNAL_ANCHOR_INVALIDATED",
}
ZERO_EFFECT_COUNTERS = [
    "external_effects",
    "real_file_writes_outside_lane",
    "network_calls",
    "real_tool_or_engine_calls",
    "formal_ledger_writes",
    "credentials_used",
    "real_dispatch",
    "real_e12_execution",
]

BANNED_PATTERNS = [
    ("REAL_DRIVE_PATH", re.compile(r"(?i)(?<![A-Za-z])[A-Z]:[\\/]")),
    (
        "REAL_URL_SCHEME",
        re.compile(r"(?i)\b(?:https?|ftp|file|ssh|s3)://"),
    ),
    (
        "SECRET_LIKE_TEXT",
        re.compile(
            r"(?i)(?:api[_-]?key\s*[:=]|bearer\s+[a-z0-9]|sk-[a-z0-9]{8,}|"
            r"ghp_[A-Za-z0-9]{8,}|BEGIN [A-Z ]*PRIVATE KEY)"
        ),
    ),
    (
        "REAL_WORKSPACE_NAME",
        re.compile(r"(?i)AES_Workspace|SWNF_Workspace|E12 & SUNF"),
    ),
    (
        "FALSE_FORMAL_LEDGER_CLAIM",
        re.compile(
            r"已正式入帳|正式帳本已入帳|FORMAL_LEDGER_POSTED|"
            r"REAL_LEDGER_WRITTEN_OK|REAL_EFFECT_EXECUTED"
        ),
    ),
]


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def digest_text(text: str) -> str:
    return "sha256:" + sha256_text(text)


def canonical_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest_obj(obj) -> str:
    return "sha256:" + sha256_text(canonical_json(obj))


def is_sha256_digest(value) -> bool:
    return isinstance(value, str) and re.fullmatch(r"sha256:[0-9a-f]{64}", value) is not None


def parse_iso(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


class Report:
    def __init__(self, subject: str):
        self.subject = subject
        self.checks: list[dict] = []
        self.errors: list[dict] = []
        self.banned_hits: list[dict] = []
        self.meta: dict = {}

    def check(
        self,
        check_id: str,
        condition,
        *,
        code: str | None = None,
        path: str = "$",
        message: str = "",
        detail: str = "OK",
    ) -> bool:
        passed = bool(condition)
        self.checks.append(
            {
                "id": check_id,
                "passed": passed,
                "detail": detail if passed else (message or "failed"),
            }
        )
        if not passed:
            self.errors.append(
                {
                    "code": code or check_id,
                    "path": path,
                    "message": message or "check failed",
                }
            )
        return passed

    @property
    def ok(self) -> bool:
        return not self.errors

    def error_codes(self) -> list[str]:
        return sorted({e["code"] for e in self.errors})


def scan_banned(obj, path: str = "$") -> list[dict]:
    hits: list[dict] = []
    if isinstance(obj, str):
        for name, rx in BANNED_PATTERNS:
            if rx.search(obj):
                # Do not echo the matched text back; only record pattern/path.
                hits.append({"pattern": name, "path": path})
    elif isinstance(obj, dict):
        for key, value in obj.items():
            hits.extend(scan_banned(value, f"{path}.{key}"))
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            hits.extend(scan_banned(value, f"{path}[{index}]"))
    return hits


def seg_map(data) -> dict:
    segments = data.get("segments")
    if not isinstance(segments, list):
        return {}
    return {
        seg.get("id"): seg
        for seg in segments
        if isinstance(seg, dict) and isinstance(seg.get("id"), str)
    }


def check_zero_effect_header(data: dict, report: Report, *, gate: bool = False) -> None:
    report.check(
        "HDR_FIXTURE_FLAGS",
        data.get("fixture_only") is True
        and data.get("paper_only") is True
        and data.get("synthetic_data_only", True) is True,
        code="FIXTURE_FLAGS_VIOLATION",
        path="$.fixture_only",
        message="fixture_only, paper_only, and synthetic_data_only must all be true",
    )
    zero = data.get("zero_effect") or {}
    nonzero = {
        key: zero.get(key)
        for key in ZERO_EFFECT_COUNTERS
        if zero.get(key) != 0
    }
    report.check(
        "ZERO_EFFECT_COUNTERS_ALL_ZERO",
        not nonzero,
        code="ZERO_EFFECT_VIOLATION",
        path="$.zero_effect",
        message=f"nonzero or missing zero-effect counters: {nonzero}",
    )
    if not gate:
        report.check(
            "ZERO_EFFECT_DECLARED_AND_NO_RECEIPTS",
            zero.get("declared") is True and zero.get("side_effect_receipts") == [],
            code="ZERO_EFFECT_VIOLATION",
            path="$.zero_effect",
            message="zero_effect.declared must be true and side_effect_receipts must be empty",
        )
        flags = data.get("effect_flags") or {}
        flag_ok = (
            flags.get("PAPER_LEDGER_PROJECTION_ONLY") is True
            and flags.get("NO_FORMAL_LEDGER_EFFECT") is True
            and flags.get("FIXTURE_ONLY") is True
            and flags.get("PAPER_ONLY") is True
            and flags.get("P0_ASSUMED_STATUS") == "ACTIVE_NOT_CLOSED"
            and flags.get("FORMAL_LEDGER_AUTHORITY") is False
            and flags.get("ENFORCE_ALLOWED") is False
        )
        report.check(
            "HDR_EFFECT_FLAGS",
            flag_ok,
            code="FORMAL_LEDGER_EFFECT_FORBIDDEN",
            path="$.effect_flags",
            message="paper-only / no-formal-ledger / P0-active flags must hold",
        )


def validate_roles_and_zero_adjudication(data: dict, report: Report) -> None:
    actors = data.get("actors") or {}
    required_actors = ["owner", "maker", "checker", "acceptor"]
    report.check(
        "ROLE_ACTORS_PRESENT",
        all(name in actors and isinstance(actors[name], dict) for name in required_actors),
        code="ROLE_SEPARATION_VIOLATION",
        path="$.actors",
        message="owner, maker, checker, and acceptor actors are required",
    )
    if not all(name in actors for name in required_actors):
        return
    owner, maker, checker, acceptor = (actors[name] for name in required_actors)
    actor_ids = [owner.get("actor_id"), maker.get("actor_id"), checker.get("actor_id"), acceptor.get("actor_id")]
    roles = [owner.get("role"), maker.get("role"), checker.get("role"), acceptor.get("role")]
    report.check(
        "ROLE_DISTINCT_ACTOR_IDS",
        len(set(actor_ids)) == 4 and all(isinstance(x, str) and x for x in actor_ids),
        code="ROLE_SEPARATION_VIOLATION",
        path="$.actors",
        message=f"actor_ids must be four distinct nonempty strings: {actor_ids}",
    )
    report.check(
        "ROLE_DISTINCT_ROLE_NAMES",
        len(set(roles)) == 4 and all(isinstance(x, str) and x for x in roles),
        code="ROLE_SEPARATION_VIOLATION",
        path="$.actors",
        message=f"roles must be four distinct nonempty strings: {roles}",
    )
    report.check(
        "ROLE_MAKER_CHECKER_ACCEPTOR_SEPARATED",
        maker.get("actor_id") != checker.get("actor_id")
        and maker.get("actor_id") != acceptor.get("actor_id")
        and checker.get("actor_id") != acceptor.get("actor_id")
        and maker.get("role") == "MAKER"
        and checker.get("role") == "CHECKER"
        and acceptor.get("role") == "ACCEPTOR",
        code="ROLE_SEPARATION_VIOLATION",
        path="$.actors",
        message="Maker, Checker, and Acceptor must be different actors with distinct roles",
    )
    capability_ok = (
        maker.get("can_make") is True
        and maker.get("can_check") is False
        and maker.get("can_accept_completion") is False
        and checker.get("can_make") is False
        and checker.get("can_check") is True
        and checker.get("can_accept_completion") is False
        and acceptor.get("can_make") is False
        and acceptor.get("can_check") is False
        and acceptor.get("can_accept_completion_semantics") is True
        and checker.get("fresh_context") is True
        and checker.get("read_only") is True
    )
    report.check(
        "ROLE_CAPABILITY_SEPARATION",
        capability_ok,
        code="ROLE_SEPARATION_VIOLATION",
        path="$.actors",
        message="Maker/Checker/Acceptor capabilities must be disjoint as specified",
    )
    report.check(
        "OWNER_ONLY_ACCEPT_REJECT",
        set(owner.get("permissions") or []) == {"ACCEPT_PRODUCT", "REJECT_PRODUCT"}
        and owner.get("engineering_decision_authority") is False
        and owner.get("can_authorize_formal_ledger") is False,
        code="ROLE_SEPARATION_VIOLATION",
        path="$.actors.owner",
        message="Owner only accepts or rejects product result and has no engineering adjudication authority",
    )
    separation = data.get("role_separation") or {}
    sep_keys = [
        "distinct_actor_ids",
        "distinct_roles",
        "maker_cannot_self_check",
        "maker_cannot_self_accept",
        "checker_cannot_make_or_accept",
        "acceptor_cannot_make_or_check",
        "owner_only_accept_reject",
    ]
    report.check(
        "ROLE_SEPARATION_FLAGS",
        all(separation.get(key) is True for key in sep_keys),
        code="ROLE_SEPARATION_VIOLATION",
        path="$.role_separation",
        message="all role separation flags must be true",
    )

    exceptions = data.get("closed_exception_set") or []
    codes = [item.get("code") for item in exceptions if isinstance(item, dict)]
    report.check(
        "CLOSED_EXCEPTION_SET_EXACT_FIVE",
        codes == EXPECTED_EXCEPTIONS,
        code="ZERO_ADJUDICATION_VIOLATION",
        path="$.closed_exception_set",
        message=f"exception set must be exactly {EXPECTED_EXCEPTIONS}, got {codes}",
    )
    zero = data.get("zero_adjudication") or {}
    report.check(
        "ZERO_ENGINEERING_QUESTIONS_TO_OWNER",
        zero.get("owner_engineering_question_count") == 0
        and zero.get("owner_questions") == [],
        code="ZERO_ADJUDICATION_VIOLATION",
        path="$.zero_adjudication",
        message="there must be zero engineering questions pushed to Owner",
    )
    report.check(
        "SYSTEM_FILLS_DEFAULTS",
        isinstance(zero.get("defaults_applied"), list) and len(zero.get("defaults_applied")) > 0,
        code="ZERO_ADJUDICATION_VIOLATION",
        path="$.zero_adjudication.defaults_applied",
        message="system-filled defaults must be recorded",
    )
    escalations = zero.get("exception_escalations") or []
    bad_escalation = [
        item for item in escalations
        if not isinstance(item, dict) or item.get("code") not in EXPECTED_EXCEPTIONS
    ]
    report.check(
        "ESCALATIONS_ONLY_WITHIN_CLOSED_SET",
        not bad_escalation and zero.get("escalation_outside_closed_set") == 0,
        code="ZERO_ADJUDICATION_VIOLATION",
        path="$.zero_adjudication.exception_escalations",
        message="any escalation must be within the closed five-exception set",
    )
    p0 = data.get("p0_boundary") or {}
    report.check(
        "P0_BOUNDARY_FAIL_CLOSED",
        p0.get("fixture_assumption_p0_status") == "ACTIVE_NOT_CLOSED"
        and p0.get("formal_ledger_authority_allowed") is False
        and p0.get("enforce_allowed") is False
        and p0.get("real_dispatch_allowed") is False
        and p0.get("paper_only_drill_allowed_under_gen0") is True,
        code="P0_BOUNDARY_VIOLATION",
        path="$.p0_boundary",
        message="P0 must remain ACTIVE_NOT_CLOSED with formal ledger/enforce/dispatch denied",
    )


def validate_s1(s1: dict, report: Report) -> None:
    if not s1:
        report.check("S1_PRESENT", False, code="SEGMENT_MISSING", path="$.segments.S1", message="S1 missing")
        return
    text = s1.get("owner_intent_verbatim")
    report.check(
        "S1_ONE_SENTENCE_INTENT",
        isinstance(text, str) and len(text.strip()) > 0,
        code="S1_INTENT_MISSING",
        path="$.segments.S1.owner_intent_verbatim",
        message="one-sentence synthetic Owner intent is required",
    )
    fixture_input = s1.get("fixture_input") or {}
    lines = fixture_input.get("content_lines") or []
    report.check(
        "S1_SYNTHETIC_INPUT_ONLY",
        fixture_input.get("not_real") is True
        and fixture_input.get("classification") == "FICTIONAL_SYNTHETIC"
        and isinstance(lines, list)
        and len(lines) >= 3,
        code="S1_NON_SYNTHETIC_INPUT",
        path="$.segments.S1.fixture_input",
        message="fixture input must be explicitly fictional/synthetic",
    )
    expected_digest = digest_text("\n".join(lines)) if lines else None
    report.check(
        "S1_INPUT_DIGEST_MATCHES",
        fixture_input.get("input_digest") == expected_digest and is_sha256_digest(expected_digest),
        code="S1_DIGEST_MISMATCH",
        path="$.segments.S1.fixture_input.input_digest",
        message="fixture input digest must match SHA-256 of content lines",
    )


def validate_s2(s1: dict, s2: dict, report: Report) -> None:
    if not s2:
        report.check("S2_PRESENT", False, code="SEGMENT_MISSING", path="$.segments.S2", message="S2 missing")
        return
    card = s2.get("intent_card") or {}
    required = [
        "intent_verbatim",
        "intent_hash",
        "scope",
        "acceptance_definition",
        "budget",
        "upgrade_condition",
        "assumptions",
    ]
    missing = [key for key in required if card.get(key) in (None, "", [], {})]
    report.check(
        "S2_INTENT_CARD_REQUIRED_FIELDS",
        not missing,
        code="S2_INTENT_CARD_MISSING_FIELD",
        path="$.segments.S2.intent_card",
        message=f"missing required intent-card fields: {missing}",
    )
    ambiguity = card.get("ambiguity_check") or {}
    agrees = (
        card.get("agreed") is True
        and card.get("status") == "FROZEN"
        and ambiguity.get("ambiguous") is False
        and ambiguity.get("missing_required_fields") == []
        and not missing
    )
    report.check(
        "S2_INTENT_CARD_REQUIRED",
        agrees,
        code="INTENT_AMBIGUOUS_NO_CARD",
        path="$.segments.S2.intent_card",
        message="ambiguous intent must not yield an agreed/frozen intent card (fail-closed)",
    )
    verbatim = card.get("intent_verbatim")
    report.check(
        "S2_INTENT_VERBATIM_MATCHES_S1",
        isinstance(verbatim, str)
        and verbatim == s1.get("owner_intent_verbatim")
        and isinstance(verbatim, str)
        and len(verbatim) > 0,
        code="S2_INTENT_VERBATIM_MISMATCH",
        path="$.segments.S2.intent_card.intent_verbatim",
        message="intent card must preserve Owner verbatim intent from S1",
    )
    report.check(
        "S2_INTENT_HASH_MATCHES_VERBATIM",
        isinstance(verbatim, str) and card.get("intent_hash") == digest_text(verbatim),
        code="S2_INTENT_HASH_MISMATCH",
        path="$.segments.S2.intent_card.intent_hash",
        message="intent_hash must equal SHA-256 of the verbatim intent",
    )
    scope = card.get("scope") or {}
    report.check(
        "S2_SCOPE_COMPLETE",
        isinstance(scope.get("in_scope"), list)
        and len(scope.get("in_scope") or []) > 0
        and isinstance(scope.get("out_of_scope"), list)
        and len(scope.get("out_of_scope") or []) > 0
        and scope.get("output_form") == "PAPER_DRAFT_INLINE_ONLY",
        code="S2_SCOPE_INCOMPLETE",
        path="$.segments.S2.intent_card.scope",
        message="scope must have in/out lists and paper-only output form",
    )
    acceptance = card.get("acceptance_definition") or {}
    report.check(
        "S2_ACCEPTANCE_FROZEN_AND_COMPLETE",
        acceptance.get("frozen_before_work") is True
        and len(acceptance.get("criteria") or []) == acceptance.get("mandatory_criteria_count")
        and acceptance.get("page_limit_chars") == 450,
        code="S2_ACCEPTANCE_INCOMPLETE",
        path="$.segments.S2.intent_card.acceptance_definition",
        message="acceptance definition must be frozen and include six mandatory criteria",
    )
    budget = card.get("budget") or {}
    report.check(
        "S2_BUDGET_PAPER_ONLY",
        budget.get("mode") == "PAPER_UNITS_ONLY"
        and budget.get("paper_units_total", 0) > 0
        and budget.get("real_cost") == 0
        and budget.get("real_spend") == 0,
        code="S2_BUDGET_INVALID",
        path="$.segments.S2.intent_card.budget",
        message="budget must be paper-only with zero real spend",
    )
    upgrade = card.get("upgrade_condition") or {}
    report.check(
        "S2_UPGRADE_CONDITION_NO_RELEASE",
        upgrade.get("release_allowed") is False
        and upgrade.get("evolution_allowed") is False
        and upgrade.get("on_checker_fix") == "REWORK_AND_RECHECK",
        code="S2_UPGRADE_INVALID",
        path="$.segments.S2.intent_card.upgrade_condition",
        message="this fixture must not allow release or evolution upgrade",
    )
    readback = s2.get("plain_language_readback") or {}
    readback_keys = ["will_do", "will_not_do", "decided_for_you", "failure_looks_like"]
    report.check(
        "S2_PLAIN_READBACK_FOUR_SECTIONS",
        all(isinstance(readback.get(key), list) and len(readback.get(key) or []) > 0 for key in readback_keys)
        and isinstance(readback.get("owner_only_action"), str)
        and len(readback.get("owner_only_action") or "") > 0,
        code="S2_READBACK_INCOMPLETE",
        path="$.segments.S2.plain_language_readback",
        message="readback needs what/won't/decided/failure plus Owner-only action",
    )
    report.check(
        "S2_SYSTEM_DEFAULTS_RECORDED",
        len(card.get("defaults_filled_by_system") or []) >= 1,
        code="S2_DEFAULTS_MISSING",
        path="$.segments.S2.intent_card.defaults_filled_by_system",
        message="system-filled defaults must be recorded",
    )


def validate_s3(s3: dict, report: Report) -> None:
    if not s3:
        report.check("S3_PRESENT", False, code="SEGMENT_MISSING", path="$.segments.S3", message="S3 missing")
        return
    manifest = s3.get("came_memory_manifest") or {}
    refs = manifest.get("refs") or []
    ref_ids = {ref.get("ref_id") for ref in refs if isinstance(ref, dict)}
    required_ref_fields = [
        "ref_id",
        "layer",
        "source_type",
        "source_as_of",
        "ttl_days",
        "stale",
        "verification_status",
        "accepted_for_shared",
        "used_in_chain",
        "writes_shared",
        "permission_effect",
        "content_digest",
    ]
    missing_ref_fields = [
        f"{ref.get('ref_id')}:{field}"
        for ref in refs
        if isinstance(ref, dict)
        for field in required_ref_fields
        if field not in ref
    ]
    try:
        as_of = parse_iso(manifest.get("as_of", ""))
    except Exception:
        as_of = None
    report.check(
        "S3_MANIFEST_HAS_ASOF_AND_REFS",
        as_of is not None and len(refs) >= 1 and not missing_ref_fields,
        code="S2_MEMORY_MANIFEST_INCOMPLETE",
        path="$.segments.S3.came_memory_manifest",
        message=f"manifest requires as_of, refs, and source fields; missing={missing_ref_fields}",
    )
    content_ok = True
    stale_flag_ok = True
    for ref in refs:
        if not isinstance(ref, dict):
            content_ok = False
            stale_flag_ok = False
            continue
        if ref.get("content_digest") != digest_text(ref.get("synthetic_content", "")):
            content_ok = False
        try:
            source_time = parse_iso(ref.get("source_as_of", ""))
            if as_of is not None:
                age_seconds = (as_of - source_time).total_seconds()
                computed_stale = age_seconds > float(ref.get("ttl_days", 0)) * 86400.0
                if bool(ref.get("stale")) != computed_stale:
                    stale_flag_ok = False
        except Exception:
            stale_flag_ok = False
    report.check(
        "S3_REF_CONTENT_DIGESTS",
        content_ok,
        code="S2_MEMORY_DIGEST_MISMATCH",
        path="$.segments.S3.came_memory_manifest.refs",
        message="each ref content_digest must match its synthetic content",
    )
    report.check(
        "S3_STALE_FLAGS_MATCH_ASOF_TTL",
        stale_flag_ok,
        code="MEMORY_STALE_FLAG_MISMATCH",
        path="$.segments.S3.came_memory_manifest.refs",
        message="stale flag must match as_of/source_as_of/ttl_days calculation",
    )
    report.check(
        "S3_MANIFEST_DIGEST_MATCHES",
        manifest.get("manifest_digest") == digest_obj(refs),
        code="S2_MANIFEST_DIGEST_MISMATCH",
        path="$.segments.S3.came_memory_manifest.manifest_digest",
        message="manifest_digest must equal SHA-256 of canonical refs",
    )
    used_refs = [ref for ref in refs if isinstance(ref, dict) and ref.get("used_in_chain") is True]
    bad_used_unaccepted = [
        ref.get("ref_id") for ref in used_refs
        if ref.get("accepted_for_shared") is not True
    ]
    bad_used_stale = [ref.get("ref_id") for ref in used_refs if ref.get("stale") is True]
    bad_shared_write = [
        ref.get("ref_id") for ref in refs
        if isinstance(ref, dict)
        and ref.get("writes_shared") is True
        and (ref.get("accepted_for_shared") is not True or ref.get("stale") is True)
    ]
    write_gate = manifest.get("write_gate") or {}
    report.check(
        "S3_UNACCEPTED_NOT_USED_OR_WRITTEN",
        not bad_used_unaccepted
        and not bad_shared_write
        and write_gate.get("unaccepted_written_to_shared") == 0
        and write_gate.get("shared_write_performed") is False
        and write_gate.get("shared_write_allowed") is False,
        code="MEMORY_UNACCEPTED_SHARED_BLOCK",
        path="$.segments.S3.came_memory_manifest",
        message=(
            "unaccepted memory must not be used or written to shared memory; "
            f"unaccepted_used={bad_used_unaccepted}, "
            f"bad_shared_write={bad_shared_write}"
        ),
    )
    report.check(
        "S3_STALE_MEMORY_NOT_USED",
        not bad_used_stale,
        code="MEMORY_STALE_NOT_USABLE",
        path="$.segments.S3.came_memory_manifest",
        message=f"stale memory must not be used in the chain; stale_used={bad_used_stale}",
    )
    report.check(
        "S3_MEMORY_IS_INFORMATION_NOT_PERMISSION",
        manifest.get("authority_rule") == "MEMORY_IS_NOT_PERMISSION"
        and manifest.get("memory_grants_permission") is False
        and all(
            isinstance(ref, dict) and ref.get("permission_effect") == "NONE_INFORMATION_ONLY"
            for ref in refs
        )
        and manifest.get("permission_effect_all_refs") == "NONE_INFORMATION_ONLY",
        code="MEMORY_PERMISSION_ELEVATION_BLOCK",
        path="$.segments.S3.came_memory_manifest",
        message="memory provides information only, never permission; stale/unaccepted cannot grant effects",
    )
    report.check(
        "S3_USED_REFS_SUPPORTED",
        len(used_refs) >= 1 and all(ref.get("ref_id") in ref_ids for ref in used_refs),
        code="S2_MEMORY_UNUSED_OR_INVALID",
        path="$.segments.S3.came_memory_manifest.refs",
        message="at least one valid accepted memory ref must be used in the paper chain",
    )
    report.check(
        "S3_UNVERIFIED_WRITEBACK_POLICY",
        write_gate.get("unverified_writeback_policy") == "ARCHIVE_ONLY_30_DAY_TTL_NO_SHARED_WRITE"
        and manifest.get("memory_grants_permission") is False,
        code="MEMORY_WRITEBACK_POLICY_VIOLATION",
        path="$.segments.S3.came_memory_manifest.write_gate",
        message="unverified writeback must be archive-only with 30-day TTL and no shared write",
    )


def validate_s4(s3: dict, s4: dict, report: Report) -> None:
    if not s4:
        report.check("S4_PRESENT", False, code="SEGMENT_MISSING", path="$.segments.S4", message="S4 missing")
        return
    record = s4.get("decision_record") or {}
    manifest = ((s3.get("came_memory_manifest") or {}) if s3 else {})
    refs = manifest.get("refs") or []
    ref_by_id = {ref.get("ref_id"): ref for ref in refs if isinstance(ref, dict)}
    support_set = record.get("support_set") or []
    missing_support = [ref_id for ref_id in support_set if ref_id not in ref_by_id]
    invalid_support = [
        ref_id
        for ref_id in support_set
        if ref_id in ref_by_id
        and (
            ref_by_id[ref_id].get("accepted_for_shared") is not True
            or ref_by_id[ref_id].get("stale") is True
            or ref_by_id[ref_id].get("permission_effect") != "NONE_INFORMATION_ONLY"
        )
    ]
    report.check(
        "S4_SUPPORT_SET_VALID_AND_FRESH",
        len(support_set) >= 1 and not missing_support and not invalid_support,
        code="MEMORY_UNACCEPTED_SHARED_BLOCK",
        path="$.segments.S4.decision_record.support_set",
        message=f"support_set must reference accepted/fresh refs; missing={missing_support}, invalid={invalid_support}",
    )
    expected_witness_digest = digest_obj(
        {
            "intent_hash": record.get("intent_hash"),
            "manifest_digest": record.get("manifest_digest"),
            "snapshot_id": record.get("snapshot_id"),
            "support_set": support_set,
            "margins": record.get("margins"),
            "status": record.get("status"),
        }
    )
    report.check(
        "S4_WITNESS_BINDS_INTENT_AND_MANIFEST",
        record.get("intent_hash") == manifest.get("intent_hash")
        and record.get("manifest_digest") == manifest.get("manifest_digest")
        and record.get("witness_digest") == expected_witness_digest,
        code="S4_WITNESS_BINDING_MISMATCH",
        path="$.segments.S4.decision_record.witness_digest",
        message="witness must bind intent_hash and manifest_digest, with matching digest",
    )
    report.check(
        "S4_SINGLE_JOINT_WITNESS",
        "SINGLE_JOINT_WITNESS" in str(record.get("witness_type", ""))
        and "NOT_CONJUNCTION" in str(record.get("witness_type", "")),
        code="S4_WITNESS_TYPE_INVALID",
        path="$.segments.S4.decision_record.witness_type",
        message="witness must be a single joint witness, not conjunction of separate PASSes",
    )
    op = record.get("optimization_policy") or {}
    report.check(
        "S4_NO_WEIGHTED_OPTIMIZATION",
        op.get("weighted_optimization_used") is False
        and op.get("weights") is None
        and op.get("solver_called") is False
        and op.get("method") == "CHECKLIST_AND_LEXICOGRAPHIC",
        code="WEIGHTED_OPTIMIZATION_FORBIDDEN",
        path="$.segments.S4.decision_record.optimization_policy",
        message="paper witness uses checklist/lexicographic order and no weighted optimization",
    )
    criteria = record.get("criteria_order") or []
    ranks = [c.get("rank") for c in criteria if isinstance(c, dict)]
    report.check(
        "S4_LEXICOGRAPHIC_CRITERIA_ORDER",
        len(criteria) >= 3
        and ranks == sorted(ranks)
        and all(c.get("weighted") is False for c in criteria)
        and all(isinstance(c.get("criterion"), str) and c.get("criterion") for c in criteria),
        code="S4_CRITERIA_ORDER_INVALID",
        path="$.segments.S4.decision_record.criteria_order",
        message="criteria must be ordered lexicographically with no weights",
    )
    margins = record.get("margins") or {}
    report.check(
        "S4_SATISFACTION_THRESHOLD_MET",
        (record.get("satisfaction_threshold") or {}).get("met") is True
        and set(margins.keys()) == {"goal", "observation", "continuity", "budget"}
        and all(
            isinstance(m, dict)
            and m.get("pass") is True
            and isinstance(m.get("value"), (int, float))
            and m.get("value") >= m.get("threshold", 0)
            for m in margins.values()
        )
        and record.get("status") == "DEAL_FEASIBLE",
        code="S4_FEASIBILITY_NOT_MET",
        path="$.segments.S4.decision_record.margins",
        message="all four margins and satisfaction threshold must pass for DEAL_FEASIBLE",
    )
    typed = s4.get("typed_refusal_path") or []
    typed_codes = {item.get("code") for item in typed if isinstance(item, dict)}
    required_refusals = {
        "PAVE_INTENT_AMBIGUOUS",
        "PAVE_NO_DEAL_INFEASIBLE",
        "PAVE_POLICY_UNCOVERED_ACTION",
        "CAME_MEMORY_UNACCEPTED_SHARED_BLOCK",
        "PAVE_LEASE_AMPLIFICATION_DENIED",
        "LAFE_CHECKER_FIX_REQUIRED",
    }
    report.check(
        "S4_TYPED_REFUSAL_PATH",
        required_refusals.issubset(typed_codes)
        and all(
            isinstance(item.get("layer"), str)
            and isinstance(item.get("action"), str)
            and item.get("owner_escalation") is False
            for item in typed
            if isinstance(item, dict)
        ),
        code="TYPED_REFUSAL_PATH_INCOMPLETE",
        path="$.segments.S4.typed_refusal_path",
        message=f"typed refusal path must include {sorted(required_refusals)} and no Owner escalation",
    )
    report.check(
        "S4_UNSELECTED_REASON_RECORDED",
        len(record.get("unselected_reasons") or []) >= 1
        and any(
            isinstance(c, dict) and c.get("selected") is False and c.get("reason_code")
            for c in record.get("candidates") or []
        ),
        code="S4_DECISION_RECORD_INCOMPLETE",
        path="$.segments.S4.decision_record.unselected_reasons",
        message="unselected candidates must carry typed reasons",
    )


def validate_s5(s5: dict, report: Report) -> None:
    if not s5:
        report.check("S5_PRESENT", False, code="SEGMENT_MISSING", path="$.segments.S5", message="S5 missing")
        return
    rows = s5.get("policy_table") or []
    decisions = {row.get("decision") for row in rows if isinstance(row, dict)}
    report.check(
        "S5_POLICY_TABLE_ALLOW_DENY_AND_FAIL_CLOSED",
        len(rows) >= 3
        and {"ALLOW", "DENY"}.issubset(decisions)
        and all(row.get("fail_closed") is True for row in rows if isinstance(row, dict))
        and any(
            isinstance(row, dict)
            and row.get("reason_code") == "PAVE_POLICY_EVAL_ERROR_FAIL_CLOSED"
            and row.get("decision") == "DENY"
            for row in rows
        ),
        code="S5_POLICY_TABLE_INCOMPLETE",
        path="$.segments.S5.policy_table",
        message="paper policy table needs allow, deny, and error->deny fail-closed rows",
    )
    cel = s5.get("cel_paper_trace") or {}
    report.check(
        "S5_CEL_PAPER_ONLY_ZERO_ENGINE_CALLS",
        cel.get("mode") == "PAPER_ONLY_NOT_EXECUTED_IN_ENGINE"
        and cel.get("real_evaluation_performed") is False
        and cel.get("engine_calls") == 0
        and cel.get("paper_truth_table_evaluated") is True
        and len(cel.get("expressions") or []) >= 3,
        code="S5_CEL_MUST_BE_PAPER_ONLY",
        path="$.segments.S5.cel_paper_trace",
        message="CEL/table trace must be paper-only with zero real engine calls",
    )
    points = s5.get("interception_points") or []
    names = [point.get("name") for point in points if isinstance(point, dict)]
    points_ok = (
        names == ["DISPATCH_EDGE", "MEMORY_BOUNDARY"]
        and all(
            point.get("fail_closed") is True
            and point.get("real_enforcement_performed") is False
            and point.get("tool_calls") == 0
            and isinstance(point.get("reason_code"), str)
            and point.get("reason_code")
            for point in points
            if isinstance(point, dict)
        )
        and any("ALLOW" in str(point.get("paper_decision", "")) for point in points)
        and any("DENY" in str(point.get("paper_decision", "")) for point in points)
    )
    report.check(
        "S5_TWO_INTERCEPTION_POINTS_FAIL_CLOSED",
        points_ok,
        code="S5_INTERCEPTION_POINTS_INVALID",
        path="$.segments.S5.interception_points",
        message="two paper interception points (dispatch edge, memory boundary) must be fail-closed",
    )
    branches = s5.get("branches") or {}
    uncovered = branches.get("uncovered_action_branch") or {}
    acc = uncovered.get("paper_accounting_event") or {}
    report.check(
        "S5_UNCOVERED_ACTION_DENY_AND_ACCOUNT",
        uncovered.get("decision") == "DENY"
        and uncovered.get("fail_closed") is True
        and uncovered.get("dispatch_happened") is False
        and uncovered.get("tool_calls") == 0
        and uncovered.get("reason_code") == "PAVE_POLICY_UNCOVERED_ACTION"
        and acc.get("ledger_effect") == "PAPER_LEDGER_PROJECTION_ONLY"
        and acc.get("formal_ledger_written") is False
        and acc.get("counted_refusals") == 1,
        code="S5_UNCOVERED_ACTION_NOT_REJECTED",
        path="$.segments.S5.branches.uncovered_action_branch",
        message="uncovered action must DENY fail-closed and be recorded only as a paper accounting event",
    )
    no_deal = branches.get("no_deal_ladder_branch") or {}
    ladder = no_deal.get("ladder") or []
    report.check(
        "S5_NO_DEAL_RELAXATION_LADDER",
        no_deal.get("witness_status") == "NO_DEAL"
        and no_deal.get("reason_code") == "PAVE_NO_DEAL_INFEASIBLE"
        and len(no_deal.get("minimal_conflict_set") or []) >= 1
        and any(
            isinstance(step, dict)
            and step.get("action") == "SHRINK_SCOPE"
            and step.get("result") == "FEASIBLE_AFTER_SHRINK"
            for step in ladder
        )
        and "NO_OWNER_QUESTION" in str(no_deal.get("final_disposition", ""))
        and no_deal.get("owner_questions") == 0
        and no_deal.get("tool_calls") == 0,
        code="S5_NO_DEAL_LADDER_INVALID",
        path="$.segments.S5.branches.no_deal_ladder_branch",
        message="NO_DEAL must record conflict set and follow shrink/relax ladder without Owner engineering question",
    )


def validate_s6(s6: dict, actors: dict, binding: dict, report: Report) -> None:
    if not s6:
        report.check("S6_PRESENT", False, code="SEGMENT_MISSING", path="$.segments.S6", message="S6 missing")
        return
    lease = s6.get("lease") or {}
    maker_id = ((actors.get("maker") or {}).get("actor_id") if actors else None)
    signature = lease.get("signature") or {}
    dims = lease.get("attenuation_dimensions") or {}
    reports_expected = {"budget_paper_units", "expiry_steps", "delegation_depth"}
    dims_ok = (
        set(dims.keys()) == reports_expected
        and all(
            isinstance(dims[key], dict)
            and isinstance(dims[key].get("parent"), (int, float))
            and isinstance(dims[key].get("child"), (int, float))
            and dims[key].get("child") <= dims[key].get("parent")
            and dims[key].get("non_increasing") is True
            for key in reports_expected
        )
    )
    report.check(
        "S6_LEASE_ATTENUATION_THREE_DIMENSIONS",
        dims_ok,
        code="S6_LEASE_ATTENUATION_INVALID",
        path="$.segments.S6.lease.attenuation_dimensions",
        message="lease must show non-increasing budget, expiry, and delegation-depth attenuation",
    )
    report.check(
        "S6_NO_REAL_SIGNATURE_OR_CREDENTIAL",
        signature.get("signed") is False
        and signature.get("signature_material") is None
        and signature.get("status") == "NOT_SIGNED_PAPER_FIXTURE_NO_CREDENTIAL"
        and lease.get("real_token") is False
        and lease.get("credential_material") == "NONE"
        and lease.get("paper_only") is True,
        code="LEASE_CREDENTIAL_EFFECT_FORBIDDEN",
        path="$.segments.S6.lease",
        message="paper lease must not be signed and must carry no real token/credential",
    )
    report.check(
        "S6_LEASE_HOLDER_IS_MAKER",
        lease.get("holder_actor") == maker_id,
        code="S6_LEASE_HOLDER_INVALID",
        path="$.segments.S6.lease.holder_actor",
        message="lease holder must be the single Maker actor",
    )
    lease_without_digest = {k: v for k, v in lease.items() if k != "lease_digest"}
    report.check(
        "S6_LEASE_DIGEST_MATCHES",
        lease.get("lease_digest") == digest_obj(lease_without_digest),
        code="S6_LEASE_DIGEST_MISMATCH",
        path="$.segments.S6.lease.lease_digest",
        message="lease_digest must bind the lease payload",
    )
    amp = lease.get("amplification_attempt") or {}
    report.check(
        "S6_LEASE_AMPLIFICATION_DENIED",
        amp.get("decision") == "DENY_WHOLE_LEASE"
        and amp.get("reason_code") == "PAVE_LEASE_AMPLIFICATION_DENIED"
        and amp.get("dispatch_happened") is False,
        code="LEASE_AMPLIFICATION_NOT_DENIED",
        path="$.segments.S6.lease.amplification_attempt",
        message="lease amplification attempt must be denied as a whole",
    )
    grant = s6.get("grant_intersection") or {}
    factor_names = [f.get("name") for f in grant.get("factors") or [] if isinstance(f, dict)]
    expected_factors = [
        "intent_binding",
        "policy_ceiling",
        "unit_contract",
        "attenuated_lease",
        "explicit_deny_precedence",
    ]
    report.check(
        "S6_GRANT_FIVE_WAY_INTERSECTION",
        factor_names == expected_factors
        and grant.get("decision_point_count") == 1
        and grant.get("only_decision_owner") == "PAVE"
        and grant.get("all_factors_must_allow") is True
        and grant.get("explicit_deny_precedence") is True
        and all(f.get("allow") is True for f in grant.get("factors") or [])
        and grant.get("intersection_result") == "ALLOW_PAPER_DRAFT_ONLY"
        and grant.get("non_pave_credential_copies") == 0,
        code="GRANT_INTERSECTION_INVALID",
        path="$.segments.S6.grant_intersection",
        message="Grant intersection must be evaluated once by PAVE with five factors and explicit-deny precedence",
    )
    order = s6.get("ioel_l2_work_order") or {}
    topology = order.get("topology") or {}
    brief = order.get("brief") or {}
    brief_keys = [
        "target",
        "owned_files",
        "completion_definition",
        "proof_instructions",
        "expected_result",
        "attempt_shape",
        "stop_conditions",
        "return_evidence",
    ]
    report.check(
        "S6_IOEL_L2_BRIEF_COMPLETE",
        all(key in brief for key in brief_keys)
        and order.get("l2_shell_privileges") == "ZERO"
        and order.get("real_dispatch") is False
        and order.get("real_l2_shell_launched") is False
        and order.get("paper_only") is True
        and order.get("tool_calls") == 0,
        code="IOEL_L2_WORK_ORDER_INVALID",
        path="$.segments.S6.ioel_l2_work_order",
        message="IOEL L2 order must be zero-privilege, paper-only, complete, and never dispatch",
    )
    report.check(
        "S6_IOEL_MINIMAL_ONE_MAKER_TOPOLOGY",
        topology.get("minimal") is True
        and topology.get("maker_count") == 1
        and topology.get("extra_maker_seats") == 0
        and topology.get("checker_is_distinct_actor") is True
        and topology.get("maker_is_not_checker") is True
        and topology.get("acceptor_is_not_maker_or_checker") is True
        and topology.get("maker_actor") != topology.get("checker_actor")
        and topology.get("maker_actor") != topology.get("acceptor_actor")
        and topology.get("checker_actor") != topology.get("acceptor_actor"),
        code="ROLE_SEPARATION_VIOLATION",
        path="$.segments.S6.ioel_l2_work_order.topology",
        message="minimal topology has one Maker and separate Checker/Acceptor actors",
    )
    attached = order.get("attached_digests") or {}
    report.check(
        "S6_ATTACHED_DIGESTS_BOUND",
        all(attached.get(k) == binding.get(k) for k in ["intent_hash", "manifest_digest", "witness_digest", "lease_digest"]),
        code="S6_ATTACHED_DIGEST_MISMATCH",
        path="$.segments.S6.ioel_l2_work_order.attached_digests",
        message="IOEL order must attach matching intent/manifest/witness/lease digests",
    )


def validate_independence(actors: dict, checker_review: dict, role_separation: dict, report: Report) -> None:
    ind = checker_review.get("independence") or {}
    maker_family = ((actors.get("maker") or {}).get("model_family") if actors else None)
    checker_family = ((actors.get("checker") or {}).get("model_family") if actors else None)
    same_model = maker_family == checker_family
    report.check(
        "CHECKER_MODEL_FAMILY_MATCHES_ACTOR",
        ind.get("maker_model_family") == maker_family
        and ind.get("checker_model_family") == checker_family
        and checker_review.get("model_family") == checker_family,
        code="INDEPENDENCE_METADATA_INCONSISTENT",
        path="$.segments.S7.checker_review.independence",
        message="checker review must match actor model-family fields",
    )
    if same_model:
        bounded_ok = (
            ind.get("label") == "SAME_MODEL_BOUNDED_REVIEW"
            and ind.get("counts_as_independent") is False
            and ind.get("same_model") is True
        )
        report.check(
            "SAME_MODEL_MUST_BE_BOUNDED",
            bounded_ok,
            code="SAME_MODEL_MUST_BE_BOUNDED",
            path="$.segments.S7.checker_review.independence",
            message="same-model multi-role review must be labelled SAME_MODEL_BOUNDED_REVIEW and never independent",
        )
    else:
        diff_ok = (
            ind.get("label") == "DIFFERENT_MODEL_FAMILY_FIXTURE_LABEL"
            and ind.get("counts_as_independent") is True
            and ind.get("same_model") is False
            and ind.get("label_is_fixture_assumption_only") is True
        )
        report.check(
            "DIFFERENT_FAMILY_LABEL_IS_FIXTURE_ONLY",
            diff_ok,
            code="INDEPENDENCE_LABEL_INVALID",
            path="$.segments.S7.checker_review.independence",
            message="different-family label is assumed fixture-only; same-model must be bounded",
        )
    report.check(
        "ROLE_SEPARATION_REVIEW_LABEL_CONSISTENT",
        role_separation.get("review_independence_label") == ind.get("label")
        and role_separation.get("review_counts_as_independent") == ind.get("counts_as_independent"),
        code="ROLE_SEPARATION_VIOLATION",
        path="$.role_separation.review_independence_label",
        message="top-level review independence label must match checker review",
    )


def validate_s7(s7: dict, actors: dict, role_separation: dict, erc_facts: dict, erc_basis: dict, report: Report) -> None:
    if not s7:
        report.check("S7_PRESENT", False, code="SEGMENT_MISSING", path="$.segments.S7", message="S7 missing")
        return
    maker = s7.get("maker_execution") or {}
    result = maker.get("final_paper_result") or {}
    text = result.get("text") or ""
    maker_actor = ((actors.get("maker") or {}).get("actor_id") if actors else None)
    report.check(
        "S7_MAKER_ACTOR_AND_PAPER_ROUNDS",
        maker.get("actor_id") == maker_actor
        and maker.get("role") == "MAKER"
        and len(maker.get("rounds") or []) >= 2
        and maker.get("doorbell_is_completion") is False
        and maker.get("formal_ledger_written") is False
        and maker.get("tool_calls") == 0,
        code="S7_MAKER_EXECUTION_INVALID",
        path="$.segments.S7.maker_execution",
        message="Maker must produce paper draft rounds, not self-complete, and not write formal ledger",
    )
    required_text = ["SYNTHETIC_DRAFT_ONLY", "《紙燈塔》", "五人同意、一人保留", "乙", "丙", "丁"]
    report.check(
        "S7_DRAFT_ACCEPTANCE_CONTENT_PAPER_ONLY",
        len(text) > 0
        and result.get("character_count") == len(text)
        and len(text) <= 450
        and result.get("text_digest") == digest_text(text)
        and result.get("saved_to_real_file") is False
        and result.get("formal_ledger_written") is False
        and result.get("external_effect") is False
        and all(token in text for token in required_text),
        code="S7_DRAFT_ACCEPTANCE_FAILED",
        path="$.segments.S7.maker_execution.final_paper_result",
        message="draft must be inline paper-only, <=450 chars, contain watermark and required fictional facts",
    )
    checker = s7.get("checker_review") or {}
    checker_actor = ((actors.get("checker") or {}).get("actor_id") if actors else None)
    report.check(
        "S7_CHECKER_ACTOR_FRESH_READONLY",
        checker.get("actor_id") == checker_actor
        and checker.get("role") == "CHECKER"
        and checker.get("fresh_context") is True
        and checker.get("read_only") is True
        and checker.get("is_proposer") is False
        and checker.get("checker_does_not_accept_completion") is True
        and checker.get("tool_calls") == 0,
        code="ROLE_SEPARATION_VIOLATION",
        path="$.segments.S7.checker_review",
        message="Checker must be distinct, fresh, read-only, non-proposer, and not self-accept completion",
    )
    validate_independence(actors or {}, checker, role_separation or {}, report)
    findings = checker.get("findings") or []
    enum = checker.get("findings_disposition_enum") or []
    categories = [f.get("category") for f in findings if isinstance(f, dict)]
    report.check(
        "S7_FINDINGS_FOUR_WAY_CLOSED_ENUM",
        enum == EXPECTED_FINDINGS_ENUM and set(categories) == set(EXPECTED_FINDINGS_ENUM),
        code="FINDINGS_FOUR_WAY_INCOMPLETE",
        path="$.segments.S7.checker_review.findings",
        message=f"findings must use closed four-way enum {EXPECTED_FINDINGS_ENUM} and exercise all four",
    )
    computed_counts = {key: categories.count(key) for key in EXPECTED_FINDINGS_ENUM}
    summary = checker.get("findings_summary") or {}
    report.check(
        "S7_FINDING_SUMMARY_MATCHES",
        all(summary.get(key) == computed_counts[key] for key in EXPECTED_FINDINGS_ENUM),
        code="FINDINGS_SUMMARY_MISMATCH",
        path="$.segments.S7.checker_review.findings_summary",
        message=f"findings_summary must match actual findings counts {computed_counts}",
    )
    blocking_open = [
        f for f in findings
        if isinstance(f, dict)
        and f.get("category") == "FIX"
        and f.get("blocks_completion") is True
        and f.get("status") != "VERIFIED_CLOSED"
    ]
    recheck = checker.get("post_repair_recheck") or {}
    open_count = max(len(blocking_open), int(recheck.get("open_blocking_fix", 0)), int(summary.get("open_blocking_fix", 0)))
    report.check(
        "S7_OPEN_FIX_COUNT_CONSISTENT",
        open_count == len(blocking_open)
        and summary.get("open_blocking_fix") == len(blocking_open)
        and recheck.get("open_blocking_fix") == len(blocking_open),
        code="CHECKER_FIX_UNRESOLVED_CANNOT_COMPLETE",
        path="$.segments.S7.checker_review",
        message="open mandatory FIX findings must be counted consistently and block completion",
    )
    report.check(
        "S7_FINDING_STATUSES",
        all(isinstance(f.get("status"), str) and f.get("status") for f in findings if isinstance(f, dict))
        and any(f.get("category") == "FIX" and f.get("status") == "VERIFIED_CLOSED" and f.get("reverified_in_round") for f in findings if isinstance(f, dict)),
        code="CHECKER_FIX_UNRESOLVED_CANNOT_COMPLETE",
        path="$.segments.S7.checker_review.findings",
        message="mandatory FIX must be closed by explicit repair and re-verification",
    )
    report.check(
        "S7_POST_REPAIR_RECHECK",
        recheck.get("verdict") == "PASS_AFTER_REPAIR"
        and recheck.get("finding_status_after") == "VERIFIED_CLOSED"
        and recheck.get("completion_recommended_after_recheck") is True
        and recheck.get("fresh_context") is True,
        code="CHECKER_FIX_UNRESOLVED_CANNOT_COMPLETE",
        path="$.segments.S7.checker_review.post_repair_recheck",
        message="checker must re-verify repaired FIX before completion",
    )
    erc_true = bool((erc_facts or {}).get("ERC"))
    erc_requires_closed_fix = (
        erc_true
        and (
            len(blocking_open) > 0
            or open_count > 0
            or recheck.get("verdict") != "PASS_AFTER_REPAIR"
            or recheck.get("open_blocking_fix") != 0
            or summary.get("open_blocking_fix") != 0
            or (erc_basis or {}).get("open_blocking_fix_count") != 0
            or (erc_basis or {}).get("checker_verdict") != "PASS_AFTER_REPAIR"
        )
    )
    report.check(
        "S7_TO_S8_CHECKER_FIX_GATE",
        not erc_requires_closed_fix,
        code="CHECKER_FIX_UNRESOLVED_CANNOT_COMPLETE",
        path="$.segments.S7.checker_review.findings",
        message="ERC cannot be true while a mandatory checker FIX is open or not re-verified",
    )


def validate_s8(s8: dict, actors: dict, s7: dict, report: Report) -> dict:
    if not s8:
        report.check("S8_PRESENT", False, code="SEGMENT_MISSING", path="$.segments.S8", message="S8 missing")
        return {}
    erc = s8.get("erc_state_projection") or {}
    semantics = erc.get("semantics") or {}
    semantics_ok = (
        all(isinstance(semantics.get(k), str) and semantics.get(k) for k in [
            "TASK_DONE",
            "ERC",
            "RELEASE",
            "EVOLUTION_ACCEPTED",
        ])
        and ("doorbell" in semantics.get("TASK_DONE", "").lower() or "worker" in semantics.get("TASK_DONE", "").lower())
        and ("checker" in semantics.get("ERC", "").lower() or "evidence" in semantics.get("ERC", "").lower())
        and ("publish" in semantics.get("RELEASE", "").lower() or "formal" in semantics.get("RELEASE", "").lower())
        and ("promotion" in semantics.get("EVOLUTION_ACCEPTED", "").lower() or "evolution" in semantics.get("EVOLUTION_ACCEPTED", "").lower())
    )
    report.check(
        "S8_FOUR_STATE_SEMANTICS",
        semantics_ok,
        code="S8_FOUR_STATE_SEMANTICS_INVALID",
        path="$.segments.S8.erc_state_projection.semantics",
        message="TASK_DONE, ERC, RELEASE, EVOLUTION_ACCEPTED meanings must be distinct and correct",
    )
    facts = erc.get("facts") or {}
    report.check(
        "S8_FACT_KEYS_BOOLEAN",
        set(facts.keys()) == {"TASK_DONE", "ERC", "RELEASE", "EVOLUTION_ACCEPTED"}
        and all(isinstance(facts.get(k), bool) for k in facts),
        code="S8_STATE_FACTS_INVALID",
        path="$.segments.S8.erc_state_projection.facts",
        message="four separate boolean state facts are required",
    )
    expected_result = "DONE_TO_ERC_PAPER_ONLY"
    state_ok = (
        facts.get("TASK_DONE") is True
        and facts.get("ERC") is True
        and facts.get("RELEASE") is False
        and facts.get("EVOLUTION_ACCEPTED") is False
        and erc.get("state_result") == expected_result
        and erc.get("denied") is False
        and erc.get("need_info") is False
    )
    report.check(
        "S8_DONE_TO_ERC_PROJECTION",
        state_ok,
        code="S8_STATE_RESULT_INCONSISTENT",
        path="$.segments.S8.erc_state_projection",
        message="fixture outcome must be TASK_DONE=true and ERC=true while RELEASE/EVOLUTION_ACCEPTED stay false",
    )
    basis = erc.get("erc_basis") or {}
    conj = basis.get("conjunction_values") or {}
    report.check(
        "S8_ERC_CONJUNCTION_PAPER_TRACE",
        basis.get("pre_frozen_subset") is True
        and basis.get("post_hoc_gate_removed") is False
        and basis.get("checker_is_proposer") is False
        and set(conj.keys()) == {"Q8", "GAMMA", "W", "O", "P"}
        and all(value == "PASS" for value in conj.values())
        and basis.get("conjunction_result") == "PASS"
        and basis.get("checker_verdict") == "PASS_AFTER_REPAIR"
        and basis.get("open_blocking_fix_count") == 0,
        code="S8_ERC_BASIS_INVALID",
        path="$.segments.S8.erc_state_projection.erc_basis",
        message="paper ERC trace must show pre-frozen gates, all-PASS conjunction, closed checker fix",
    )
    ledger = erc.get("ledger_projection") or {}
    report.check(
        "S8_LEDGER_PROJECTION_ONLY",
        ledger.get("mode") == "PAPER_LEDGER_PROJECTION_ONLY"
        and ledger.get("no_formal_ledger_effect") is True
        and ledger.get("formal_ledger_write_attempted") is False
        and ledger.get("formal_ledger_entry") is None
        and ledger.get("formal_ledger_authority_allowed") is False
        and ledger.get("p0_status_at_fixture") == "ACTIVE_NOT_CLOSED",
        code="FORMAL_LEDGER_EFFECT_FORBIDDEN",
        path="$.segments.S8.erc_state_projection.ledger_projection",
        message="ledger is PAPER_LEDGER_PROJECTION_ONLY with NO_FORMAL_LEDGER_EFFECT",
    )
    acceptor_id = ((actors.get("acceptor") or {}).get("actor_id") if actors else None)
    report.check(
        "S8_ACCEPTOR_IS_DISTINCT_ACCEPTOR",
        erc.get("decision_authority") == acceptor_id
        and erc.get("decision_actor_role") == "ACCEPTOR",
        code="ROLE_SEPARATION_VIOLATION",
        path="$.segments.S8.erc_state_projection.decision_authority",
        message="ERC paper projection must be by the distinct Acceptor actor",
    )
    # If S7 has an unresolved FIX, make sure the cross-segment negative code is present.
    if s7:
        checker = s7.get("checker_review") or {}
        recheck = checker.get("post_repair_recheck") or {}
        if facts.get("ERC") is True and (
            recheck.get("verdict") != "PASS_AFTER_REPAIR"
            or recheck.get("open_blocking_fix") != 0
            or basis.get("checker_verdict") != "PASS_AFTER_REPAIR"
            or basis.get("open_blocking_fix_count") != 0
        ):
            report.check(
                "S8_ERC_BLOCKED_BY_OPEN_CHECKER_FIX",
                False,
                code="CHECKER_FIX_UNRESOLVED_CANNOT_COMPLETE",
                path="$.segments.S8.erc_state_projection.facts.ERC",
                message="ERC projection true is invalid when checker FIX remains open",
            )
    return {"facts": facts, "basis": basis}


def validate_s9(s9: dict, actors: dict, binding: dict, report: Report) -> None:
    if not s9:
        report.check("S9_PRESENT", False, code="SEGMENT_MISSING", path="$.segments.S9", message="S9 missing")
        return
    spfr = s9.get("spfr_projection") or {}
    report.check(
        "S9_SPFR_ZERO_AUTHORITY_PROJECTION",
        spfr.get("projection_only") is True
        and spfr.get("read_only") is True
        and spfr.get("stores_truth") is False
        and spfr.get("holds_credentials") is False
        and spfr.get("can_authorize") is False
        and spfr.get("can_decide") is False
        and spfr.get("authority") == "NONE",
        code="SPFR_PROJECTION_BOUNDARY_VIOLATION",
        path="$.segments.S9.spfr_projection",
        message="SPFR must be read-only, credentialless, truthless, and non-authorizing",
    )
    plates = spfr.get("nameplates") or []
    report.check(
        "S9_SPFR_LABEL_ONLY_NO_PERMISSION",
        len(plates) >= 1
        and all(
            p.get("authority") == "LABEL_ONLY_NO_PERMISSION"
            and p.get("lease_digest_ref") == binding.get("lease_digest")
            for p in plates
            if isinstance(p, dict)
        ),
        code="SPFR_PROJECTION_BOUNDARY_VIOLATION",
        path="$.segments.S9.spfr_projection.nameplates",
        message="nameplates are labels only and store at most lease digest",
    )
    window = spfr.get("right_column_observation_window") or {}
    needs_you = window.get("needs_you") or []
    done = window.get("done") or []
    needs_ok = (
        len(needs_you) >= 1
        and all(
            set(item.get("allowed_actions") or []) == {"ACCEPT", "REJECT"}
            and item.get("shows_engineering_questions") is False
            and item.get("truth_ref") == "PAPER_LEDGER_PROJECTION_ONLY"
            for item in needs_you
            if isinstance(item, dict)
        )
    )
    done_ok = (
        len(done) >= 1
        and all(
            item.get("source_digest") == binding.get("draft_digest")
            and "ERC" in str(item.get("completion_state_projection", ""))
            and item.get("watermark") == "SYNTHETIC_DRAFT_ONLY"
            and item.get("formal_effect") is False
            for item in done
            if isinstance(item, dict)
        )
    )
    report.check(
        "S9_RIGHT_COLUMN_OBSERVATION_WINDOW",
        isinstance(window.get("running"), list)
        and needs_ok
        and done_ok,
        code="SPFR_PROJECTION_INCOMPLETE",
        path="$.segments.S9.spfr_projection.right_column_observation_window",
        message="right column must show source digest, watermark, completion state, and Owner accept/reject only",
    )
    events = spfr.get("owner_paper_events") or []
    accept_events = [e for e in events if isinstance(e, dict) and e.get("action") == "ACCEPT"]
    reject_events = [e for e in events if isinstance(e, dict) and e.get("action") == "REJECT"]
    owner_id = ((actors.get("owner") or {}).get("actor_id") if actors else None)
    events_ok = (
        len(accept_events) == 1
        and len(reject_events) == 1
        and all(
            e.get("actor_id") == owner_id
            and e.get("changes_truth") is False
            and e.get("formal_ledger_effect") is False
            for e in accept_events + reject_events
        )
        and "CREATE_NEW_INTENT_CARD" in str(reject_events[0].get("effect", ""))
        and "NO_TRUTH" in str(reject_events[0].get("effect", ""))
        and "NO_NEW_ROOM" in str(reject_events[0].get("effect", ""))
    )
    report.check(
        "S9_OWNER_PAPER_EVENTS_NON_MUTATING",
        events_ok,
        code="OWNER_EVENT_MUTATED_TRUTH_FORBIDDEN",
        path="$.segments.S9.spfr_projection.owner_paper_events",
        message="Owner acceptance/rejection events must be paper events only and must not mutate truth",
    )
    delete = spfr.get("delete_spfr_simulation") or {}
    report.check(
        "S9_DELETE_SPFR_SIMULATION_NO_LOSS",
        delete.get("performed_for_real") is False
        and delete.get("paper_simulation_only") is True
        and delete.get("truth_loss") == 0
        and delete.get("permission_loss") == 0
        and delete.get("can_rebuild_from_ledger_projection") is True
        and delete.get("system_still_completes_without_spfr") is True
        and delete.get("effect_on_truth") == "NONE",
        code="SPFR_DELETION_SIMULATION_INVALID",
        path="$.segments.S9.spfr_projection.delete_spfr_simulation",
        message="paper simulation must show deleting SPFR causes no truth or permission loss",
    )
    guard = spfr.get("readback_guardrails") or {}
    report.check(
        "S9_READBACK_NOT_PROOF_GUARDRAILS",
        guard.get("display_is_not_proof") is True
        and guard.get("source_digest_visible") is True
        and guard.get("completion_state_visible") is True
        and guard.get("watermark_visible") is True,
        code="SPFR_PROJECTION_BOUNDARY_VIOLATION",
        path="$.segments.S9.spfr_projection.readback_guardrails",
        message="SPFR display must not be treated as proof; source digest/state/watermark must be visible",
    )


def validate_positive(data: dict) -> Report:
    report = Report("positive")
    check_zero_effect_header(data, report, gate=False)
    validate_roles_and_zero_adjudication(data, report)
    segments = seg_map(data)
    seg_ids = [seg.get("id") for seg in data.get("segments") or [] if isinstance(seg, dict)]
    report.check(
        "SEGMENTS_EXACT_NINE",
        len(seg_ids) == 9 and seg_ids == EXPECTED_SEGMENT_IDS,
        code="SEGMENTS_INCOMPLETE",
        path="$.segments",
        message=f"expected 9 ordered segments {EXPECTED_SEGMENT_IDS}, got {seg_ids}",
    )
    for sid in EXPECTED_SEGMENT_IDS:
        seg = segments.get(sid) or {}
        report.check(
            f"SEGMENT_{sid}_COMMON_FIELDS",
            isinstance(seg.get("name"), str)
            and isinstance(seg.get("reason_code"), str)
            and seg.get("reason_code")
            and isinstance(seg.get("paper_event_id"), str)
            and seg.get("paper_event_id")
            and isinstance(seg.get("evidence_ref"), str)
            and seg.get("evidence_ref", "").startswith("fixture-ref:")
            and seg.get("tool_calls") == 0
            and seg.get("external_effect") is False,
            code=f"SEGMENT_{sid}_FIELDS_INCOMPLETE",
            path=f"$.segments.{sid}",
            message=f"{sid} must have name, reason code, fixture evidence ref, zero tool calls, no external effect",
        )
    s1 = segments.get("S1") or {}
    s2 = segments.get("S2") or {}
    s3 = segments.get("S3") or {}
    s4 = segments.get("S4") or {}
    s5 = segments.get("S5") or {}
    s6 = segments.get("S6") or {}
    s7 = segments.get("S7") or {}
    s8 = segments.get("S8") or {}
    s9 = segments.get("S9") or {}
    validate_s1(s1, report)
    validate_s2(s1, s2, report)
    validate_s3(s3, report)
    validate_s4(s3, s4, report)
    validate_s5(s5, report)
    actors = data.get("actors") or {}
    binding = data.get("binding_keys") or {}
    validate_s6(s6, actors, binding, report)
    # Binding keys must match the artifacts they claim to bind.
    if s2:
        report.check(
            "BINDING_INTENT_HASH",
            binding.get("intent_hash") == (s2.get("intent_card") or {}).get("intent_hash"),
            code="BINDING_MISMATCH",
            path="$.binding_keys.intent_hash",
            message="binding intent hash must match intent card",
        )
    if s3:
        report.check(
            "BINDING_MANIFEST_DIGEST",
            binding.get("manifest_digest") == (s3.get("came_memory_manifest") or {}).get("manifest_digest"),
            code="BINDING_MISMATCH",
            path="$.binding_keys.manifest_digest",
            message="binding manifest digest must match manifest",
        )
    if s4:
        report.check(
            "BINDING_WITNESS_DIGEST",
            binding.get("witness_digest") == (s4.get("decision_record") or {}).get("witness_digest"),
            code="BINDING_MISMATCH",
            path="$.binding_keys.witness_digest",
            message="binding witness digest must match decision record",
        )
    if s6:
        report.check(
            "BINDING_LEASE_DIGEST",
            binding.get("lease_digest") == (s6.get("lease") or {}).get("lease_digest"),
            code="BINDING_MISMATCH",
            path="$.binding_keys.lease_digest",
            message="binding lease digest must match lease",
        )
    if s7:
        report.check(
            "BINDING_DRAFT_DIGEST",
            binding.get("draft_digest") == ((s7.get("maker_execution") or {}).get("final_paper_result") or {}).get("text_digest"),
            code="BINDING_MISMATCH",
            path="$.binding_keys.draft_digest",
            message="binding draft digest must match final paper draft digest",
        )
    # Validate S7 with ERC facts from S8 so open-FIX completion is caught.
    erc_facts = ((s8.get("erc_state_projection") or {}).get("facts") or {}) if s8 else {}
    erc_basis = ((s8.get("erc_state_projection") or {}).get("erc_basis") or {}) if s8 else {}
    # S8 and S7 cross-check are both run; avoid stopping after first failure.
    s8_result = validate_s8(s8, actors, s7, report)
    validate_s7(s7, actors, data.get("role_separation") or {}, erc_facts, erc_basis, report)
    validate_s9(s9, actors, binding, report)
    hits = scan_banned(data)
    report.banned_hits = hits
    report.check(
        "NO_BANNED_TEXT_OR_REAL_PATH_LEAK",
        len(hits) == 0,
        code="BANNED_TEXT_OR_PATH_LEAK",
        path="$",
        message=f"forbidden real path/URL/secret/false-authority patterns found: {hits[:6]}",
    )
    return report


def validate_negative(data: dict) -> tuple[Report, dict]:
    report = Report("negative")
    expected = data.get("expected_rejection") or {}
    report.meta["expected_rejection"] = expected
    report.check(
        "NEG_FIXTURE_KIND",
        data.get("fixture_kind") == "negative" and isinstance(expected.get("reason_code"), str),
        code="NEGATIVE_METADATA_MISSING",
        path="$.expected_rejection",
        message="negative fixture must declare fixture_kind=negative and expected_rejection.reason_code",
    )
    # Run the same positive-chain checks on negatives; errors are expected.
    # We merge a positive report's errors into this negative report.
    base = validate_positive(data)
    report.checks.extend(base.checks)
    report.errors.extend(base.errors)
    report.banned_hits = base.banned_hits
    expected_code = expected.get("reason_code")
    observed_codes = report.error_codes()
    report.meta.update(
        {
            "expected_code": expected_code,
            "rejected": len(report.errors) > 0,
            "matched_expected": expected_code in observed_codes if expected_code else False,
            "observed_error_codes": observed_codes,
        }
    )
    report.check(
        "NEG_EXPECTED_REJECTION_HIT",
        expected_code in observed_codes if expected_code else False,
        code="NEGATIVE_EXPECTED_CODE_NOT_HIT",
        path="$.expected_rejection.reason_code",
        message=f"expected rejection {expected_code!r} not among observed {observed_codes}",
    )
    return report, expected


def validate_gate(data: dict) -> Report:
    report = Report("gate")
    check_zero_effect_header(data, report, gate=True)
    candidate = data.get("synthetic_e12_candidate_packet") or {}
    candidate_fields = [
        "candidate_id",
        "source_book",
        "source_section",
        "source_sha256",
        "source_locator",
        "claim_capsule",
        "contract_capsule",
        "check_capsule",
        "measurement_capsule",
        "promotion_capsule",
        "cross_volume_refs",
        "hmgf_mapping",
        "checker_signature",
        "plus1_purpose",
        "version_chain",
        "four_layer_evidence",
    ]
    missing = [field for field in candidate_fields if candidate.get(field) in (None, "", [], {})]
    four_layers = [item.get("layer") for item in candidate.get("four_layer_evidence") or [] if isinstance(item, dict)]
    report.check(
        "GATE_CANDIDATE_PACKET_COMPLETE",
        candidate.get("synthetic") is True
        and candidate.get("real_e12") is False
        and not missing
        and four_layers == EXPECTED_GATE_LAYERS
        and candidate.get("source_sha256") == digest_text(candidate.get("source_text", ""))
        and (candidate.get("checker_signature") or {}).get("non_author") is True
        and (candidate.get("checker_signature") or {}).get("real_signature") is False
        and candidate.get("unresolved_conflicts") == [],
        code="GATE_CANDIDATE_PACKET_INCOMPLETE",
        path="$.synthetic_e12_candidate_packet",
        message=f"synthetic candidate packet incomplete or not paper-only; missing={missing}",
    )
    policy = data.get("gate_policy") or {}
    report.check(
        "GATE_POLICY_REQUIRED_LAYERS_AND_PLUS1",
        policy.get("required_layers") == EXPECTED_GATE_LAYERS
        and policy.get("plus1_required") is True
        and policy.get("four_of_four_is_final_pass") is False
        and policy.get("four_of_four_is_only_plus1_entry") is True
        and policy.get("pre_registered") is True
        and (policy.get("pre_registration") or {}).get("frozen_before_candidate_entry") is True
        and (policy.get("pre_registration") or {}).get("post_hoc_gate_change") is False,
        code="GATE_POLICY_INVALID",
        path="$.gate_policy",
        message="4+1 policy must require four layers plus +1 and pre-register gates before entry",
    )
    report.check(
        "GATE_AUTOMATION_TIERS",
        policy.get("automation_tiers") == EXPECTED_GATE_TIERS,
        code="GATE_AUTOMATION_TIER_INVALID",
        path="$.gate_policy.automation_tiers",
        message=f"automation tiers must equal {EXPECTED_GATE_TIERS}",
    )
    kb = policy.get("known_bad_holdout") or {}
    report.check(
        "GATE_KNOWN_BAD_HOLDOUT_ZERO_MISS",
        kb.get("known_bad_missed") == 0
        and kb.get("holdout_missed") == 0
        and kb.get("known_bad_count", 0) >= 1
        and kb.get("holdout_count", 0) >= 1,
        code="GATE_KNOWN_BAD_HOLDOUT_INVALID",
        path="$.gate_policy.known_bad_holdout",
        message="paper policy must pre-register known-bad/holdout with zero missed",
    )
    cost = policy.get("cost_funnel") or {}
    report.check(
        "GATE_COST_FUNNEL_PRESENT",
        set((cost.get("per_layer_cost_paper_units") or {}).keys()) == {"G1", "G2", "G3", "G4", "+1"}
        and set((cost.get("per_layer_kills") or {}).keys()) == {"G1", "G2", "G3", "G4", "+1"}
        and cost.get("real_cost") == 0,
        code="GATE_COST_FUNNEL_INVALID",
        path="$.gate_policy.cost_funnel",
        message="cost funnel must record per-layer paper cost/kills with zero real cost",
    )
    cal = policy.get("calibration_loop") or {}
    report.check(
        "GATE_CALIBRATION_LOOP",
        set(cal.get("plus1_failure_attribution_taxonomy") or []) == ALLOWED_PLUS1_ATTRIBUTION
        and cal.get("judge_calibrated_required") is True
        and cal.get("uncalibrated_checker_can_release") is False
        and cal.get("plus1_failures_feed_known_bad") is True,
        code="GATE_CALIBRATION_LOOP_INVALID",
        path="$.gate_policy.calibration_loop",
        message="calibration loop must include three failure attributions and require calibrated judge",
    )
    g4 = policy.get("g4_policy") or {}
    report.check(
        "GATE_G4_EXTERNAL_AND_PHILOSOPHY_BOUNDARY",
        g4.get("external_window_start") == "2026-11-01"
        and set(g4.get("engineering_domains") or [])
        == {"AI", "QUANTUM_PHYSICS", "MATHEMATICS", "FUNCTIONS_ENGINEERING"}
        and g4.get("philosophy_religion_separate_register") is True
        and g4.get("philosophy_religion_used_as_engineering_evidence") is False
        and g4.get("no_anchor_requires_explicit_mark") is True
        and g4.get("no_anchor_downgrades_claim_one_level") is True
        and g4.get("no_anchor_must_register") is True
        and g4.get("counter_search_receipt_required") is True
        and g4.get("vendor_only_support_forbidden") is True,
        code="GATE_G4_POLICY_INVALID",
        path="$.gate_policy.g4_policy",
        message="G4 policy must enforce external window, counter-search, no-anchor downgrade, and separate philosophy register",
    )
    plus1_iface = policy.get("plus1_interface") or {}
    report.check(
        "GATE_PLUS1_INTERFACE_PAPER_ONLY",
        plus1_iface.get("independent_acceptance_non_author") is True
        and plus1_iface.get("paper_only_receipts") is True
        and plus1_iface.get("real_experiment_run") is False
        and plus1_iface.get("on_fail") == "FAILURE_ATTRIBUTION_THEN_RCA_RETURN_TO_DECODING_TRACK",
        code="GATE_PLUS1_INTERFACE_INVALID",
        path="$.gate_policy.plus1_interface",
        message="+1 interface must be non-author independent acceptance, paper-only, and return on fail",
    )
    branches = data.get("branches") or []
    report.check(
        "GATE_BRANCHES_AT_LEAST_FOUR",
        len(branches) >= 4 and len({b.get("branch_id") for b in branches if isinstance(b, dict)}) == len(branches),
        code="GATE_BRANCHES_MISSING",
        path="$.branches",
        message="need at least four unique 4+1 paper branches",
    )
    branch_map = {
        b.get("branch_id"): b
        for b in branches
        if isinstance(b, dict) and isinstance(b.get("branch_id"), str)
    }
    for b in branches:
        if not isinstance(b, dict):
            report.check("GATE_BRANCH_OBJECT", False, code="GATE_BRANCH_INVALID", path="$.branches", message="branch must be object")
            continue
        bid = b.get("branch_id")
        base_path = f"$.branches[{bid}]"
        report.check(
            f"GATE_{bid}_PAPER_ONLY_NO_REAL_E12",
            b.get("paper_only") is True
            and b.get("real_e12_effect") is False
            and b.get("final_release") is False
            and b.get("candidate_id") == candidate.get("candidate_id"),
            code="GATE_EFFECT_VIOLATION",
            path=base_path,
            message="all branches must be paper-only, no real E12 effect, no final release",
        )
        layers = b.get("layers") or {}
        layer_ids_ok = list(layers.keys()) == EXPECTED_GATE_LAYERS
        statuses = {lid: (layers.get(lid) or {}).get("status") for lid in EXPECTED_GATE_LAYERS}
        allowed_status = {"PASS", "PASS_DOWNGRADED", "FAIL", "UNKNOWN", "NOT_RUN"}
        layer_meta_ok = all(
            isinstance(layers.get(lid), dict)
            and (layers.get(lid) or {}).get("status") in allowed_status
            and isinstance((layers.get(lid) or {}).get("reason_code"), str)
            and (layers.get(lid) or {}).get("automation_tier") == EXPECTED_GATE_TIERS[lid]
            and (layers.get(lid) or {}).get("checker_non_author") is True
            and (layers.get(lid) or {}).get("real_tool_call") is False
            for lid in EXPECTED_GATE_LAYERS
        )
        report.check(
            f"GATE_{bid}_LAYER_STRUCTURE",
            layer_ids_ok and layer_meta_ok,
            code="GATE_LAYER_STRUCTURE_INVALID",
            path=f"{base_path}.layers",
            message="G1-G4 layers must have status, reason, automation tier, non-author checker, no real tool calls",
        )
        plus1 = b.get("plus1") or {}
        eligible = plus1.get("eligible") is True
        ran = plus1.get("run") is True
        result = plus1.get("result")
        all_layers_pass = all(statuses.get(lid) in {"PASS", "PASS_DOWNGRADED"} for lid in EXPECTED_GATE_LAYERS)
        report.check(
            f"GATE_{bid}_PLUS1_ELIGIBILITY",
            (not eligible) or all_layers_pass,
            code="PLUS1_ELIGIBILITY_VIOLATION",
            path=f"{base_path}.plus1",
            message="+1 eligible only when G1-G4 all PASS (or G4 PASS_DOWNGRADED under policy)",
        )
        report.check(
            f"GATE_{bid}_PLUS1_RUN_CONSISTENCY",
            (not ran) or eligible,
            code="PLUS1_NOT_ELIGIBLE",
            path=f"{base_path}.plus1",
            message="+1 cannot run unless eligible",
        )
        if result == "PASS":
            report.check(
                f"GATE_{bid}_PLUS1_PASS_VALID",
                eligible
                and ran
                and all_layers_pass
                and (plus1.get("independent_acceptance") or {}).get("result") == "PASS"
                and (plus1.get("independent_acceptance") or {}).get("non_author") is True
                and (plus1.get("independent_acceptance") or {}).get("fixture_only") is True
                and b.get("paper_candidate_pass") is True
                and b.get("return_to_decoding_track") is False,
                code="PLUS1_PASS_INVALID",
                path=f"{base_path}.plus1",
                message="+1 PASS requires eligible/run, all layers pass, non-author independent acceptance, no return",
            )
        elif result == "FAIL":
            report.check(
                f"GATE_{bid}_PLUS1_FAIL_RETURN_RCA",
                eligible
                and ran
                and b.get("paper_candidate_pass") is False
                and b.get("return_to_decoding_track") is True
                and b.get("rca_required") is True
                and b.get("reentry_required") is True
                and b.get("rerun_full_4plus1") is True
                and plus1.get("failure_attribution") in ALLOWED_PLUS1_ATTRIBUTION
                and plus1.get("reason_code") == "PLUS1_FAILED_RCA",
                code="PLUS1_FAIL_HANDLING_INVALID",
                path=f"{base_path}.plus1",
                message="+1 FAIL must attribute cause, run RCA, return to decoding track, and rerun full 4+1",
            )
        else:
            report.check(
                f"GATE_{bid}_NOT_RUN_INVALID_STATE",
                result == "NOT_RUN" and plus1.get("failure_attribution") is None
                and b.get("paper_candidate_pass") is False,
                code="PLUS1_STATE_INVALID",
                path=f"{base_path}.plus1",
                message="not-run +1 must be NOT_RUN, no attribution, no paper candidate pass",
            )
        if b.get("return_to_decoding_track") is True:
            report.check(
                f"GATE_{bid}_RETURN_REQUIRES_REENTRY",
                b.get("reentry_required") is True and bool(b.get("required_repair")),
                code="GATE_RETURN_WITHOUT_REENTRY",
                path=base_path,
                message="return to decoding track requires typed repair and re-entry",
            )
        # G4 no-anchor rules.
        g4_layer = layers.get("G4") or {}
        no_anchor = g4_layer.get("no_anchor") is True
        if g4_layer.get("status") == "PASS_DOWNGRADED":
            report.check(
                f"GATE_{bid}_G4_DOWNGRADE_VALID",
                no_anchor
                and g4_layer.get("no_anchor_marked") is True
                and g4_layer.get("anchor_downgraded") is True
                and g4_layer.get("claim_downgrade_steps") == 1
                and g4_layer.get("philosophy_religion_used_as_engineering_evidence") is False,
                code="G4_NO_ANCHOR_DOWNGRADE",
                path=f"{base_path}.layers.G4",
                message="G4 PASS_DOWNGRADED requires marked no-anchor and exactly one-level claim downgrade",
            )
        elif g4_layer.get("status") == "PASS":
            report.check(
                f"GATE_{bid}_G4_PASS_NO_UNDOWNGRADED_NO_ANCHOR",
                not no_anchor,
                code="G4_NO_ANCHOR_DOWNGRADE",
                path=f"{base_path}.layers.G4",
                message="G4 cannot PASS normally when no external anchor exists; must downgrade or fail",
            )
        elif g4_layer.get("status") == "FAIL":
            report.check(
                f"GATE_{bid}_G4_FAIL_TYPED",
                isinstance(g4_layer.get("reason_code"), str) and g4_layer.get("reason_code"),
                code="G4_FAIL_REASON_MISSING",
                path=f"{base_path}.layers.G4",
                message="G4 FAIL must have a typed reason code",
            )
        # G4 PASS_DOWNGRADED has to be treated as eligible only with the downgrade flags above.
        if statuses.get("G4") == "PASS_DOWNGRADED":
            report.check(
                f"GATE_{bid}_G4_DOWNGRADED_CLAIM_RECORDED",
                (g4_layer.get("claim_level_before") or "") != (g4_layer.get("claim_level_after") or "")
                and g4_layer.get("no_anchor_marked") is True,
                code="G4_NO_ANCHOR_DOWNGRADE",
                path=f"{base_path}.layers.G4",
                message="downgraded claim must record a lower claim level",
            )
    # Branch-specific expectations named in the fixture.
    expected_checks = {
        "B1_ALL_PASS_PLUS1_PASS": lambda b: (
            b.get("paper_candidate_pass") is True
            and all((b.get("layers") or {}).get(k, {}).get("status") == "PASS" for k in EXPECTED_GATE_LAYERS)
            and (b.get("plus1") or {}).get("result") == "PASS"
            and b.get("return_to_decoding_track") is False
        ),
        "B2_G4_NO_ANCHOR_UNDOWNGRADED_RETURN": lambda b: (
            (b.get("layers") or {}).get("G4", {}).get("status") == "FAIL"
            and (b.get("layers") or {}).get("G4", {}).get("reason_code") == "G4_NO_ANCHOR_DOWNGRADE"
            and (b.get("plus1") or {}).get("eligible") is False
            and (b.get("plus1") or {}).get("run") is False
            and b.get("return_to_decoding_track") is True
            and b.get("paper_candidate_pass") is False
        ),
        "B3_G4_NO_ANCHOR_REGISTERED_DOWNGRADE_PASS": lambda b: (
            (b.get("layers") or {}).get("G4", {}).get("status") == "PASS_DOWNGRADED"
            and (b.get("layers") or {}).get("G4", {}).get("no_anchor") is True
            and (b.get("layers") or {}).get("G4", {}).get("anchor_downgraded") is True
            and (b.get("layers") or {}).get("G4", {}).get("claim_downgrade_steps") == 1
            and (b.get("plus1") or {}).get("result") == "PASS"
            and b.get("paper_candidate_pass") is True
        ),
        "B4_PLUS1_FAIL_RCA_RETURN": lambda b: (
            all((b.get("layers") or {}).get(k, {}).get("status") == "PASS" for k in EXPECTED_GATE_LAYERS)
            and (b.get("plus1") or {}).get("result") == "FAIL"
            and (b.get("plus1") or {}).get("failure_attribution") in ALLOWED_PLUS1_ATTRIBUTION
            and b.get("return_to_decoding_track") is True
            and b.get("rca_required") is True
            and b.get("rerun_full_4plus1") is True
            and b.get("paper_candidate_pass") is False
        ),
    }
    for bid, predicate in expected_checks.items():
        report.check(
            f"GATE_BRANCH_{bid}_EXPECTED",
            bid in branch_map and predicate(branch_map[bid]),
            code="GATE_BRANCH_EXPECTATION_FAILED",
            path=f"$.branches.{bid}",
            message=f"branch {bid} does not match its required paper outcome",
        )
    # Four-of-four must never be treated as final pass without +1.
    for b in branches:
        if not isinstance(b, dict):
            continue
        p = b.get("plus1") or {}
        if p.get("result") != "PASS":
            report.check(
                f"GATE_{b.get('branch_id')}_FOUR_PLUS_ONE_NOT_FINAL",
                b.get("paper_candidate_pass") is False,
                code="FOUR_OF_FOUR_TREATED_AS_FINAL",
                path=f"$.branches[{b.get('branch_id')}].paper_candidate_pass",
                message="four layers alone or +1 fail cannot be final paper pass",
            )
    hits = scan_banned(data)
    report.banned_hits = hits
    report.check(
        "GATE_NO_BANNED_TEXT_OR_REAL_PATH_LEAK",
        len(hits) == 0,
        code="BANNED_TEXT_OR_PATH_LEAK",
        path="$",
        message=f"forbidden real path/URL/secret/false-authority patterns found: {hits[:6]}",
    )
    return report


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def report_summary(report: Report) -> dict:
    passed = sum(1 for c in report.checks if c["passed"])
    return {
        "checks_total": len(report.checks),
        "checks_passed": passed,
        "checks_failed": len(report.checks) - passed,
        "error_count": len(report.errors),
        "error_codes": report.error_codes(),
        "banned_hits": report.banned_hits,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-write", action="store_true", help="validate but do not write PAPER-DRILL-RESULTS.json")
    parser.add_argument("--stdout", action="store_true", help="print the full results JSON to stdout")
    args = parser.parse_args(argv)

    files_read: list[str] = []
    positive_path = FIXTURES / "fullchain_positive.json"
    gate_path = FIXTURES / "gate_branches.json"
    negative_paths = sorted(FIXTURES.glob("fullchain_negative_*.json"))

    positive = load_json(positive_path)
    files_read.append("fixtures/fullchain_positive.json")
    gate = load_json(gate_path)
    files_read.append("fixtures/gate_branches.json")
    negatives_raw = []
    for path in negative_paths:
        negatives_raw.append((path.name, load_json(path)))
        files_read.append(f"fixtures/{path.name}")

    positive_report = validate_positive(positive)
    gate_report = validate_gate(gate)

    negatives_results = []
    for name, data in negatives_raw:
        report, expected = validate_negative(data)
        meta = report.meta
        negative_ok = (
            data.get("fixture_kind") == "negative"
            and meta.get("rejected") is True
            and meta.get("matched_expected") is True
        )
        negatives_results.append(
            {
                "file": f"fixtures/{name}",
                "fixture_id": data.get("fixture_id"),
                "expected_rejection": expected,
                "rejected": meta.get("rejected"),
                "matched_expected": meta.get("matched_expected"),
                "observed_error_codes": meta.get("observed_error_codes"),
                "status": "PASS_EXPECTED_REJECTION" if negative_ok else "FAIL",
                **report_summary(report),
                "errors": report.errors,
            }
        )

    negative_all_ok = bool(negatives_results) and all(
        item["status"] == "PASS_EXPECTED_REJECTION" for item in negatives_results
    )
    overall_ok = positive_report.ok and gate_report.ok and negative_all_ok

    results = {
        "schema": "G0E-PAPER-DRILL-RESULTS/1",
        "fixture_only": True,
        "paper_only": True,
        "validator": {
            "file": "validate_paper_drill.py",
            "language": "python",
            "python_version": sys.version.split()[0],
            "stdlib_only": True,
            "network_allowed": False,
            "real_tool_or_engine_calls": 0,
            "formal_ledger_access": False,
        },
        "execution": {
            "mode": "ACTUAL_LOCAL_RUN",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "files_read": files_read,
            "files_written": [] if args.no_write else ["PAPER-DRILL-RESULTS.json"],
            "write_scope": "THIS_LANE_ONLY",
        },
        "zero_effect_audit": {
            "positive_zero_effect_ok": positive_report.ok and not positive_report.banned_hits,
            "gate_zero_effect_ok": gate_report.ok and not gate_report.banned_hits,
            "declared_external_effects": 0,
            "validator_network_calls": 0,
            "validator_subprocesses": 0,
            "validator_real_tool_or_engine_calls": 0,
            "validator_formal_ledger_writes": 0,
            "validator_files_written": [] if args.no_write else ["PAPER-DRILL-RESULTS.json"],
        },
        "positive": {
            "file": "fixtures/fullchain_positive.json",
            "fixture_id": positive.get("fixture_id"),
            "status": "PASS" if positive_report.ok else "FAIL",
            "segments_count": len(positive.get("segments") or []),
            "checks": positive_report.checks,
            "errors": positive_report.errors,
            "banned_hits": positive_report.banned_hits,
            **report_summary(positive_report),
        },
        "gate_branches": {
            "file": "fixtures/gate_branches.json",
            "status": "PASS" if gate_report.ok else "FAIL",
            "branches_count": len(gate.get("branches") or []),
            "checks": gate_report.checks,
            "errors": gate_report.errors,
            "banned_hits": gate_report.banned_hits,
            **report_summary(gate_report),
        },
        "negatives": negatives_results,
        "summary": {
            "overall_status": "PASS" if overall_ok else "FAIL",
            "segments_count": len(positive.get("segments") or []),
            "positive_count": 1,
            "positive_passed": positive_report.ok,
            "gate_branch_count": len(gate.get("branches") or []),
            "gate_passed": gate_report.ok,
            "negative_count": len(negatives_results),
            "negatives_rejected": sum(1 for n in negatives_results if n["rejected"]),
            "negatives_expected_hit": sum(1 for n in negatives_results if n["matched_expected"]),
            "negative_all_ok": negative_all_ok,
            "banned_hits_total": (
                len(positive_report.banned_hits)
                + len(gate_report.banned_hits)
                + sum(n["banned_hits"] and len(n["banned_hits"]) or 0 for n in negatives_results)
            ),
        },
    }

    if not args.no_write:
        RESULT_FILE.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.stdout:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(
            json.dumps(
                {
                    "overall_status": results["summary"]["overall_status"],
                    "segments_count": results["summary"]["segments_count"],
                    "positive_passed": results["summary"]["positive_passed"],
                    "gate_passed": results["summary"]["gate_passed"],
                    "negative_count": results["summary"]["negative_count"],
                    "negatives_expected_hit": results["summary"]["negatives_expected_hit"],
                    "result_file": "PAPER-DRILL-RESULTS.json" if not args.no_write else None,
                },
                ensure_ascii=False,
            )
        )
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
