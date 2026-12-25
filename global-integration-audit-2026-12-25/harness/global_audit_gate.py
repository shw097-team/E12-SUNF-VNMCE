from __future__ import annotations

import re
from typing import Any

ASSET_TYPES = ["knowledge", "algorithm", "function", "code", "data"]
RECORD_STATES = ["RAW", "CANDIDATE", "SUPPORTED", "QUALIFIED", "CONFLICTED", "STALE", "REJECTED", "SUPERSEDED"]
DISPOSITIONS = ["UNSPECIFIED", "SUPPORT_ONLY", "QUARANTINED", "LIMITED_REFERENCE", "PRIVATE_ISOLATED"]
NAVIGATOR_DECISIONS = ["REUSE", "ADAPT", "COMPOSE", "EXTEND", "RESEARCH", "REJECT"]
COMPILE_STAGES = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"]
HEX64 = re.compile(r"^[0-9a-f]{64}$")
DT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")
DOMAINS = ["AES", "AES-CKRS", "12-EDD", "E12-CTFE", "E12-KAF", "PA-ASES", "FDE", "SUNF-VNMCE"]
AUTHORITY_REQ = ["NONE", "READ_ONLY", "ENGINEERING_BUILD", "RUNTIME_EFFECT"]

SUNF16 = [
    "CellProfile", "CellInstance", "IntentContract", "LocalChartSpec", "ProjectionContract",
    "BoundaryContract", "BoundaryMapSpec", "CompositionContract", "TopologyWitness", "WorkOrder",
    "CoordinationLease", "EffectIntent", "EffectReceipt", "RechartProposal", "EvolutionProposal",
    "QualificationReceipt",
]
SUNF24 = [f"INV-{i:02d}" for i in range(1, 25)]

TOOL_STATUSES = {
    "ADOPT_CANDIDATE", "ADAPT_CANDIDATE", "CONDITIONAL_CANDIDATE", "SUPPORT_ONLY",
    "RESEARCH_EVIDENCE_ONLY", "EXPERIMENTAL_HOLD", "NOT_RUN", "REJECT_AS_CORE",
    "NATIVE_PROVIDED", "REQUIRED_LOCAL",
}
ANTI_DOWNGRADE = {"PRESERVED", "NAME_ONLY_REPAIRED", "OMITTED_REPAIRED", "DOWNGRADED_REPAIRED", "OVERCLAIM_REPAIRED", "OVERCLAIM_REJECTED"}

SUPPORTED_SCHEMA_KEYWORDS = {
    "$ref", "$defs", "$schema", "$id", "title", "description", "schema_version", "cross_schema_refs",
    "type", "properties", "required", "additionalProperties", "items", "minItems", "maxItems",
    "uniqueItems", "pattern", "minLength", "minimum", "maximum", "const", "enum", "oneOf",
    "allOf", "anyOf", "not", "if", "then", "else",
}

LEGACY_AUTHORITY_TERMS = {"ECP", "NATIVE_PEP", "TQAEP", "ONE_ECP", "ONE_TQAEP", "PARALLEL_AUTHORITY"}
ALLOWED_ISSUER_AUTHORITIES = {"AES", "AES_EAG", "AES_IAG", "PA_ASES", "OWNER", "INDEPENDENT_REVIEWER"}
RELEASE_GATE_IDS = {
    "AES-EXECUTION-GRANT",
    "AES-EFFECT-RECONCILE",
    "AES-FSAR-INDEPENDENT",
    "AES-VERIFY-ACCEPT-MISSION",
    "PA-ASS-SURE-EXACT-SET",
    "AES-LKG-ROLLBACK",
}


def _valid_dt(v: Any) -> bool:
    if not isinstance(v, str) or not DT_RE.match(v):
        return False
    try:
        from datetime import datetime
        datetime.strptime(v.replace("Z", "+00:00"), "%Y-%m-%dT%H:%M:%S%z")
        return True
    except ValueError:
        return False


