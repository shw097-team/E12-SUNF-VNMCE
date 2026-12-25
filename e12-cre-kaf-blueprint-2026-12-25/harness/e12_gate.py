from __future__ import annotations
import re
from typing import Any

ASSET_TYPES = ["knowledge", "algorithm", "function", "code", "data"]
RECORD_STATES = ["RAW", "CANDIDATE", "SUPPORTED", "QUALIFIED", "CONFLICTED", "STALE", "REJECTED", "SUPERSEDED"]
NAVIGATOR_DECISIONS = ["REUSE", "ADAPT", "COMPOSE", "EXTEND", "RESEARCH", "REJECT"]
COMPILE_STAGES = ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"]
AXES_VALUES = {
    "provenance": {"VERIFIED", "PARTIAL", "MISSING", "NOT_PERFORMED"},
    "independence": {"VERIFIED", "SINGLE_ORIGIN", "CONFLICTED", "NOT_PERFORMED"},
    "semantic_alignment": {"VERIFIED", "PARTIAL", "MISMATCH", "NOT_PERFORMED"},
    "challenge": {"RESISTED", "UNRESOLVED", "NOT_TRIGGERED", "NOT_PERFORMED"},
}
HIERARCHY = [
    "SUNF-VNMCE V2.0-HMGF_討論",
    "E12-CRE V2.0 x E12-KAF_討論",
    "12-EDD × HY-LTK × SUNF-VNMCE 全域工程整合藍圖",
    "12-EDD_12經統一工程解碼字典_藍圖",
    "道德經第一思想領域：道的本體論",
    "HQMCF-QFC V7.0-MCF_藍圖",
]

def _type_ok(typ: str, value: Any) -> bool:
    if typ == "object": return isinstance(value, dict)
    if typ == "array": return isinstance(value, list)
    if typ == "string": return isinstance(value, str)
    if typ == "integer": return isinstance(value, int) and not isinstance(value, bool)
    if typ == "number": return isinstance(value, (int, float)) and not isinstance(value, bool)
    if typ == "boolean": return isinstance(value, bool)
    if typ == "null": return value is None
    return True

def _json_eq(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool): return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a == b
    return type(a) is type(b) and a == b

def _resolve(root: dict, ref: str) -> dict:
    if not ref.startswith("#/$defs/"):
        raise ValueError("UNSUPPORTED_REF:" + ref)
    cur: Any = root
    for part in ref[2:].split("/"):
        cur = cur[part]
    return cur