def _json_eq(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(_json_eq(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_json_eq(a[k], b[k]) for k in a)
    return a == b


def _resolve(root: dict, ref: str) -> dict:
    if not ref.startswith("#/"):
        raise ValueError("EXTERNAL_REF_UNSUPPORTED:" + ref)
    cur: Any = root
    for part in ref[2:].split("/"):
        cur = cur[part.replace("~1", "/").replace("~0", "~")]
    return cur


def validate_json_schema_subset(schema: dict, value: Any, root: dict | None = None, path: str = "$") -> list[str]:
    if root is None:
        root = schema
    if not isinstance(schema, dict):
        return [f"{path}:schema_invalid"]
    errs: list[str] = []
    unknown = [k for k in schema if k not in SUPPORTED_SCHEMA_KEYWORDS]
    for k in unknown:
        errs.append(f"{path}:UNSUPPORTED_SCHEMA_KEYWORD:{k}")
    if unknown:
        return errs
    if "$ref" in schema:
        return validate_json_schema_subset(_resolve(root, schema["$ref"]), value, root, path)
    if "allOf" in schema:
        for sub in schema["allOf"]:
            errs.extend(validate_json_schema_subset(sub, value, root, path))
    if "anyOf" in schema:
        if not any(not validate_json_schema_subset(sub, value, root, path) for sub in schema["anyOf"]):
            errs.append(f"{path}:anyOf_none_matched")
    if "not" in schema:
        if not validate_json_schema_subset(schema["not"], value, root, path):
            errs.append(f"{path}:not_matched")
    if "if" in schema:
        if not validate_json_schema_subset(schema["if"], value, root, path):
            if "then" in schema:
                errs.extend(validate_json_schema_subset(schema["then"], value, root, path))
        elif "else" in schema:
            errs.extend(validate_json_schema_subset(schema["else"], value, root, path))
    if "oneOf" in schema:
        matches = sum(1 for sub in schema["oneOf"] if not validate_json_schema_subset(sub, value, root, path))
        if matches != 1:
            errs.append(f"{path}:oneOf_matched_{matches}")
    if "const" in schema and not _json_eq(value, schema["const"]):
        errs.append(f"{path}:const")
    if "enum" in schema and not any(_json_eq(value, x) for x in schema["enum"]):
        errs.append(f"{path}:enum")
    t = schema.get("type")
    if t is not None:
        ts = t if isinstance(t, list) else [t]
        ok = False
        for x in ts:
            if x == "object" and isinstance(value, dict): ok = True
            elif x == "array" and isinstance(value, list): ok = True
            elif x == "string" and isinstance(value, str): ok = True
            elif x == "integer" and type(value) is int: ok = True
            elif x == "number" and type(value) in (int, float): ok = True
            elif x == "boolean" and type(value) is bool: ok = True
            elif x == "null" and value is None: ok = True
        if not ok:
            errs.append(f"{path}:type")
            return errs
    if isinstance(value, dict):
        req = schema.get("required") or []
        for k in req:
            if k not in value:
                errs.append(f"{path}:required:{k}")
        props = schema.get("properties") or {}
        if schema.get("additionalProperties") is False:
            for k in value:
                if k not in props:
                    errs.append(f"{path}:extra:{k}")
        for k, sub in props.items():
            if k in value:
                errs.extend(validate_json_schema_subset(sub, value[k], root, f"{path}.{k}"))
    if isinstance(value, list):
        if schema.get("minItems") is not None and len(value) < schema["minItems"]:
            errs.append(f"{path}:minItems")
        if schema.get("maxItems") is not None and len(value) > schema["maxItems"]:
            errs.append(f"{path}:maxItems")
        if schema.get("uniqueItems") is True and len({repr(x) for x in value}) != len(value):
            errs.append(f"{path}:uniqueItems")
        if "items" in schema:
            for i, x in enumerate(value):
                errs.extend(validate_json_schema_subset(schema["items"], x, root, f"{path}[{i}]"))
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}:pattern")
        if "minLength" in schema and len(value) < schema["minLength"]:
            errs.append(f"{path}:minLength")
    if type(value) in (int, float):
        if schema.get("minimum") is not None and value < schema["minimum"]:
            errs.append(f"{path}:minimum")
        if schema.get("maximum") is not None and value > schema["maximum"]:
            errs.append(f"{path}:maximum")
    return errs


def validate_kaf_record(rec: dict) -> list[str]:
    e: list[str] = []
    if rec.get("asset_type") not in ASSET_TYPES:
        e.append("KAF_ASSET_TYPE_INVALID")
    if rec.get("state") not in RECORD_STATES:
        e.append("KAF_STATE_INVALID")
    if rec.get("disposition") not in DISPOSITIONS:
        e.append("KAF_DISPOSITION_INVALID")
    if rec.get("authority_granted") is not False:
        e.append("KAF_AUTHORITY_GRANTED_FORBIDDEN")
    st = rec.get("state")
    if st == "QUALIFIED" and not rec.get("qualification_ref"):
        e.append("KAF_QUALIFIED_NEEDS_QUALIFICATION_REF")
    if st == "STALE" and not rec.get("stale_reason"):
        e.append("KAF_STALE_NEEDS_REASON")
    if st == "REJECTED" and not rec.get("rejection_ref"):
        e.append("KAF_REJECTED_NEEDS_REF")
    if st == "SUPERSEDED" and not rec.get("superseded_by"):
        e.append("KAF_SUPERSEDED_NEEDS_SUCCESSOR")
    if rec.get("revision") == 1 and rec.get("parent_digest") is not None:
        e.append("KAF_REV1_PARENT_MUST_BE_NULL")
    if type(rec.get("revision")) is int and rec.get("revision") > 1 and not rec.get("parent_digest"):
        e.append("KAF_REV_N_PARENT_REQUIRED")
    if not isinstance(rec.get("rights_ref"), str) or not rec.get("rights_ref"):
        e.append("KAF_RIGHTS_REF_REQUIRED")
    if rec.get("access_scope") == "PUBLIC_READ_ONLY" and rec.get("disposition") in ("PRIVATE_ISOLATED", "QUARANTINED"):
        e.append("KAF_ACCESS_SCOPE_CONFLICT")
    refs = [r for r in (rec.get("source_refs") or []) if isinstance(r, str)]
    if any("private/" in r.replace("\\", "/").lower() for r in refs) and rec.get("access_scope") != "PRIVATE_ISOLATED":
        e.append("KAF_PRIVATE_SOURCE_ACCESS_MISMATCH")
    if rec.get("access_scope") == "PRIVATE_ISOLATED" and rec.get("disposition") != "PRIVATE_ISOLATED":
        e.append("KAF_PRIVATE_DISPOSITION_REQUIRED")
    if str(rec.get("rights_ref", "")).strip().upper() in ("MISSING", "NONE", "UNKNOWN", ""):
        e.append("KAF_RIGHTS_REF_MISSING_OR_UNKNOWN")
    return list(dict.fromkeys(e))


def validate_navigator(rec: dict, asset_registry: dict | None = None) -> list[str]:
    e: list[str] = []
    d = rec.get("decision")
    if d not in NAVIGATOR_DECISIONS:
        e.append("NAV_DECISION_INVALID")
    if d in ("REUSE", "ADAPT", "COMPOSE") and not rec.get("selected_assets"):
        e.append("NAV_SELECTED_ASSETS_REQUIRED")
    if d in ("REUSE", "ADAPT", "COMPOSE") and rec.get("selected_assets"):
        if asset_registry is None:
            e.append("NAV_ASSET_REGISTRY_REQUIRED")
        else:
            request_scope = rec.get("adapter_scope") or rec.get("request_scope")
            for aid in rec.get("selected_assets") or []:
                a = asset_registry.get(aid)
                if not isinstance(a, dict):
                    e.append("NAV_ASSET_UNKNOWN:" + str(aid))
                    continue
                if a.get("state") != "QUALIFIED":
                    e.append("NAV_ASSET_NOT_QUALIFIED:" + str(aid))
                if a.get("current") is not True:
                    e.append("NAV_ASSET_NOT_CURRENT:" + str(aid))
                if request_scope and a.get("scope") and a.get("scope") != request_scope:
                    e.append("NAV_ASSET_SCOPE_MISMATCH:" + str(aid))
    if d == "ADAPT" and (not rec.get("adapter_version") or not rec.get("adapter_scope")):
        e.append("NAV_ADAPT_NEEDS_ADAPTER_VERSION_AND_SCOPE")
    if d == "EXTEND":
        if not rec.get("gap_ref"):
            e.append("NAV_EXTEND_NEEDS_GAP_REF")
        if not rec.get("negative_evidence_refs"):
            e.append("NAV_EXTEND_NEEDS_NEGATIVE_EVIDENCE")
    if d == "COMPOSE" and not rec.get("constraint_ref"):
        e.append("NAV_COMPOSE_NEEDS_CONSTRAINT_REF")
    if d == "REJECT" and not rec.get("reject_reason"):
        e.append("NAV_REJECT_REASON_REQUIRED")
    if d == "RESEARCH" and rec.get("selected_assets"):
        e.append("NAV_RESEARCH_CANNOT_SELECT_QUALIFIED_ASSET")
    if d == "RESEARCH" and not rec.get("evidence_refs"):
        e.append("NAV_RESEARCH_NEEDS_GAP_EVIDENCE")
    for sd in rec.get("span_dispositions", []) or []:
        if sd not in ("MAPPED", "AMBIGUOUS", "NOT_APPLICABLE", "REJECTED", "UNREVIEWED"):
            e.append("NAV_SPAN_DISPOSITION_INVALID")
    return e


def validate_compile_record(rec: dict) -> list[str]:
    e: list[str] = []
    if rec.get("stage") not in COMPILE_STAGES:
        e.append("CTFE_STAGE_INVALID")
    lvl = rec.get("ir_level")
    if isinstance(lvl, bool) or not isinstance(lvl, int) or lvl < 0 or lvl > 4:
        e.append("CTFE_IR_LEVEL_INVALID")
    if rec.get("candidate_only") is not True:
        e.append("CTFE_MUST_BE_CANDIDATE_ONLY")
    stage = rec.get("stage")
    if isinstance(lvl, int) and not isinstance(lvl, bool) and stage in COMPILE_STAGES:
        sidx = int(stage[1])
        coherent = (lvl == 0 and sidx <= 1) or (lvl == 1 and sidx <= 2) or (lvl == 2 and sidx <= 3) or (lvl == 3 and 3 <= sidx <= 5) or (lvl == 4 and 4 <= sidx <= 7)
        if not coherent:
            e.append("CTFE_STAGE_IR_INCOHERENT")
    if lvl == 4:
        if not rec.get("bridge_ref") or rec.get("approved_bridge") is not True:
            e.append("CTFE_IR4_BRIDGE_MISSING")
        if not rec.get("math_guard_ref"):
            e.append("CTFE_IR4_MATH_GUARD_MISSING")
        if not rec.get("cp_ref"):
            e.append("CTFE_IR4_CP_MISSING")
        if not rec.get("tp_ref"):
            e.append("CTFE_IR4_TP_MISSING")
        if not rec.get("tni_ref"):
            e.append("CTFE_IR4_TNI_MISSING")
        if not rec.get("independent_review_ref"):
            e.append("CTFE_IR4_REVIEW_MISSING")
        if any(not rec.get(k) for k in ("bridge_ref", "math_guard_ref", "cp_ref", "tp_ref", "tni_ref", "independent_review_ref")) or rec.get("approved_bridge") is not True:
            e.append("CTFE_IR4_INSUFFICIENT_BRIDGE")
    return list(dict.fromkeys(e))


def compute_asset_key(profile: str, stable_id: str, kind: str, revision: int, record_digest: str) -> str:
    return f"profile={profile};stable_id={stable_id};kind={kind};revision={revision};digest={record_digest}"


def validate_afc_candidate(rec: dict, asset_registry: dict | None = None) -> list[str]:
    e: list[str] = []
    stage = rec.get("candidate_stage")
    if stage not in ("D5", "D6", "D7"):
        e.append("AFC_STAGE_INVALID")
    has_algo = bool(rec.get("algorithm_ref"))
    has_func = bool(rec.get("function_refs"))
    has_code = bool(rec.get("code_refs"))
    if not (has_algo or has_func or has_code):
        e.append("AFC_NEEDS_AT_LEAST_ONE_ASSET_REF")
    if stage == "D5" and not has_algo:
        e.append("AFC_D5_NEEDS_ALGORITHM")
    if stage == "D6" and sum(bool(x) for x in (has_algo, has_func, has_code)) < 2:
        e.append("AFC_D6_NEEDS_AT_LEAST_TWO_FACETS")
    if stage == "D7" and not (has_algo and has_func and has_code):
        e.append("AFC_D7_NEEDS_TRIPLE")
    record_id = rec.get("record_id")
    if rec.get("record_id") == rec.get("algorithm_ref"):
        own_kind = "algorithm"
    elif rec.get("record_id") in (rec.get("function_refs") or []):
        own_kind = "function"
    elif rec.get("record_id") in (rec.get("code_refs") or []):
        own_kind = "code"
    else:
        own_kind = None
        e.append("AFC_RECORD_KIND_UNRESOLVED")
    if own_kind and rec.get("profile") and rec.get("record_id") and type(rec.get("revision")) is int and rec.get("content_digest"):
        expected_key = compute_asset_key(
            rec["profile"], rec["record_id"], own_kind, rec["revision"], rec["content_digest"]
        )
        if rec.get("asset_key") != expected_key:
            e.append("AFC_ASSET_KEY_MISMATCH")
    elif not rec.get("asset_key"):
        e.append("AFC_ASSET_KEY_MISSING")
    if rec.get("status") not in ("CANDIDATE", "HOLD", "NOT_RUN"):
        e.append("AFC_STATUS_INVALID")
    if not rec.get("evidence_refs"):
        e.append("AFC_EVIDENCE_REFS_MISSING")
    if asset_registry is not None:
        # Each asset ref must resolve to an actual KAF record value, not a
        # boolean placeholder. Evidence refs need membership only.
        typed_refs = []
        if rec.get("algorithm_ref"):
            typed_refs.append((rec["algorithm_ref"], "algorithm"))
        typed_refs.extend((x, "function") for x in (rec.get("function_refs") or []))
        typed_refs.extend((x, "code") for x in (rec.get("code_refs") or []))
        for ref, expected_kind in typed_refs:
            if ref not in asset_registry:
                e.append("AFC_REF_UNRESOLVED:" + str(ref))
                continue
            record = asset_registry[ref]
            if not isinstance(record, dict):
                e.append("AFC_REGISTRY_RECORD_INVALID:" + str(ref))
                continue
            if record.get("record_id") != ref:
                e.append("AFC_REGISTRY_ID_MISMATCH:" + str(ref))
            if record.get("asset_type") != expected_kind:
                e.append("AFC_REF_KIND_MISMATCH:" + str(ref))
            if record.get("profile") not in ("E10-10T", "E12-11+1", "PRIOR-11+1", "HY-LTK", "hqmcf-qfc-mcf", "GENERAL"):
                e.append("AFC_REGISTRY_PROFILE_INVALID:" + str(ref))
            if type(record.get("revision")) is not int or record.get("revision", 0) < 1:
                e.append("AFC_REGISTRY_REVISION_INVALID:" + str(ref))
            if not isinstance(record.get("content_digest"), str) or not HEX64.match(record.get("content_digest", "")):
                e.append("AFC_REGISTRY_DIGEST_INVALID:" + str(ref))
            if record.get("authority_granted") is not False:
                e.append("AFC_REGISTRY_AUTHORITY_FORBIDDEN:" + str(ref))
        own_record = asset_registry.get(record_id) if record_id else None
        if isinstance(own_record, dict) and own_kind:
            if own_record.get("record_id") != record_id or own_record.get("asset_type") != own_kind:
                e.append("AFC_OWN_RECORD_IDENTITY_MISMATCH")
            if own_record.get("profile") != rec.get("profile") or own_record.get("revision") != rec.get("revision") or own_record.get("content_digest") != rec.get("content_digest"):
                e.append("AFC_OWN_RECORD_REGISTRY_MISMATCH")
        elif own_record is not None:
            e.append("AFC_OWN_RECORD_NOT_OBJECT")
        for ref in rec.get("evidence_refs") or []:
            if ref not in asset_registry:
                e.append("AFC_EVIDENCE_REF_UNRESOLVED:" + str(ref))
    elif stage in ("D5", "D6", "D7") and not rec.get("allow_example_refs"):
        # Production-style validation must resolve refs against a supplied registry.
        # Example validation supplies a prototype registry via validate_example.
        e.append("AFC_ASSET_REGISTRY_REQUIRED")
    return e


def validate_handoff(env: dict, mapped_types: set[str] | list[str], now: str | None = None, known_aes_manifests: set[str] | list[str] | None = None) -> list[str]:
    if now is None:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    e: list[str] = []
    if env.get("from_domain") not in DOMAINS or env.get("to_domain") not in DOMAINS:
        e.append("HANDOFF_DOMAIN_INVALID")
    if env.get("from_domain") == env.get("to_domain"):
        e.append("HANDOFF_SAME_DOMAIN")
    if not isinstance(env.get("aes_manifest_ref"), str) or not env.get("aes_manifest_ref"):
        e.append("HANDOFF_AES_MANIFEST_REF_MISSING")
    elif known_aes_manifests is not None and env.get("aes_manifest_ref") not in set(known_aes_manifests):
        e.append("UNKNOWN_AES_MANIFEST")
    for k in ("subject_digest", "scope_digest"):
        if not isinstance(env.get(k), str) or not HEX64.match(env.get(k, "")):
            e.append("HANDOFF_" + k.upper() + "_INVALID")
    if not isinstance(env.get("work_order_ref"), str) or not env.get("work_order_ref"):
        e.append("HANDOFF_WORK_ORDER_REF_MISSING")
    if env.get("ontology_version") != "GEN2_ONTOLOGY_V3":
        e.append("HANDOFF_ONTOLOGY_VERSION_INVALID")
    mt = env.get("mapped_types")
    if not isinstance(mt, list) or not mt:
        e.append("HANDOFF_MAPPED_TYPES_MISSING")
    else:
        known = set(mapped_types)
        if len(mt) != len(set(mt)):
            e.append("HANDOFF_MAPPED_TYPES_DUPLICATE")
        for t in mt:
            if t not in known:
                e.append("HANDOFF_UNMAPPED_TYPE")
    if not isinstance(env.get("contract_versions"), list) or not env.get("contract_versions"):
        e.append("HANDOFF_CONTRACT_VERSIONS_MISSING")
    if env.get("requested_authority") not in AUTHORITY_REQ:
        e.append("HANDOFF_REQUESTED_AUTHORITY_INVALID")
    if env.get("authority_granted") is not False:
        e.append("HANDOFF_CANNOT_GRANT_AUTHORITY")
    for k in ("records", "inputs", "outputs", "evidence_refs", "open_crs"):
        v = env.get(k)
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            e.append("HANDOFF_" + k.upper() + "_LIST_INVALID")
    if not _valid_dt(env.get("issued_at")) or not _valid_dt(env.get("expires_at")):
        e.append("HANDOFF_TIME_INVALID")
    else:
        if env["issued_at"] > env["expires_at"] or env["expires_at"] <= now or env["issued_at"] > now:
            e.append("HANDOFF_EXPIRED_OR_BAD_TIME")
    for bad in ("grant_ref", "lease_ref", "execution_grant", "runtime_lease", "delegated_permissions", "parallel_authority", "ecp_grant_ref", "tqaep_grant_ref"):
        if bad in env:
            e.append("HANDOFF_EMBEDDED_GRANT_FORBIDDEN")
    return sorted(set(e))


def validate_effect_receipt(rec: dict, now: str | None = None) -> list[str]:
    e: list[str] = []
    out = rec.get("observed_outcome")
    d = rec.get("disposition")
    if out not in ("APPLIED", "NOT_APPLIED", "UNKNOWN"):
        e.append("EFFECT_OUTCOME_INVALID")
    if out == "UNKNOWN":
        if d not in ("SAFE_HOLD", "RECONCILE_REQUIRED"):
            e.append("EFFECT_UNKNOWN_MUST_SAFE_HOLD")
        if not rec.get("reconcile_evidence_ref"):
            e.append("EFFECT_UNKNOWN_NEEDS_RECONCILE_EVIDENCE")
        if rec.get("retry_count") != 0:
            e.append("EFFECT_UNKNOWN_RETRY_FORBIDDEN")
    elif out == "APPLIED":
        if d not in ("ACCEPTED", "APPLIED_VERIFIED"):
            e.append("EFFECT_APPLIED_MUST_ACCEPT")
        if not rec.get("provider_receipt_ref"):
            e.append("EFFECT_APPLIED_NEEDS_PROVIDER_RECEIPT")
        if not rec.get("readback_ref"):
            e.append("EFFECT_APPLIED_NEEDS_READBACK_REF")
        for k in ("observed_digest", "readback_digest"):
            if not isinstance(rec.get(k), str) or not HEX64.match(rec.get(k, "")):
                e.append("EFFECT_APPLIED_" + k.upper() + "_INVALID")
        if rec.get("observed_digest") != rec.get("readback_digest"):
            e.append("EFFECT_DIGEST_MISMATCH")
        if not isinstance(rec.get("readback_observed_at"), str) or not DT_RE.match(rec.get("readback_observed_at", "")):
            e.append("EFFECT_APPLIED_READBACK_TIME_INVALID")
    elif out == "NOT_APPLIED":
        if not rec.get("reconcile_evidence_ref"):
            e.append("EFFECT_NOT_APPLIED_NEEDS_EVIDENCE")
        att = rec.get("attempt")
        if type(att) is not int or att < 1 or att > 2:
            e.append("EFFECT_ATTEMPT_INVALID")
        elif att == 1 and d not in ("ONE_RETRY_ALLOWED", "RETRY_ALLOWED_ONCE", "SAFE_HOLD"):
            e.append("EFFECT_NOT_APPLIED_DISPOSITION_INVALID")
        elif att == 2 and d != "SAFE_HOLD":
            e.append("EFFECT_RETRY_EXHAUSTED_MUST_SAFE_HOLD")
    if rec.get("retry_count") not in (0, 1):
        e.append("EFFECT_RETRY_COUNT_INVALID")
    if now and isinstance(rec.get("reconciled_at"), str) and rec["reconciled_at"] > now:
        e.append("EFFECT_RECONCILED_AT_IN_FUTURE")
    return sorted(set(e))


def validate_execution_grant(grant: dict, intent: dict | None = None, now: str | None = None) -> list[str]:
    e: list[str] = []
    if grant.get("scope_class") not in ("ENGINEERING_BUILD", "RUNTIME_EFFECT"):
        e.append("GRANT_SCOPE_CLASS_INVALID")
    issuer = str(grant.get("issuer", "")).strip().casefold()
    subject = str(grant.get("subject", "")).strip().casefold()
    if not issuer or not subject or issuer == subject:
        e.append("GRANT_SELF_ISSUED")
    if grant.get("revoked") is not False:
        e.append("GRANT_NOT_ACTIVE")
    if grant.get("parallel_authority") is not False:
        e.append("GRANT_PARALLEL_AUTHORITY_FORBIDDEN")
    if not grant.get("lease_ref") or not grant.get("lease_id") or not grant.get("fencing_token"):
        e.append("GRANT_LEASE_OR_FENCE_MISSING")
    if not isinstance(grant.get("write_scope"), list) or not grant.get("write_scope"):
        e.append("GRANT_WRITE_SCOPE_MISSING")
    for k in ("goal_digest", "plan_digest", "oracle_digest", "scope_digest", "payload_digest"):
        if not isinstance(grant.get(k), str) or not HEX64.match(grant.get(k, "")):
            e.append("GRANT_" + k.upper() + "_INVALID")
    for k in ("valid_until", "issued_at"):
        if not _valid_dt(grant.get(k)):
            e.append("GRANT_" + k.upper() + "_INVALID")
    if now:
        if _valid_dt(grant.get("valid_until")) and grant["valid_until"] <= now:
            e.append("GRANT_EXPIRED")
        if _valid_dt(grant.get("issued_at")) and grant["issued_at"] > now:
            e.append("GRANT_ISSUED_IN_FUTURE")
    if grant.get("scope_class") == "RUNTIME_EFFECT" and not grant.get("verify_grant_receipt_ref"):
        e.append("RUNTIME_EFFECT_GRANT_NEEDS_VERIFY_GRANT_RECEIPT")
    if intent is not None:
        if grant.get("mission_id") != intent.get("mission_id"):
            e.append("GRANT_MISSION_MISMATCH")
        if grant.get("scope_digest") != intent.get("scope_digest"):
            e.append("GRANT_SCOPE_DIGEST_MISMATCH")
        if grant.get("payload_digest") != intent.get("payload_digest"):
            e.append("GRANT_PAYLOAD_DIGEST_MISMATCH")
        if grant.get("idempotency_key") != intent.get("idempotency_key"):
            e.append("GRANT_IDEMPOTENCY_MISMATCH")
        if grant.get("lease_ref") != intent.get("lease_ref") or grant.get("fencing_token") != intent.get("fencing_token"):
            e.append("GRANT_LEASE_OR_FENCE_MISMATCH")
        sc = intent.get("scope") or {}
        if sc.get("may_effect") is not True:
            e.append("INTENT_MAY_EFFECT_FALSE")
        if not sc.get("scope_id") or not sc.get("targets"):
            e.append("INTENT_SCOPE_INVALID")
        if sc.get("scope_id") and grant.get("scope_digest") != intent.get("scope_digest"):
            e.append("INTENT_SCOPE_BINDING_MISMATCH")
    return sorted(set(e))


def admit_effect(intent: dict, grant: dict | None, policy: dict, now: str) -> dict:
    failed: list[str] = []
    keys = [
        "activation_active", "plan_current", "ticket_issued", "freshness_valid",
        "resource_available", "invariant_valid", "domain_adapter_recognized",
    ]
    p = policy if isinstance(policy, dict) else {}
    for k in keys:
        if p.get(k) is not True or type(p.get(k)) is not bool:
            failed.append(k)
    if not isinstance(grant, dict):
        failed.append("grant_missing")
    else:
        failed.extend(validate_execution_grant(grant, intent, now))
    if isinstance(intent, dict) and isinstance(grant, dict):
        if grant.get("scope_class") != "RUNTIME_EFFECT" and (intent.get("scope") or {}).get("may_effect") is True:
            failed.append("ENGINEERING_GRANT_CANNOT_EFFECT_RUNTIME")
    failed = sorted(set(failed))
    return {"decision": "DENY" if failed else "ALLOW", "failed": failed}


class EffectLedger:
    """Reference idempotency/reconciliation ledger for strict negative tests only."""

    def __init__(self) -> None:
        self.by_key: dict[tuple[str, str], dict] = {}

    def record_receipt(self, rec: dict, now: str | None = None) -> dict:
        errs = validate_effect_receipt(rec, now)
        if errs:
            return {"status": "QUARANTINE" if any("DIGEST" in x or "IDEMPOT" in x for x in errs) else "SAFE_HOLD", "errors": errs}
        key = (rec["mission_id"], rec["idempotency_key"])
        prior = self.by_key.get(key)
        if prior is not None:
            if prior.get("payload_digest") != rec.get("payload_digest") or prior.get("scope_digest") != rec.get("scope_digest"):
                return {"status": "QUARANTINE", "errors": ["EFFECT_IDEMPOTENCY_PAYLOAD_OR_SCOPE_CONFLICT"]}
            if prior.get("observed_outcome") == "UNKNOWN" and rec.get("observed_outcome") == "UNKNOWN":
                return {"status": "SAFE_HOLD", "errors": ["UNKNOWN_BLOCKS_RETRY"]}
            if prior.get("observed_outcome") == "UNKNOWN" and rec.get("observed_outcome") == "APPLIED":
                self.by_key[key] = dict(rec)
                return {"status": "RECONCILED_APPLIED_VERIFIED", "errors": []}
            if prior.get("observed_outcome") == "APPLIED":
                return {"status": "IDEMPOTENT_NOOP", "errors": []}
            if prior.get("observed_outcome") == "NOT_APPLIED" and rec.get("attempt") != 2:
                return {"status": "SAFE_HOLD", "errors": ["NOT_APPLIED_RETRY_REQUIRES_ATTEMPT_2"]}
            if prior.get("observed_outcome") == "NOT_APPLIED" and rec.get("attempt") == 2 and rec.get("observed_outcome") == "NOT_APPLIED":
                self.by_key[key] = dict(rec)
                return {"status": "SAFE_HOLD", "errors": ["RETRY_EXHAUSTED"]}
        self.by_key[key] = dict(rec)
        if rec.get("observed_outcome") == "UNKNOWN":
            return {"status": "SAFE_HOLD", "errors": []}
        if rec.get("observed_outcome") == "NOT_APPLIED":
            return {"status": "RETRY_ALLOWED_ONCE", "errors": []}
        return {"status": "APPLIED_VERIFIED", "errors": []}


def validate_evidence_claim(rec: dict) -> list[str]:
    allowed = {
        "provenance": {"VERIFIED", "PARTIAL", "MISSING", "NOT_PERFORMED"},
        "independence": {"VERIFIED", "SINGLE_ORIGIN", "CONFLICTED", "NOT_PERFORMED"},
        "semantic_alignment": {"VERIFIED", "PARTIAL", "MISMATCH", "NOT_PERFORMED"},
        "challenge": {"RESISTED", "UNRESOLVED", "NOT_TRIGGERED", "NOT_PERFORMED"},
    }
    e: list[str] = []
    axes = rec.get("axes") or {}
    for key, vals in allowed.items():
        if axes.get(key) not in vals:
            e.append("CLAIM_AXIS_INVALID:" + key)
    if axes.get("semantic_alignment") == "VERIFIED" and not rec.get("quote"):
        e.append("CLAIM_SEMANTIC_VERIFIED_NEEDS_QUOTE")
    if rec.get("maturity") == "SUPPORTED":
        if axes.get("provenance") != "VERIFIED":
            e.append("CLAIM_SUPPORTED_NEEDS_VERIFIED_PROVENANCE")
        if axes.get("independence") in ("NOT_PERFORMED", "CONFLICTED"):
            e.append("CLAIM_SUPPORTED_INDEPENDENCE_INVALID")
        if axes.get("semantic_alignment") != "VERIFIED":
            e.append("CLAIM_SUPPORTED_NEEDS_SEMANTIC_VERIFIED")
        if rec.get("challenge_required") is True and axes.get("challenge") != "RESISTED":
            e.append("CLAIM_SUPPORTED_CHALLENGE_NOT_RESISTED")
        if rec.get("challenge_required") is False and axes.get("challenge") not in ("NOT_TRIGGERED", "RESISTED"):
            e.append("CLAIM_SUPPORTED_CHALLENGE_INVALID")
        if not rec.get("challenge_required") and axes.get("challenge") == "NOT_PERFORMED":
            e.append("CLAIM_SUPPORTED_CHALLENGE_INVALID")
    return e


def validate_work_packages(items: list[dict]) -> list[str]:
    e: list[str] = []
    ids = [x.get("wp_id") for x in items]
    if len(ids) != len(set(ids)):
        e.append("DAG_DUPLICATE_ID")
    known = set(ids)
    graph = {x.get("wp_id"): list(x.get("depends_on") or []) for x in items}
    for x in items:
        ec = x.get("exit_criteria")
        rb = x.get("rollback")
        ws = x.get("write_scope")
        if not ec or (isinstance(ec, (list, dict)) and len(ec) == 0) or (isinstance(ec, str) and not ec.strip()):
            e.append("DAG_EXIT_CRITERIA_REQUIRED:" + str(x.get("wp_id")))
        if not rb or (isinstance(rb, (list, dict)) and len(rb) == 0) or (isinstance(rb, str) and not rb.strip()):
            e.append("DAG_ROLLBACK_REQUIRED:" + str(x.get("wp_id")))
        if not isinstance(ws, list) or not ws or not all(isinstance(p, str) and p.strip() for p in ws):
            e.append("DAG_WRITE_SCOPE_REQUIRED:" + str(x.get("wp_id")))
        for dep in x.get("depends_on") or []:
            if dep not in known:
                e.append("DAG_UNKNOWN_DEP:" + str(dep))
            if dep == x.get("wp_id"):
                e.append("DAG_SELF_DEP:" + str(dep))
    color: dict[str, int] = {}
    def visit(n: str) -> bool:
        if color.get(n, 0) == 1:
            return False
        if color.get(n, 0) == 2:
            return True
        color[n] = 1
        for dep in graph.get(n, []):
            if dep in graph and not visit(dep):
                return False
        color[n] = 2
        return True
    for n in graph:
        if not visit(n):
            e.append("DAG_CYCLE_DETECTED")
            break
    return sorted(set(e))


def validate_maturity(obj: dict) -> list[str]:
    e: list[str] = []
    for k in ("formally_qualified", "production_release", "owner_ack", "host_attested", "j5", "all_aat_passed"):
        if obj.get(k) is True:
            e.append("MATURITY_OVERCLAIM:" + k)
    allowed = str(obj.get("allowed_claim", "")).upper()
    if any(tok in allowed for tok in ("QUALIFIED", "PRODUCTION", "RELEASED", "OWNER ACK", "J5", "L5 COMPLETE")):
        e.append("MATURITY_ALLOWED_CLAIM_OVERCLAIM")
    if obj.get("maturity") == "LOCAL_CANDIDATE_CLOSURE" and not obj.get("forbidden_claims"):
        e.append("MATURITY_FORBIDDEN_CLAIMS_REQUIRED")
    return e


def validate_effect_intent(rec: dict) -> list[str]:
    e: list[str] = []
    scope = rec.get("scope") or {}
    if scope.get("may_effect") is not True:
        e.append("INTENT_MAY_EFFECT_FALSE")
    if rec.get("attempt") not in (1, 2) or isinstance(rec.get("attempt"), bool):
        e.append("INTENT_ATTEMPT_INVALID")
    if rec.get("attempt") == 2 and not rec.get("idempotency_key"):
        e.append("INTENT_IDEMPOTENCY_KEY_MISSING")
    return e


def validate_effect_attempt_record(rec: dict) -> list[str]:
    e: list[str] = []
    st = rec.get("state")
    if st not in ("IN_FLIGHT", "APPLIED", "NOT_APPLIED", "UNKNOWN", "RECONCILED", "SAFE_HOLD"):
        e.append("ATTEMPT_STATE_INVALID")
    if st == "UNKNOWN" and not rec.get("evidence_ref"):
        e.append("ATTEMPT_UNKNOWN_NEEDS_RECONCILE_EVIDENCE")
    if st == "APPLIED" and not rec.get("evidence_ref"):
        e.append("ATTEMPT_APPLIED_NEEDS_READBACK_EVIDENCE")
    return e


def validate_research_decision(rec: dict) -> list[str]:
    e: list[str] = []
    if rec.get("research_channel") not in ("A", "B", "A_AND_B"):
        e.append("RESEARCH_CHANNEL_INVALID")
    if rec.get("scientific_stratum") not in ("T", "R", "QI", "Q"):
        e.append("SCIENTIFIC_STRATUM_INVALID")
    if rec.get("distillation_kind") not in ("DOCUMENT_KNOWLEDGE", "METHOD_CAPABILITY", "MODEL_PARAMETER"):
        e.append("DISTILLATION_KIND_INVALID")
    if rec.get("status") not in ("CANDIDATE", "HOLD", "NOT_RUN"):
        e.append("RESEARCH_DECISION_STATUS_INVALID")
    for sd in rec.get("span_dispositions") or []:
        if sd not in ("MAPPED", "AMBIGUOUS", "NOT_APPLICABLE", "REJECTED", "UNREVIEWED"):
            e.append("RESEARCH_SPAN_DISPOSITION_INVALID")
    return e


def validate_authority_supersession(clause: dict) -> list[str]:
    e: list[str] = []
    for k in (
        "clause_id", "scope_class", "superseded_refs", "superseding_authority",
        "legacy_aliases", "allowed_locations", "ratifier", "effective_from",
        "status", "fail_closed_code",
    ):
        if k not in clause:
            e.append("SUPERSESSION_FIELD_MISSING:" + k)
    if clause.get("status") not in ("CANDIDATE_OWNER_HOLD", "ACTIVE"):
        e.append("SUPERSESSION_STATUS_INVALID")
    if clause.get("status") == "CANDIDATE_OWNER_HOLD":
        # Unratified clauses must not claim final authority in their declared effect.
        if clause.get("declared_effect") in ("REPLACES_UPPER_SOURCE", "ACTIVE_AUTHORITY", "SECOND_AUTHORITY"):
            e.append("UNRATIFIED_AUTHORITY_OVERRIDE")
        if clause.get("parallel_authority_allowed") is not False:
            e.append("SUPERSESSION_PARALLEL_AUTHORITY_FORBIDDEN")
        if clause.get("single_writer_required") is not True:
            e.append("SUPERSESSION_SINGLE_WRITER_REQUIRED")
    if not isinstance(clause.get("superseded_refs"), list) or not clause.get("superseded_refs"):
        e.append("SUPERSESSION_REFS_REQUIRED")
    if not isinstance(clause.get("legacy_aliases"), list):
        e.append("SUPERSESSION_ALIASES_MISSING")
    return sorted(set(e))


def validate_gate_receipt(receipt: dict, required_cases: list[str], now: str, author_principals=None, expected_profile=None, receipts: dict | None = None) -> list[str]:
    e: list[str] = []
    if receipt.get("schema_version") != 3 or receipt.get("kind") != "GateReceipt":
        e.append("GATE_KIND_OR_VERSION")
    prof = receipt.get("review_profile")
    if prof not in ("RRR", "ABAR", "FSAR"):
        e.append("REVIEW_PROFILE_INVALID")
    if expected_profile and prof != expected_profile:
        e.append("REVIEW_PROFILE_MISMATCH")
    rctx = str(receipt.get("reviewer_context_id", "")).strip()
    mctx = str(receipt.get("maker_context_id", "")).strip()
    if not rctx or not mctx or rctx.casefold() == mctx.casefold():
        e.append("REVIEW_SELF_REVIEW")
    issuer = str(receipt.get("issuer_principal", "")).strip().casefold()
    authors = {str(x).strip().casefold() for x in ([receipt.get("author_principal")] + list(author_principals or [])) if x}
    if not issuer or issuer in authors:
        e.append("SELF_ISSUED_RECEIPT")
    ia = str(receipt.get("issuer_authority", ""))
    if ia not in ALLOWED_ISSUER_AUTHORITIES or ia.upper() in LEGACY_AUTHORITY_TERMS:
        e.append("LEGACY_OR_UNKNOWN_ISSUER_AUTHORITY")
    for k in ("scope_digest", "subject_digest", "plan_digest", "oracle_digest"):
        if not isinstance(receipt.get(k), str) or not HEX64.match(receipt.get(k, "")):
            e.append(k.upper() + "_INVALID")
    for k in ("gate_id", "issuer_authority", "signature_ref", "checker_version", "expected_cases_manifest_ref"):
        if not isinstance(receipt.get(k), str) or not receipt.get(k):
            e.append("GATE_" + k.upper() + "_MISSING")
    if receipt.get("status") != "PASS":
        e.append("GATE_NOT_PASS")
    got = receipt.get("exact_cases") if isinstance(receipt.get("exact_cases"), list) else []
    if sorted(got) != sorted(required_cases) or len(set(got)) != len(got):
        e.append("EXACT_CASE_SET_MISMATCH")
    if receipt.get("skipped_cases") != []:
        e.append("SKIPPED_CASES_PRESENT")
    if receipt.get("blocking_findings") != []:
        e.append("BLOCKING_FINDINGS_PRESENT")
    if not _valid_dt(receipt.get("issued_at")):
        e.append("GATE_ISSUED_AT_INVALID")
    if not _valid_dt(receipt.get("expires_at")) or receipt.get("expires_at", "") <= now:
        e.append("GATE_EXPIRED")
    if _valid_dt(receipt.get("issued_at")) and receipt.get("issued_at", "") > now:
        e.append("GATE_ISSUED_IN_FUTURE")
    if receipts is not None:
        ref = receipt.get("receipt_ref")
        if ref is not None and ref not in receipts:
            e.append("GATE_RECEIPT_REF_UNRESOLVED")
    return sorted(set(e))


def validate_qualification(receipt: dict, required_cases: list[str], now: str, author_principals=None, receipts: dict | None = None) -> list[str]:
    e: list[str] = []
    if receipt.get("schema_version") != 3 or receipt.get("kind") != "QualificationReceipt":
        e.append("QUALIFICATION_KIND_OR_VERSION")
    if receipt.get("review_profile") != "FSAR":
        e.append("QUALIFICATION_REVIEW_PROFILE_NOT_FSAR")
    rctx = str(receipt.get("reviewer_context_id", "")).strip()
    mctx = str(receipt.get("maker_context_id", "")).strip()
    if not rctx or not mctx or rctx.casefold() == mctx.casefold():
        e.append("QUALIFICATION_SELF_REVIEW")
    issuer = str(receipt.get("issuer_principal", "")).strip().casefold()
    authors = {str(x).strip().casefold() for x in ([receipt.get("author_principal")] + list(author_principals or [])) if x}
    if not issuer or issuer in authors:
        e.append("SELF_ISSUED_QUALIFICATION")
    ia = str(receipt.get("issuer_authority", ""))
    if ia not in ALLOWED_ISSUER_AUTHORITIES or ia.upper() in LEGACY_AUTHORITY_TERMS:
        e.append("LEGACY_OR_UNKNOWN_ISSUER_AUTHORITY")
    if receipt.get("verdict") != "QUALIFIED":
        e.append("NOT_QUALIFIED_VERDICT")
    got = receipt.get("exact_cases") if isinstance(receipt.get("exact_cases"), list) else []
    if not got or sorted(got) != sorted(required_cases) or len(set(got)) != len(got):
        e.append("QUALIFICATION_EXACT_CASE_SET_MISMATCH")
    if receipt.get("skipped_cases") != []:
        e.append("QUALIFICATION_SKIPPED_CASES_PRESENT")
    for k in ("expected_cases_manifest_ref", "issuer_authority", "signature_ref", "checker_version", "aes_verify_accept_ref", "pa_assure_ref"):
        if not isinstance(receipt.get(k), str) or not receipt.get(k):
            e.append("QUALIFICATION_" + k.upper() + "_MISSING")
    for k in ("subject_digest", "scope_digest"):
        if not isinstance(receipt.get(k), str) or not HEX64.match(receipt.get(k, "")):
            e.append(k.upper() + "_INVALID")
    if not _valid_dt(receipt.get("issued_at")):
        e.append("QUALIFICATION_ISSUED_AT_INVALID")
    if not _valid_dt(receipt.get("expires_at")) or receipt.get("expires_at", "") <= now:
        e.append("QUALIFICATION_EXPIRED")
    if receipts is not None:
        for k in ("aes_verify_accept_ref", "pa_assure_ref"):
            if receipt.get(k) not in receipts:
                e.append("QUALIFICATION_REF_UNRESOLVED:" + k)
    return sorted(set(e))


def evaluate_release(decision: dict, receipts: dict | None = None, blocking_crs: set[str] | list[str] | None = None, stale_nodes: set[str] | list[str] | None = None, no_blocking_cr: bool = False, no_stale: bool = False, conjunct_evidence: dict | None = None, revoked_lkgs: list[str] | None = None) -> dict:
    if not isinstance(decision, dict) or decision.get("schema_version") != 3 or decision.get("kind") != "ReleaseDecision":
        return {"status": "FAIL_CLOSED", "failed": ["decision_invalid"]}
    failed: list[str] = []
    for k in ("subject_digest", "scope_digest", "gate_packet_digest"):
        if not isinstance(decision.get(k), str) or not HEX64.match(decision.get(k, "")):
            failed.append(k + "_invalid")
    for k in ("release_scope", "decided_at"):
        if not isinstance(decision.get(k), str) or not decision.get(k):
            failed.append(k + "_missing")
    gates = decision.get("required_gates")
    ids: list[str] = []
    if not isinstance(gates, list) or not gates:
        failed.append("required_gates_missing")
    else:
        for g in gates:
            if not isinstance(g, dict):
                failed.append("gate_not_object")
                continue
            gid = g.get("gate_id")
            ids.append(gid)
            if gid not in RELEASE_GATE_IDS:
                failed.append("unknown_gate:" + str(gid))
            if type(g.get("passed")) is not bool or g.get("passed") is not True:
                failed.append("gate_not_true:" + str(gid))
            if not isinstance(g.get("receipt_ref"), str) or not g.get("receipt_ref"):
                failed.append("gate_receipt_missing:" + str(gid))
            elif receipts is not None and g.get("receipt_ref") not in receipts:
                failed.append("gate_receipt_unresolved:" + str(gid))
        if len(ids) != len(set(ids)):
            failed.append("duplicate_gate_id")
        for required in sorted(RELEASE_GATE_IDS):
            if required not in ids:
                failed.append("required_gate_missing:" + required)
    ack = decision.get("owner_ack")
    if not isinstance(ack, dict) or ack.get("confirmed") is not True:
        failed.append("owner_ack_false")
    else:
        if not isinstance(ack.get("ack_ref"), str) or not ack.get("ack_ref"):
            failed.append("owner_ack_ref_missing")
        if ack.get("subject_digest") != decision.get("subject_digest"):
            failed.append("owner_ack_subject_mismatch")
        if ack.get("scope_digest") != decision.get("scope_digest"):
            failed.append("owner_ack_scope_mismatch")
    if decision.get("local_only_marker") is not False:
        failed.append("local_only_marker_present")
    if blocking_crs:
        failed.append("blocking_crs_present")
    if stale_nodes:
        failed.append("stale_present")
    if no_blocking_cr is not True:
        failed.append("no_blocking_cr_not_true")
    if no_stale is not True:
        failed.append("no_stale_not_true")
    if revoked_lkgs:
        failed.append("lkg_revoked_blocks_release")
    conjuncts = [
        "BaselineVerified", "ContractConformant", "NativeEffectVerified",
        "IndependentAcceptance", "RegressionPassed", "RollbackAvailable",
    ]
    ce = conjunct_evidence if isinstance(conjunct_evidence, dict) else {}
    for c in conjuncts:
        if ce.get(c) is not True or type(ce.get(c)) is not bool:
            failed.append("release_conjunct_not_true:" + c)
    return {"status": "FAIL_CLOSED" if failed else "RELEASE_ELIGIBLE_CANDIDATE", "failed": sorted(set(failed))}


def validate_lkg(lkg: dict, ledger: EffectLedger | None = None, receipt_registry: set[str] | dict | list[str] | None = None) -> list[str]:
    e: list[str] = []
    if lkg.get("schema_version") != 3 or lkg.get("kind") != "LKGManifest":
        e.append("LKG_KIND_OR_VERSION")
    if lkg.get("status") != "LKG":
        e.append("LKG_STATUS_NOT_LKG")
    if lkg.get("restore_tested") is not True:
        e.append("LKG_RESTORE_NOT_TESTED")
    for k in ("restore_readback_ref", "snapshot_ref", "rollback_receipt_ref", "version_pointer",
              "subject_digest", "manifest_digest", "effect_ledger_ref", "preserved_history_ref",
              "aes_release_pin_ref", "aes_delivery_manifest_ref", "install_readback_ref", "scope_digest"):
        if not isinstance(lkg.get(k), str) or not lkg.get(k):
            e.append("LKG_" + k.upper() + "_MISSING")
    for k in ("manifest_digest", "restore_readback_digest", "subject_digest", "scope_digest"):
        if not isinstance(lkg.get(k), str) or not HEX64.match(lkg.get(k, "")):
            e.append("LKG_" + k.upper() + "_INVALID")
    if not _valid_dt(lkg.get("restore_observed_at")):
        e.append("LKG_RESTORE_TIME_MISSING")
    if lkg.get("manifest_digest") != lkg.get("restore_readback_digest"):
        e.append("LKG_DIGEST_MISMATCH")
    if receipt_registry is None:
        e.append("LKG_REF_REGISTRY_REQUIRED")
    else:
        known = set(receipt_registry.keys()) if isinstance(receipt_registry, dict) else set(receipt_registry)
        for k in ("snapshot_ref", "aes_release_pin_ref", "aes_delivery_manifest_ref",
                  "install_readback_ref", "restore_readback_ref", "rollback_receipt_ref",
                  "effect_ledger_ref", "preserved_history_ref"):
            if lkg.get(k) not in known:
                e.append("LKG_REF_UNRESOLVED:" + k)
    if ledger is not None:
        if any(r.get("observed_outcome") == "UNKNOWN" for r in ledger.by_key.values()):
            e.append("LKG_UNKNOWN_EFFECT_UNRECONCILED")
    return sorted(set(e))


def revoke_lkg(lkg: dict, reason: str, downstream: list[str] | None = None) -> dict:
    if not lkg.get("lkg_id"):
        return {"status": "REJECTED", "errors": ["LKG_ID_MISSING"]}
    return {
        "event_type": "LKG_REVOKED",
        "target": lkg["lkg_id"],
        "reason": reason,
        "downstream_stale": sorted(set(downstream or [])),
        "status": "REVOKED",
        "blocks_release": True,
        "authority_granted": False,
    }


EXPECTED_AUTHORITY = [
    "SUNF-VNMCE V2.0-HMGF_討論.md",
    "E12-CRE V2.0 x E12-KAF_討論.md",
    "12-EDD × HY-LTK × SUNF-VNMCE 全域工程整合藍圖.md",
    "12-EDD_12經統一工程解碼字典_藍圖.md",
    "道德經第一思想領域：道的本體論",
    "HQMCF-QFC V7.0-MCF_藍圖.md",
]


def validate_authority_stack(bindings: list[dict]) -> list[str]:
    e: list[str] = []
    if not isinstance(bindings, list) or len(bindings) != 6:
        return ["AUTHORITY_STACK_MUST_HAVE_6"]
    ranks = []
    docs = {}
    for b in bindings:
        if not isinstance(b, dict):
            e.append("AUTHORITY_BINDING_NOT_OBJECT")
            continue
        r = b.get("rank")
        if type(r) is not int or not 1 <= r <= 6:
            e.append("AUTHORITY_RANK_INVALID")
        else:
            ranks.append(r)
            docs[r] = b.get("document")
        if b.get("kind") != "AuthorityBinding":
            e.append("AUTHORITY_KIND_INVALID")
        if b.get("schema_version") != 2:
            e.append("AUTHORITY_SCHEMA_VERSION_INVALID")
        if b.get("precedence_scope") != "DOCUMENT_SUBORDINATION_ONLY":
            e.append("AUTHORITY_PRECEDENCE_SCOPE_INVALID")
    if sorted(ranks) != [1, 2, 3, 4, 5, 6]:
        e.append("AUTHORITY_ORDER_MISMATCH")
    for i, doc in enumerate(EXPECTED_AUTHORITY, 1):
        if docs.get(i) != doc:
            e.append(f"AUTHORITY_RANK_{i}_MISMATCH")
    return sorted(set(e))


def validate_legacy_alias(binding: dict) -> list[str]:
    e: list[str] = []
    if not isinstance(binding, dict):
        return ["LEGACY_ALIAS_NOT_OBJECT"]
    if binding.get("schema_version") != 2 or binding.get("kind") != "LegacyAliasBinding":
        e.append("LEGACY_ALIAS_KIND_OR_VERSION")
    term = binding.get("legacy_term")
    if term not in ("AGENT", "SUB_AGENT", "SWARM", "HARNESS", "LOOP", "ECP", "NATIVE_PEP", "TQAEP"):
        e.append("LEGACY_TERM_INVALID")
    if binding.get("primary_architecture_allowed") is not False:
        e.append("LEGACY_PRIMARY_ARCHITECTURE_FORBIDDEN")
    if binding.get("parallel_authority_allowed") is not False:
        e.append("LEGACY_PARALLEL_AUTHORITY_FORBIDDEN")
    if binding.get("allowed_location") not in ("APPENDIX_B", "ADAPTER_CODE", "HISTORY_EVIDENCE_ONLY"):
        e.append("LEGACY_LOCATION_INVALID")
    nt = binding.get("native_terms")
    if not isinstance(nt, list) or not nt or not all(isinstance(x, str) and x for x in nt):
        e.append("LEGACY_NATIVE_TERMS_MISSING")
    owner = str(binding.get("canonical_owner", ""))
    if term in ("ECP", "NATIVE_PEP", "TQAEP") and owner not in ("AES", "AES_PA_ASES"):
        e.append("LEGACY_OWNER_MUST_BE_AES")
    if term in ("AGENT", "SUB_AGENT", "SWARM", "HARNESS", "LOOP") and owner not in ("MHC_HOLON", "AES"):
        e.append("LEGACY_OWNER_MUST_BE_MHC_HOLON_OR_AES")
    if not isinstance(binding.get("evidence_refs"), list) or not binding.get("evidence_refs"):
        e.append("LEGACY_EVIDENCE_REFS_MISSING")
    return sorted(set(e))


def validate_required_source_set(actual_paths: list[str] | set[str], required_paths: list[str] | None = None) -> list[str]:
    required = required_paths or [
        "source/SUNF-VNMCE V2.0-HMGF_討論.md",
        "source/E12-CRE V2.0 x E12-KAF_討論.md",
        "source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md",
        "source/12-EDD_12經統一工程解碼字典_藍圖.md",
        "source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md",
        "source/HQMCF-QFC V7.0-MCF_藍圖.md",
        "AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md",
    ]
    actual = set(actual_paths)
    return sorted("REQUIRED_SOURCE_MISSING:" + x for x in required if x not in actual)


def validate_profile_status_register(reg: dict) -> list[str]:
    e: list[str] = []
    profiles = reg.get("profiles") or {}
    hy = profiles.get("HY-LTK") or {}
    hq = profiles.get("hqmcf-qfc-mcf") or {}
    if hy.get("status") != "FAIL-CLOSED" or hy.get("qualified") is not False:
        e.append("PROFILE_HY_MUST_FAIL_CLOSED_NOT_QUALIFIED")
    if "not L5" not in str(hy.get("public_label", "")):
        e.append("PROFILE_HY_PUBLIC_LABEL_MUST_NOT_L5")
    if len(hy.get("stale_patterns") or []) != 10:
        e.append("PROFILE_HY_STALE_PATTERNS_INVALID")
    if set(hy.get("missing") or []) != {"owner_ratification", "source_truth", "flywheel_net_gain", "trusted_receipts"}:
        e.append("PROFILE_HY_MISSING_FIELDS_INVALID")
    if hq.get("status") != "FAIL-CLOSED" or hq.get("qualified") is not False:
        e.append("PROFILE_HQMCF_MUST_FAIL_CLOSED_NOT_QUALIFIED")
    for gid, st in (hq.get("gates") or {}).items():
        if st in ("PASS", "PASSED", "QUALIFIED", "ACTIVE"):
            e.append("PROFILE_HQMCF_GATE_OVERCLAIM:" + str(gid))
    if (hq.get("qfc_families") or []) != [f"QF{i:02d}" for i in range(1, 9)]:
        e.append("PROFILE_HQMCF_QFC_FAMILIES_INVALID")
    return sorted(set(e))


CLAIM_PERCENT_RE = re.compile(r"(?:改善|提升|成功率|成本節省|淨收益|improve(?:ment)?|success\s*rate|cost\s*sav(?:ing)?)[^\n]{0,20}\d+(?:\.\d+)?\s*%|\d+(?:\.\d+)?\s*%\s*(?:改善|提升|成功率|成本節省|淨收益|improvement|better|savings)", re.I)


def scan_claim_ceiling(text: str, arms_not_run: bool = True) -> list[str]:
    e: list[str] = []
    if arms_not_run and CLAIM_PERCENT_RE.search(text or ""):
        e.append("REJECT_REPORT_UNSUPPORTED_PERFORMANCE_CLAIM")
    return e


def validate_work_package_disjoint(items: list[dict]) -> list[str]:
    e: list[str] = []
    seen: dict[str, str] = {}
    for x in items:
        ws = x.get("write_scope")
        if not isinstance(ws, list) or not ws or not all(isinstance(p, str) and p.strip() for p in ws):
            e.append("WP_WRITE_SCOPE_INVALID:" + str(x.get("wp_id") or x.get("id")))
            continue
        for p in ws:
            norm = p.replace("\\", "/").rstrip("/").lower()
            if norm in seen and seen[norm] != (x.get("wp_id") or x.get("id")):
                e.append("WP_WRITE_SCOPE_OVERLAP:" + norm)
            seen[norm] = x.get("wp_id") or x.get("id")
    return sorted(set(e))


def validate_requirement_traceability(requirements: list[dict], trace_rows: list[dict], goals: set[str], wp_ids: set[str], acceptance_ids: set[str]) -> list[str]:
    e: list[str] = []
    req_ids = {r.get("req_id") for r in requirements}
    trace_ids = {r.get("req_id") for r in trace_rows}
    if req_ids != trace_ids:
        e.append("REQ_TRACE_SET_MISMATCH")
    trace_by = {r.get("req_id"): r for r in trace_rows}
    for r in requirements:
        rid = r.get("req_id")
        tr = trace_by.get(rid)
        if not tr:
            continue
        for ac in r.get("acceptance_refs") or []:
            if ac not in acceptance_ids:
                e.append("REQ_ACCEPTANCE_REF_UNRESOLVED:" + str(rid))
            if ac not in (tr.get("acceptance_refs") or []) and ac != tr.get("acceptance_ref"):
                e.append("REQ_TRACE_ACCEPTANCE_MISMATCH:" + str(rid))
        for gid in tr.get("goal_ids") or []:
            if gid not in goals:
                e.append("REQ_GOAL_UNRESOLVED:" + str(rid))
        for wid in tr.get("work_package_ids") or []:
            if wid not in wp_ids:
                e.append("REQ_WP_UNRESOLVED:" + str(rid))
        if not (r.get("acceptance_refs") or []):
            e.append("REQ_ACCEPTANCE_EMPTY:" + str(rid))
    return sorted(set(e))


def semantic_errors(obj: dict) -> list[str]:
    kind = obj.get("kind")
    if kind == "KafRecordEnvelope": return validate_kaf_record(obj)
    if kind == "EngineeringNavigatorDecision": return validate_navigator(obj)
    if kind == "CompileStageRecord": return validate_compile_record(obj)
    if kind == "EvidenceClaim": return validate_evidence_claim(obj)
    if kind == "AfcCandidate": return validate_afc_candidate(obj)
    if kind == "HandoffEnvelope": return validate_handoff(obj, set(SUNF16) | {"CellProfile", "IntentContract"})
    if kind == "EffectReceipt": return validate_effect_receipt(obj)
    if kind == "EffectIntent": return validate_effect_intent(obj)
    if kind == "EffectAttemptRecord": return validate_effect_attempt_record(obj)
    if kind == "ExecutionGrant": return validate_execution_grant(obj)
    if kind == "ResearchDecision": return validate_research_decision(obj)
    if kind == "WorkPackage": return validate_work_packages([obj])
    if kind == "MaturityClaim": return validate_maturity(obj)
    return []


def validate_example(schema: dict, obj: dict) -> dict:
    kind = obj.get("kind")
    defs = schema.get("$defs", {})
    if kind not in defs:
        return {"ok": False, "errors": ["UNKNOWN_DEFINITION:" + str(kind)]}
    errs = validate_json_schema_subset(defs[kind], obj, schema)
    example_asset_registry = {
        "KAF-A-001": {"record_id": "KAF-A-001", "asset_type": "algorithm", "profile": "E12-11+1", "revision": 1, "content_digest": "a" * 64, "authority_granted": False},
        "KAF-F-001": {"record_id": "KAF-F-001", "asset_type": "function", "profile": "E12-11+1", "revision": 1, "content_digest": "b" * 64, "authority_granted": False},
        "KAF-C-001": {"record_id": "KAF-C-001", "asset_type": "code", "profile": "E12-11+1", "revision": 1, "content_digest": "c" * 64, "authority_granted": False},
        "SP-001": {"kind": "SourceSpan", "span_id": "SP-001"},
    }
    example_nav_registry = {
        "KAF-A-001": {"state": "QUALIFIED", "current": True, "scope": "scope://e12-kaf/read-only"},
    }
    if kind == "AfcCandidate":
        errs += validate_afc_candidate(obj, example_asset_registry)
    elif kind == "EngineeringNavigatorDecision":
        errs += validate_navigator(obj, example_nav_registry)
    else:
        errs += semantic_errors(obj)
    errs = list(dict.fromkeys(errs))
    return {"ok": not errs, "errors": errs}


class RegistryLedger:
    """Reference-only append-only ledger used for negative/stateful contract tests.

    It is not a deployed E12-KAF product implementation and has no authority to
    grant, qualify, or perform runtime effects.
    """

    def __init__(self) -> None:
        self.records: dict[tuple[str, int], dict] = {}
        self.latest_revision: dict[str, int] = {}

    def append(self, rec: dict) -> dict:
        errs = validate_kaf_record(rec)
        if errs:
            return {"status": "REJECTED", "errors": errs}
        rid = rec["record_id"]
        rev = rec["revision"]
        key = (rid, rev)
        if key in self.records:
            if self.records[key]["content_digest"] == rec["content_digest"]:
                return {"status": "IDEMPOTENT_NOOP", "errors": []}
            return {"status": "QUARANTINE", "errors": ["KAF_SAME_ID_REVISION_DIFFERENT_DIGEST"]}
        if rev > 1:
            prev_rev = self.latest_revision.get(rid)
            if prev_rev is None:
                return {"status": "REJECTED", "errors": ["KAF_PARENT_RECORD_MISSING"]}
            if rev != prev_rev + 1:
                return {"status": "REJECTED", "errors": ["KAF_REVISION_GAP"]}
            if rev <= prev_rev:
                return {"status": "REJECTED", "errors": ["KAF_REVISION_NOT_MONOTONIC"]}
            prev = self.records[(rid, prev_rev)]
            if rec.get("parent_digest") != prev["content_digest"]:
                return {"status": "REJECTED", "errors": ["KAF_PARENT_DIGEST_MISMATCH"]}
        else:
            if rid in self.latest_revision:
                return {"status": "REJECTED", "errors": ["KAF_REV1_AFTER_EXISTING"]}
        self.records[key] = dict(rec)
        self.latest_revision[rid] = max(rev, self.latest_revision.get(rid, 0))
        return {"status": "APPENDED", "errors": []}

    def stale_closure(self, changed: str) -> list[str]:
        reverse: dict[str, list[str]] = {}
        for (rid, rev), rec in self.records.items():
            if rev != self.latest_revision.get(rid):
                continue
            for edge in rec.get("typed_edges") or []:
                if isinstance(edge, dict):
                    target = str(edge.get("to_id") or "").strip()
                    if target:
                        reverse.setdefault(target, []).append(rid)
                elif isinstance(edge, str) and ":" in edge:
                    target = edge.split(":", 1)[1].strip()
                    reverse.setdefault(target, []).append(rid)
        out = {changed}
        stack = [changed]
        while stack:
            cur = stack.pop()
            for nxt in reverse.get(cur, []):
                if nxt not in out:
                    out.add(nxt)
                    stack.append(nxt)
        return sorted(out)


def validate_traceability(trace16: dict, trace24: dict, valid_test_names: set[str] | list[str] | None = None) -> list[str]:
    e: list[str] = []
    valid_tests = set(valid_test_names or [])
    if not valid_tests:
        e.append("TRACE_TEST_REGISTRY_REQUIRED")
    rows16 = trace16.get("contracts")
    if not isinstance(rows16, list) or len(rows16) != 16:
        e.append("TRACE16_COUNT_INVALID")
    else:
        names = [r.get("contract") for r in rows16]
        if names != SUNF16:
            e.append("TRACE16_NAMES_OR_ORDER_INVALID")
        required = {"contract", "owner", "native_carrier", "schema_or_field", "gate", "test", "status"}
        for r in rows16:
            if not required.issubset(r):
                e.append("TRACE16_FIELD_MISSING:" + str(r.get("contract")))
            if not str(r.get("gate") or "").strip() or not str(r.get("test") or "").strip():
                e.append("TRACE16_UNMAPPED:" + str(r.get("contract")))
            if valid_tests:
                for tn in re.split(r"[;,]\s*", str(r.get("test") or "")):
                    tn = tn.strip()
                    if tn and tn not in valid_tests:
                        e.append("TRACE16_TEST_UNRESOLVED:" + tn)
    rows24 = trace24.get("invariants")
    if not isinstance(rows24, list) or len(rows24) != 24:
        e.append("TRACE24_COUNT_INVALID")
    else:
        ids = [r.get("id") for r in rows24]
        if ids != SUNF24:
            e.append("TRACE24_IDS_OR_ORDER_INVALID")
        required = {"id", "invariant", "owner", "gate", "test", "status"}
        for r in rows24:
            if not required.issubset(r):
                e.append("TRACE24_FIELD_MISSING:" + str(r.get("id")))
            if not str(r.get("gate") or "").strip() or not str(r.get("test") or "").strip():
                e.append("TRACE24_UNMAPPED:" + str(r.get("id")))
            if valid_tests:
                for tn in re.split(r"[;,]\s*", str(r.get("test") or "")):
                    tn = tn.strip()
                    if tn and tn not in valid_tests:
                        e.append("TRACE24_TEST_UNRESOLVED:" + tn)
    return sorted(set(e))


def validate_tool_matrix(matrix: dict, required_terms: list[str] | None = None) -> list[str]:
    e: list[str] = []
    tools = matrix.get("tools")
    if not isinstance(tools, list) or not tools:
        return ["TOOL_MATRIX_EMPTY"]
    names = []
    for row in tools:
        term = row.get("term")
        names.append(term)
        for k in ("term", "source_locator", "role", "status", "anti_downgrade"):
            if not row.get(k):
                e.append("TOOL_FIELD_MISSING:" + str(term) + ":" + k)
        if row.get("status") not in TOOL_STATUSES:
            e.append("TOOL_STATUS_INVALID:" + str(term))
        if row.get("anti_downgrade") not in ANTI_DOWNGRADE:
            e.append("TOOL_ANTI_DOWNGRADE_INVALID:" + str(term))
        if row.get("status") == "ADOPT_CANDIDATE" and row.get("owner_gate_required") is not False:
            e.append("TOOL_ADOPT_WITHOUT_CANDIDATE_BOUNDARY:" + str(term))
    if len(names) != len(set(names)):
        e.append("TOOL_TERM_DUPLICATE")
    if required_terms:
        missing = [t for t in required_terms if t not in names]
        for t in missing:
            e.append("TOOL_REQUIRED_TERM_MISSING:" + t)
    return sorted(set(e))