def validate_schema(schema: dict, root: dict | None, value: Any, path: str = "$") -> list[str]:
    root = root or schema
    errs: list[str] = []
    if "$ref" in schema:
        return validate_schema(_resolve(root, schema["$ref"]), root, value, path)
    if "const" in schema and not _json_eq(value, schema["const"]):
        errs.append(f"{path}:CONST_EXPECTED:{schema['const']}")
    if "enum" in schema and not any(_json_eq(value, x) for x in schema["enum"]):
        errs.append(f"{path}:ENUM_INVALID:{value}")
    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_type_ok(t, value) for t in types):
            errs.append(f"{path}:TYPE_INVALID:{types}")
            return errs
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for req in schema.get("required", []):
            if req not in value:
                errs.append(f"{path}:REQUIRED_MISSING:{req}")
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errs.append(f"{path}:ADDITIONAL_PROPERTY:{key}")
        for key, sub in props.items():
            if key in value:
                errs.extend(validate_schema(sub, root, value[key], f"{path}.{key}"))
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errs.append(f"{path}:MIN_ITEMS:{schema['minItems']}")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errs.append(f"{path}:MAX_ITEMS:{schema['maxItems']}")
        if "items" in schema:
            for i, item in enumerate(value):
                errs.extend(validate_schema(schema["items"], root, item, f"{path}[{i}]"))
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errs.append(f"{path}:MIN_LENGTH:{schema['minLength']}")
        if "pattern" in schema and re.search(schema["pattern"], value) is None:
            errs.append(f"{path}:PATTERN_MISMATCH:{schema['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errs.append(f"{path}:MINIMUM:{schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errs.append(f"{path}:MAXIMUM:{schema['maximum']}")
    return errs

def validate_kaf_record(rec: dict) -> list[str]:
    e: list[str] = []
    if rec.get("asset_type") not in ASSET_TYPES:
        e.append("KAF_ASSET_TYPE_INVALID")
    if rec.get("state") not in RECORD_STATES:
        e.append("KAF_STATE_INVALID")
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
    if isinstance(rec.get("revision"), int) and rec.get("revision") > 1 and not rec.get("parent_digest"):
        e.append("KAF_REV_N_PARENT_REQUIRED")
    return e

def validate_navigator(rec: dict) -> list[str]:
    e: list[str] = []
    d = rec.get("decision")
    if d not in NAVIGATOR_DECISIONS:
        e.append("NAV_DECISION_INVALID")
    if d in ("REUSE", "ADAPT", "COMPOSE") and not rec.get("selected_assets"):
        e.append("NAV_SELECTED_ASSETS_REQUIRED")
    if d == "REJECT" and not rec.get("reject_reason"):
        e.append("NAV_REJECT_REASON_REQUIRED")
    if d == "RESEARCH" and rec.get("selected_assets"):
        e.append("NAV_RESEARCH_CANNOT_SELECT_QUALIFIED_ASSET")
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
    if lvl == 4:
        if not rec.get("bridge_ref"): e.append("CTFE_IR4_BRIDGE_MISSING")
        if not rec.get("math_guard_ref"): e.append("CTFE_IR4_MATH_GUARD_MISSING")
        if not rec.get("independent_review_ref"): e.append("CTFE_IR4_REVIEW_MISSING")
        if any(x not in rec for x in ("bridge_ref", "math_guard_ref", "independent_review_ref")) or any(rec.get(x) in (None, "") for x in ("bridge_ref","math_guard_ref","independent_review_ref")):
            if "CTFE_IR4_INSUFFICIENT_BRIDGE" not in e: e.append("CTFE_IR4_INSUFFICIENT_BRIDGE")
    return list(dict.fromkeys(e))

def validate_evidence_claim(rec: dict) -> list[str]:
    e: list[str] = []
    axes = rec.get("axes") or {}
    for key, allowed in AXES_VALUES.items():
        if axes.get(key) not in allowed:
            e.append("CLAIM_AXIS_INVALID:" + key)
    if axes.get("semantic_alignment") == "VERIFIED" and not rec.get("quote"):
        e.append("CLAIM_SEMANTIC_VERIFIED_NEEDS_QUOTE")
    if axes.get("challenge") not in AXES_VALUES["challenge"]:
        e.append("CLAIM_CHALLENGE_INVALID")
    if rec.get("maturity") == "SUPPORTED" and axes.get("provenance") == "MISSING":
        e.append("CLAIM_SUPPORTED_WITHOUT_PROVENANCE")
    return e

def validate_handoff(rec: dict) -> list[str]:
    e: list[str] = []
    if rec.get("ontology_version") != "GEN2_ONTOLOGY_V3":
        e.append("HANDOFF_ONTOLOGY_VERSION_REQUIRED")
    if rec.get("authority_granted") is not False:
        e.append("HANDOFF_AUTHORITY_GRANTED_FORBIDDEN")
    if not rec.get("mapped_types"):
        e.append("HANDOFF_MAPPED_TYPES_REQUIRED")
    if not isinstance(rec.get("ttl_seconds"), int) or isinstance(rec.get("ttl_seconds"), bool) or rec.get("ttl_seconds", 0) <= 0:
        e.append("HANDOFF_TTL_INVALID")
    if any(k in rec for k in ("grant_id", "lease_id", "grant", "lease")):
        e.append("HANDOFF_EMBEDDED_GRANT_FORBIDDEN")
    return e

def validate_effect_receipt(rec: dict) -> list[str]:
    e: list[str] = []
    st = rec.get("status")
    if st == "UNKNOWN":
        if rec.get("disposition") != "SAFE_HOLD": e.append("EFFECT_UNKNOWN_MUST_SAFE_HOLD")
        if not rec.get("reconcile_ref"): e.append("EFFECT_UNKNOWN_NEEDS_RECONCILE_REF")
    elif st == "APPLIED":
        if rec.get("disposition") != "ACCEPTED": e.append("EFFECT_APPLIED_MUST_ACCEPT")
        if not rec.get("readback_digest") or not rec.get("actual_outcome"): e.append("EFFECT_APPLIED_NEEDS_ACTUAL_READBACK")
    elif st == "NOT_APPLIED":
        if rec.get("retry_count", 0) > 1: e.append("EFFECT_RETRY_EXCEEDS_ONE")
    else:
        e.append("EFFECT_STATUS_INVALID")
    if rec.get("retry_count") not in (0, 1):
        e.append("EFFECT_RETRY_COUNT_INVALID")
    return e

def validate_work_packages(items: list[dict]) -> list[str]:
    e: list[str] = []
    ids = [x.get("wp_id") for x in items]
    if len(ids) != len(set(ids)): e.append("DAG_DUPLICATE_ID")
    known = set(ids)
    graph = {x.get("wp_id"): list(x.get("depends_on") or []) for x in items}
    for x in items:
        for dep in x.get("depends_on") or []:
            if dep not in known: e.append("DAG_UNKNOWN_DEP:" + str(dep))
        if not x.get("exit_criteria"): e.append("DAG_EXIT_CRITERIA_REQUIRED:" + str(x.get("wp_id")))
        if not x.get("rollback"): e.append("DAG_ROLLBACK_REQUIRED:" + str(x.get("wp_id")))
    color: dict[str, int] = {}
    def visit(n: str) -> bool:
        if color.get(n, 0) == 1: return False
        if color.get(n, 0) == 2: return True
        color[n] = 1
        for d in graph.get(n, []):
            if d in graph and not visit(d): return False
        color[n] = 2
        return True
    for n in graph:
        if not visit(n): e.append("DAG_CYCLE_DETECTED"); break
    return e

def validate_hierarchy(order: list[str]) -> list[str]:
    e: list[str] = []
    if order != HIERARCHY:
        e.append("HIERARCHY_ORDER_INVALID")
    if len(order) != len(set(order)):
        e.append("HIERARCHY_DUPLICATE")
    return e

def validate_maturity(obj: dict) -> list[str]:
    e: list[str] = []
    forbidden = {"formally_qualified": True, "production_release": True, "owner_ack": True, "host_attested": True, "j5": True}
    for k, v in forbidden.items():
        if obj.get(k) is v:
            e.append("MATURITY_OVERCLAIM:" + k)
    if obj.get("maturity") == "LOCAL_CANDIDATE_CLOSURE" and not obj.get("forbidden_claims"):
        e.append("MATURITY_FORBIDDEN_CLAIMS_REQUIRED")
    return e

def semantic_errors(obj: dict) -> list[str]:
    k = obj.get("kind")
    if k == "KafRecordEnvelope": return validate_kaf_record(obj)
    if k == "EngineeringNavigatorDecision": return validate_navigator(obj)
    if k == "CompileStageRecord": return validate_compile_record(obj)
    if k == "EvidenceClaim": return validate_evidence_claim(obj)
    if k == "HandoffEnvelope": return validate_handoff(obj)
    if k == "EffectReceipt": return validate_effect_receipt(obj)
    if k == "WorkPackage": return [] if not validate_work_packages([obj]) else validate_work_packages([obj])
    if k == "MaturityClaim": return validate_maturity(obj)
    return []

def validate_example(schema: dict, obj: dict) -> dict:
    kind = obj.get("kind")
    defs = schema.get("$defs", {})
    if kind not in defs:
        return {"ok": False, "errors": ["UNKNOWN_DEFINITION:" + str(kind)]}
    errs = validate_schema(defs[kind], schema, obj)
    errs += semantic_errors(obj)
    return {"ok": not errs, "errors": errs}
