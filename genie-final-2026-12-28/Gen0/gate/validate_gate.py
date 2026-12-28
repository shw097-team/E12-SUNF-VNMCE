#!/usr/bin/env python3
"""PROPOSED_GEN0_PAPER validator for the 4+1 overlay gate schema.

Stdlib-only. It performs:
  1. strict JSON Schema 2020-12 subset validation against
     ``four_plus_one_gate.schema.json``; and
  2. business-rule auditing for gate ordering, final-verdict semantics,
     automation grading, pre-registration, calibration, dev/holdout,
     cost funnel, G4 anchors/counter-evidence/philosophy-religion isolation,
     role separation, and typed fail codes.

Default mode runs every fixture listed in ``fixtures/MANIFEST.json`` and
writes ``VALIDATION-RESULTS.json``. Exit 0 means the *suite expectations*
matched; it does not mean any candidate passed the gate. Each individual
negative fixture must fail the audit and produce exactly its expected codes.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any


VALIDATOR_VERSION = "0.1.0"
PAPER_STATUS = "PROPOSED_GEN0_PAPER"

AUTO_LEVELS = {
    "G1": "DETERMINISTIC_AUTO_WITH_CHECKER_AUDIT",
    "G2": "DETERMINISTIC_AUTO_WITH_CHECKER_AUDIT",
    "G3": "SEMI_AUTOMATIC_STRUCTURAL_WITH_HETEROGENEOUS_JUDGE",
    "G4": "SEARCH_AND_ALIGNMENT_AUTO_JUDGMENT_SEMI_AUTO",
    "+1": "EXPERIMENT_AUTO_INDEPENDENT_ACCEPTANCE",
}

DECISION_MODES = {
    "G1": "DETERMINISTIC_PLUS_CHECKER_AUDIT",
    "G2": "DETERMINISTIC_PLUS_CHECKER_AUDIT",
    "G3": "SEMI_AUTOMATIC_STRUCTURAL_PLUS_HETEROGENEOUS_JUDGE",
    "G4": "SEARCH_AUTO_PLUS_SEMI_AUTO_JUDGMENT",
    "+1": "EXPERIMENT_AUTO_PLUS_INDEPENDENT_ACCEPTANCE",
}

MIN_SAMPLE_FLOORS = {
    "checker_audit_n": 20,
    "calibration_n": 74,
    "known_bad_n": 10,
    "holdout_n": 10,
    "cost_kill_anomaly_min_n": 20,
    "plus1_acceptance_n": 1,
}

MIN_RELEASE_LINES = {
    "checker_false_release_max": 0.05,
    "known_bad_missed_max": 0,
    "holdout_missed_max": 0,
    "unregistered_entry_max": 0,
    "g4_counter_receipt_rate_min": 1.0,
    "g4_no_anchor_downgrade_rate_min": 1.0,
}

G4_WINDOW_START = "2026-11-01"
G4_ALLOWED_DOMAINS = {
    "AI",
    "QUANTUM_PHYSICS",
    "MATHEMATICS",
    "FUNCTIONS",
    "ENGINEERING",
}
STRONG_SOURCE_GRADES = {
    "INDEPENDENT_MEASUREMENT_OR_PEER_REVIEW",
    "OFFICIAL_DOCUMENTATION",
}

WILSON_Z_95 = 1.959963984540054


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def as_dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and len(value) > 0


def approx_equal(a: Any, b: float, tol: float = 1e-6) -> bool:
    if isinstance(a, bool) or not isinstance(a, (int, float)):
        return False
    if not math.isfinite(float(a)) or not math.isfinite(float(b)):
        return False
    return abs(float(a) - float(b)) <= tol


def parse_iso_datetime(value: Any) -> dt.datetime | None:
    if not isinstance(value, str):
        return None
    try:
        text = value[:-1] + "+00:00" if value.endswith("Z") else value
        parsed = dt.datetime.fromisoformat(text)
        if parsed.tzinfo is None:
            return None
        return parsed.astimezone(dt.timezone.utc)
    except ValueError:
        return None


def parse_utc_date(value: Any) -> dt.date | None:
    if not isinstance(value, str):
        return None
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        return None


def wilson_upper(k: int, n: int, z: float = WILSON_Z_95) -> float:
    """Wilson score upper bound for a binomial proportion."""
    if n <= 0:
        return 1.0
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = p + z2 / (2.0 * n)
    half = z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)
    return max(0.0, min(1.0, (center + half) / denom))


def json_equal(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    return a == b


def child_path(path: str, key: str) -> str:
    if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", key):
        return f"{path}.{key}"
    return f"{path}[{json.dumps(key, ensure_ascii=False)}]"


# ---------------------------------------------------------------------------
# Minimal JSON Schema 2020-12 validator (stdlib only)
# ---------------------------------------------------------------------------


def json_type_matches(value: Any, type_name: str) -> bool:
    if type_name == "object":
        return isinstance(value, dict)
    if type_name == "array":
        return isinstance(value, list)
    if type_name == "string":
        return isinstance(value, str)
    if type_name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if type_name == "number":
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(float(value))
        )
    if type_name == "boolean":
        return isinstance(value, bool)
    if type_name == "null":
        return value is None
    return False


def resolve_local_ref(root_schema: dict[str, Any], ref: str) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"Unsupported non-local $ref: {ref}")
    node: Any = root_schema
    for raw_part in ref[2:].split("/"):
        part = raw_part.replace("~1", "/").replace("~0", "~")
        node = node[part]
    if not isinstance(node, dict):
        raise ValueError(f"$ref did not resolve to object: {ref}")
    return node


def make_schema_error(
    keyword: str,
    path: str,
    message: str,
    **params: Any,
) -> dict[str, Any]:
    return {
        "keyword": keyword,
        "path": path,
        "message": message,
        "params": params,
    }


def validate_json_schema(
    instance: Any,
    schema: Any,
    root_schema: dict[str, Any],
    path: str = "$",
) -> list[dict[str, Any]]:
    """Validate a JSON instance against the subset of draft 2020-12 used here."""
    if schema is True:
        return []
    if schema is False:
        return [make_schema_error("falseSchema", path, "Schema never allows a value")]
    if not isinstance(schema, dict):
        return [make_schema_error("schema", path, "Invalid subschema type")]

    errors: list[dict[str, Any]] = []

    if "$ref" in schema:
        target = resolve_local_ref(root_schema, schema["$ref"])
        errors.extend(validate_json_schema(instance, target, root_schema, path))

    if "type" in schema:
        declared = schema["type"]
        types = declared if isinstance(declared, list) else [declared]
        if not any(json_type_matches(instance, t) for t in types):
            errors.append(
                make_schema_error(
                    "type",
                    path,
                    f"Expected type {types!r}, got {type(instance).__name__}",
                    expected=types,
                    actual=type(instance).__name__,
                )
            )
            return errors

    if "const" in schema and not json_equal(instance, schema["const"]):
        errors.append(
            make_schema_error(
                "const",
                path,
                f"Expected constant {schema['const']!r}, got {instance!r}",
            )
        )

    if "enum" in schema:
        if not any(json_equal(instance, candidate) for candidate in schema["enum"]):
            errors.append(
                make_schema_error(
                    "enum",
                    path,
                    f"Value {instance!r} is not in allowed enum",
                )
            )

    if isinstance(instance, dict):
        required = as_list(schema.get("required"))
        for req in required:
            if req not in instance:
                errors.append(
                    make_schema_error(
                        "required",
                        path,
                        f"Missing required property {req!r}",
                        property=req,
                    )
                )

        properties = as_dict(schema.get("properties"))
        for prop, subschema in properties.items():
            if prop in instance:
                errors.extend(
                    validate_json_schema(
                        instance[prop],
                        subschema,
                        root_schema,
                        child_path(path, prop),
                    )
                )

        if "additionalProperties" in schema:
            additional = schema["additionalProperties"]
            for prop, value in instance.items():
                if prop in properties:
                    continue
                prop_path = child_path(path, prop)
                if additional is False:
                    errors.append(
                        make_schema_error(
                            "additionalProperties",
                            prop_path,
                            f"Additional property {prop!r} is not allowed",
                            property=prop,
                        )
                    )
                elif isinstance(additional, dict):
                    errors.extend(
                        validate_json_schema(
                            value, additional, root_schema, prop_path
                        )
                    )

        if "minProperties" in schema and len(instance) < schema["minProperties"]:
            errors.append(
                make_schema_error("minProperties", path, "Too few properties")
            )
        if "maxProperties" in schema and len(instance) > schema["maxProperties"]:
            errors.append(
                make_schema_error("maxProperties", path, "Too many properties")
            )

        if "dependentRequired" in schema:
            for prop, needed in as_dict(schema["dependentRequired"]).items():
                if prop in instance:
                    for req in as_list(needed):
                        if req not in instance:
                            errors.append(
                                make_schema_error(
                                    "dependentRequired",
                                    path,
                                    f"Property {prop!r} requires {req!r}",
                                    property=req,
                                )
                            )

    if isinstance(instance, list):
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(
                make_schema_error(
                    "minItems",
                    path,
                    f"Expected at least {schema['minItems']} items, got {len(instance)}",
                )
            )
        if "maxItems" in schema and len(instance) > schema["maxItems"]:
            errors.append(
                make_schema_error(
                    "maxItems",
                    path,
                    f"Expected at most {schema['maxItems']} items, got {len(instance)}",
                )
            )
        if schema.get("uniqueItems") is True:
            seen: list[Any] = []
            for item in instance:
                if any(json_equal(item, prior) for prior in seen):
                    errors.append(
                        make_schema_error(
                            "uniqueItems",
                            path,
                            "Array items must be unique",
                        )
                    )
                    break
                seen.append(item)

        prefix_items = as_list(schema.get("prefixItems"))
        for idx, subschema in enumerate(prefix_items):
            if idx < len(instance):
                errors.extend(
                    validate_json_schema(
                        instance[idx], subschema, root_schema, f"{path}[{idx}]"
                    )
                )

        items_schema = schema.get("items")
        if isinstance(items_schema, (dict, bool)):
            for idx, item in enumerate(instance):
                if idx < len(prefix_items) and "items" in schema:
                    # In 2020-12, ``items`` applies after ``prefixItems``.
                    if idx < len(prefix_items):
                        continue
                errors.extend(
                    validate_json_schema(
                        item, items_schema, root_schema, f"{path}[{idx}]"
                    )
                )

    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(
                make_schema_error(
                    "minLength",
                    path,
                    f"String shorter than minLength {schema['minLength']}",
                )
            )
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(
                make_schema_error(
                    "maxLength",
                    path,
                    f"String longer than maxLength {schema['maxLength']}",
                )
            )
        if "pattern" in schema:
            try:
                if re.search(schema["pattern"], instance) is None:
                    errors.append(
                        make_schema_error(
                            "pattern",
                            path,
                            f"String does not match pattern {schema['pattern']!r}",
                        )
                    )
            except re.error as exc:
                errors.append(
                    make_schema_error(
                        "pattern",
                        path,
                        f"Invalid schema pattern: {exc}",
                    )
                )

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(
                make_schema_error(
                    "minimum",
                    path,
                    f"Value {instance} is less than minimum {schema['minimum']}",
                )
            )
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(
                make_schema_error(
                    "maximum",
                    path,
                    f"Value {instance} is greater than maximum {schema['maximum']}",
                )
            )
        if "exclusiveMinimum" in schema and instance <= schema["exclusiveMinimum"]:
            errors.append(
                make_schema_error("exclusiveMinimum", path, "Value not above minimum")
            )
        if "exclusiveMaximum" in schema and instance >= schema["exclusiveMaximum"]:
            errors.append(
                make_schema_error("exclusiveMaximum", path, "Value not below maximum")
            )

    for subschema in as_list(schema.get("allOf")):
        errors.extend(validate_json_schema(instance, subschema, root_schema, path))

    if "anyOf" in schema:
        alternatives = as_list(schema["anyOf"])
        if alternatives and not any(
            not validate_json_schema(instance, alt, root_schema, path)
            for alt in alternatives
        ):
            errors.append(
                make_schema_error("anyOf", path, "Value matched no anyOf branch")
            )

    if "oneOf" in schema:
        alternatives = as_list(schema["oneOf"])
        matched = sum(
            1
            for alt in alternatives
            if not validate_json_schema(instance, alt, root_schema, path)
        )
        if matched != 1:
            errors.append(
                make_schema_error(
                    "oneOf",
                    path,
                    f"Value matched {matched} oneOf branches; expected exactly 1",
                )
            )

    if "not" in schema:
        if not validate_json_schema(instance, schema["not"], root_schema, path):
            errors.append(make_schema_error("not", path, "Value matched forbidden not schema"))

    if "if" in schema:
        branch = "then" if not validate_json_schema(
            instance, schema["if"], root_schema, path
        ) else "else"
        if branch in schema:
            errors.extend(
                validate_json_schema(instance, schema[branch], root_schema, path)
            )

    return errors


def classify_schema_error(error: dict[str, Any]) -> str:
    keyword = str(error.get("keyword", ""))
    path = str(error.get("path", "$"))
    if keyword == "additionalProperties":
        return "GATE_UNREGISTERED_FIELD"
    if path.startswith("$.candidate"):
        return "CANDIDATE_PREREQUISITE_MISSING"
    if path.startswith("$.automation_profile"):
        return "GATE_AUTOMATION_OVERCLAIM"
    if "automation_level" in path:
        return "GATE_AUTOMATION_OVERCLAIM"
    return "SCHEMA_VALIDATION_FAILED"


# ---------------------------------------------------------------------------
# Business-rule audit
# ---------------------------------------------------------------------------


class Audit:
    def __init__(self) -> None:
        self.violations: list[dict[str, Any]] = []

    def add(self, code: str, path: str, message: str) -> None:
        self.violations.append(
            {
                "code": code,
                "origin": "business",
                "path": path,
                "message": message,
            }
        )


def author_identity(doc: dict[str, Any]) -> tuple[str | None, str | None, str | None]:
    cand = as_dict(doc.get("candidate"))
    sig = as_dict(cand.get("checker_signature"))
    author_id = sig.get("author_id") if nonempty_str(sig.get("author_id")) else None
    author_family = (
        sig.get("author_model_family")
        if nonempty_str(sig.get("author_model_family"))
        else None
    )
    checker_id = sig.get("checker_id") if nonempty_str(sig.get("checker_id")) else None
    return author_id, author_family, checker_id


def check_candidate(
    doc: dict[str, Any],
    audit: Audit,
    calibration_id: str | None,
) -> None:
    cand = as_dict(doc.get("candidate"))
    if not cand:
        return

    source = as_dict(cand.get("source"))
    locator = as_dict(source.get("locator"))
    start = locator.get("start_line")
    end = locator.get("end_line")
    if (
        isinstance(start, int)
        and not isinstance(start, bool)
        and isinstance(end, int)
        and not isinstance(end, bool)
        and (start < 1 or end < start)
    ):
        audit.add(
            "CANDIDATE_PREREQUISITE_MISSING",
            "$.candidate.source.locator",
            "Source locator line range is invalid",
        )

    for conflict in as_list(cand.get("conflicts")):
        c = as_dict(conflict)
        if c.get("status") == "OPEN":
            audit.add(
                "G2_UNRESOLVED_CONFLICT",
                "$.candidate.conflicts",
                f"Open conflict {c.get('conflict_id')!r} remains",
            )

    version_chain = as_dict(cand.get("version_chain"))
    if version_chain:
        if version_chain.get("source_hash_immutable") is not True:
            audit.add(
                "CANDIDATE_SOURCE_MUTABLE",
                "$.candidate.version_chain.source_hash_immutable",
                "Candidate source hash is not declared immutable",
            )
        if version_chain.get("superseded_by") is not None:
            audit.add(
                "CANDIDATE_SUPERSEDED",
                "$.candidate.version_chain.superseded_by",
                "Candidate has been superseded and cannot be evaluated as current",
            )
        reentry_count = version_chain.get("reentry_count", 0)
        if isinstance(reentry_count, int) and reentry_count > 0:
            prior = as_list(version_chain.get("prior_failure_codes"))
            rca_ref = version_chain.get("rca_ref")
            if not prior or not nonempty_str(rca_ref):
                audit.add(
                    "REENTRY_RCA_REQUIRED",
                    "$.candidate.version_chain",
                    "Re-entry after failure requires prior failure code and RCA reference",
                )

    signature = cand.get("checker_signature")
    if isinstance(signature, dict):
        author_id = signature.get("author_id")
        author_family = signature.get("author_model_family")
        checker_id = signature.get("checker_id")
        checker_family = signature.get("checker_model_family")
        if (
            signature.get("role") != "INDEPENDENT_CHECKER"
            or not nonempty_str(author_id)
            or not nonempty_str(checker_id)
            or checker_id == author_id
            or not nonempty_str(author_family)
            or not nonempty_str(checker_family)
            or checker_family == author_family
            or signature.get("independent_from_author") is not True
            or signature.get("fresh_context") is not True
            or signature.get("different_model_family") is not True
        ):
            audit.add(
                "ROLE_SEPARATION_VIOLATION",
                "$.candidate.checker_signature",
                "Candidate checker must be independent, fresh-context, and different-family",
            )
        if (
            signature.get("calibrated") is not True
            or calibration_id is None
            or signature.get("calibration_id") != calibration_id
        ):
            audit.add(
                "GATE_UNCALIBRATED_CHECKER",
                "$.candidate.checker_signature",
                "Candidate checker signature is not covered by a valid calibration",
            )


def check_pre_registration(
    doc: dict[str, Any],
    audit: Audit,
) -> tuple[dict[str, int], dict[str, float]]:
    pre = as_dict(doc.get("pre_registration"))
    floors = {k: int(v) for k, v in MIN_SAMPLE_FLOORS.items()}
    releases = dict(MIN_RELEASE_LINES)

    if pre:
        if pre.get("frozen_before_candidate_evaluation") is not True:
            audit.add(
                "GATE_POST_HOC_TUNING",
                "$.pre_registration.frozen_before_candidate_evaluation",
                "Gate criteria were not frozen before candidate evaluation",
            )
        if as_list(pre.get("post_hoc_modifications")):
            audit.add(
                "GATE_POST_HOC_TUNING",
                "$.pre_registration.post_hoc_modifications",
                "Post-hoc gate modifications are forbidden on the active policy version",
            )
        registered_at = parse_iso_datetime(pre.get("registered_at"))
        entry_at = parse_iso_datetime(pre.get("candidate_entry_at"))
        if registered_at and entry_at and registered_at >= entry_at:
            audit.add(
                "GATE_POST_HOC_TUNING",
                "$.pre_registration.registered_at",
                "Gate policy was not registered before candidate entry",
            )

        declared_floors = as_dict(pre.get("sample_floors"))
        for key, minimum in MIN_SAMPLE_FLOORS.items():
            value = declared_floors.get(key)
            if isinstance(value, int) and not isinstance(value, bool) and value >= minimum:
                floors[key] = value
            else:
                audit.add(
                    "GATE_SAMPLE_FLOOR_NOT_MET",
                    f"$.pre_registration.sample_floors.{key}",
                    f"Pre-registered floor for {key} is below proposed minimum {minimum}",
                )

        declared_releases = as_dict(pre.get("release_lines"))
        checks = [
            (
                "checker_false_release_max",
                lambda v: isinstance(v, (int, float))
                and not isinstance(v, bool)
                and 0 <= float(v) <= MIN_RELEASE_LINES["checker_false_release_max"],
                "<= 0.05",
            ),
            (
                "known_bad_missed_max",
                lambda v: isinstance(v, int)
                and not isinstance(v, bool)
                and v <= 0,
                "== 0",
            ),
            (
                "holdout_missed_max",
                lambda v: isinstance(v, int)
                and not isinstance(v, bool)
                and v <= 0,
                "== 0",
            ),
            (
                "unregistered_entry_max",
                lambda v: isinstance(v, int)
                and not isinstance(v, bool)
                and v <= 0,
                "== 0",
            ),
            (
                "g4_counter_receipt_rate_min",
                lambda v: isinstance(v, (int, float))
                and not isinstance(v, bool)
                and float(v) >= 1.0,
                ">= 1.0",
            ),
            (
                "g4_no_anchor_downgrade_rate_min",
                lambda v: isinstance(v, (int, float))
                and not isinstance(v, bool)
                and float(v) >= 1.0,
                ">= 1.0",
            ),
        ]
        for key, predicate, requirement in checks:
            value = declared_releases.get(key)
            if predicate(value):
                if key == "checker_false_release_max":
                    releases[key] = float(value)
                elif key.endswith("_rate_min"):
                    releases[key] = float(value)
                else:
                    releases[key] = float(value)
            else:
                audit.add(
                    "GATE_WEAKENED_RELEASE_LINE",
                    f"$.pre_registration.release_lines.{key}",
                    f"Release line for {key} must be {requirement}",
                )

    return floors, releases


def check_automation(doc: dict[str, Any], audit: Audit) -> None:
    profile = as_dict(doc.get("automation_profile"))
    if not profile:
        return
    overclaim = (
        profile.get("overall_claim") != "PER_LAYER_GRADED_ONLY"
        or profile.get("end_to_end_unattended_verified") is not False
        or profile.get("full_autonomy_claimed") is not False
        or profile.get("no_overall_full_automation_claim") is not True
    )
    if overclaim:
        audit.add(
            "GATE_AUTOMATION_OVERCLAIM",
            "$.automation_profile",
            "Overall end-to-end full automation is not permitted; only per-layer grading is valid",
        )

    levels = as_dict(profile.get("levels"))
    for layer_name, expected in AUTO_LEVELS.items():
        entry = as_dict(levels.get(layer_name))
        if entry.get("level") != expected:
            audit.add(
                "GATE_AUTOMATION_OVERCLAIM",
                f"$.automation_profile.levels.{layer_name}.level",
                f"{layer_name} must be graded {expected}",
            )

    layers = as_dict(doc.get("layers"))
    for layer_name in ("G1", "G2", "G3", "G4"):
        layer = as_dict(layers.get(layer_name))
        if layer:
            if layer.get("automation_level") != AUTO_LEVELS[layer_name]:
                audit.add(
                    "GATE_AUTOMATION_OVERCLAIM",
                    f"$.layers.{layer_name}.automation_level",
                    f"{layer_name} automation level does not match the audited grading",
                )
            if layer.get("decision_mode") != DECISION_MODES[layer_name]:
                audit.add(
                    "GATE_AUTOMATION_OVERCLAIM",
                    f"$.layers.{layer_name}.decision_mode",
                    f"{layer_name} decision mode does not match the audited grading",
                )

    plus1 = as_dict(doc.get("plus1"))
    experiment = as_dict(plus1.get("experiment"))
    if experiment.get("automation_level") != AUTO_LEVELS["+1"]:
        audit.add(
            "GATE_AUTOMATION_OVERCLAIM",
            "$.plus1.experiment.automation_level",
            "+1 must be EXPERIMENT_AUTO_INDEPENDENT_ACCEPTANCE",
        )


def check_dev_holdout(
    doc: dict[str, Any],
    audit: Audit,
    floors: dict[str, int],
) -> None:
    dh = as_dict(doc.get("dev_holdout"))
    if not dh:
        return
    pre = as_dict(doc.get("pre_registration"))
    if dh.get("gate_version_under_test") != pre.get("policy_version"):
        audit.add(
            "GATE_VERSION_MISMATCH",
            "$.dev_holdout.gate_version_under_test",
            "Holdout validation version does not match the pre-registered gate version",
        )

    dev = as_dict(dh.get("dev_set"))
    known_bad = as_dict(dh.get("known_bad_set"))
    holdout = as_dict(dh.get("holdout_set"))

    dev_ids = {c for c in as_list(dev.get("case_ids")) if isinstance(c, str)}
    kb_ids = {c for c in as_list(known_bad.get("case_ids")) if isinstance(c, str)}
    hb_ids = {c for c in as_list(holdout.get("case_ids")) if isinstance(c, str)}

    if (dev_ids & hb_ids) or (kb_ids & hb_ids):
        audit.add(
            "GATE_HOLDOUT_CONTAMINATION",
            "$.dev_holdout.holdout_set",
            "Holdout cases overlap dev or known-bad sets",
        )
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.version_qualification.qualified",
            "Contaminated holdout invalidates the gate version",
        )

    if len(kb_ids) < floors["known_bad_n"]:
        audit.add(
            "GATE_SAMPLE_FLOOR_NOT_MET",
            "$.dev_holdout.known_bad_set",
            f"Known-bad set has {len(kb_ids)} cases; floor is {floors['known_bad_n']}",
        )
    if len(hb_ids) < floors["holdout_n"]:
        audit.add(
            "GATE_SAMPLE_FLOOR_NOT_MET",
            "$.dev_holdout.holdout_set",
            f"Holdout set has {len(hb_ids)} cases; floor is {floors['holdout_n']}",
        )

    if known_bad.get("total_count") != len(kb_ids):
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.known_bad_set.total_count",
            "Known-bad total_count does not match case_ids length",
        )
    if holdout.get("total_count") != len(hb_ids):
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.holdout_set.total_count",
            "Holdout total_count does not match case_ids length",
        )

    kb_missed = as_list(known_bad.get("missed_case_ids"))
    hb_missed = as_list(holdout.get("missed_case_ids"))
    if any(c not in kb_ids for c in kb_missed):
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.known_bad_set.missed_case_ids",
            "Known-bad missed_case_ids contains a case outside the set",
        )
    if any(c not in hb_ids for c in hb_missed):
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.holdout_set.missed_case_ids",
            "Holdout missed_case_ids contains a case outside the set",
        )

    if kb_missed:
        audit.add(
            "GATE_KNOWN_BAD_MISSED",
            "$.dev_holdout.known_bad_set.missed_case_ids",
            "Known-bad regression missed one or more must-block cases",
        )
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.version_qualification.qualified",
            "Known-bad miss makes the gate version unqualified",
        )
    if hb_missed:
        audit.add(
            "GATE_HOLDOUT_MISSED",
            "$.dev_holdout.holdout_set.missed_case_ids",
            "Holdout missed one or more must-block cases",
        )
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.version_qualification.qualified",
            "Holdout miss makes the gate version unqualified",
        )

    if (
        holdout.get("used_for_tuning") is not False
        or holdout.get("only_for_gate_version_validation") is not True
    ):
        audit.add(
            "GATE_HOLDOUT_TUNED",
            "$.dev_holdout.holdout_set",
            "Holdout must never be used for tuning and must only validate a gate version",
        )
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.version_qualification.qualified",
            "Holdout tuning invalidates the gate version",
        )

    if (
        known_bad.get("full_rerun_on_gate_version") is not True
        or holdout.get("full_rerun_on_gate_version") is not True
    ):
        audit.add(
            "GATE_KNOWN_BAD_NOT_RERUN",
            "$.dev_holdout",
            "Every gate version change requires a full known-bad and holdout rerun",
        )
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.version_qualification.qualified",
            "A gate version without full regression rerun is unqualified",
        )

    qualification = as_dict(dh.get("version_qualification"))
    if qualification.get("qualified") is not True:
        audit.add(
            "GATE_VERSION_UNQUALIFIED",
            "$.dev_holdout.version_qualification.qualified",
            "Version is not qualified",
        )


def check_calibration(
    doc: dict[str, Any],
    audit: Audit,
    floors: dict[str, int],
    releases: dict[str, float],
) -> tuple[bool, str | None]:
    cal = as_dict(doc.get("calibration"))
    if not cal:
        return False, None

    calibration_id = cal.get("calibration_id")
    calibration_id = calibration_id if nonempty_str(calibration_id) else None
    arithmetic_ok = True
    floor_ok = False
    ci_ok = False
    layers_ok = False
    time_ok = False

    n = cal.get("audited_n")
    k = cal.get("false_release_count")
    r = cal.get("false_reject_count")
    if (
        isinstance(n, int)
        and not isinstance(n, bool)
        and n > 0
        and isinstance(k, int)
        and not isinstance(k, bool)
        and 0 <= k <= n
        and isinstance(r, int)
        and not isinstance(r, bool)
        and 0 <= r <= n
    ):
        expected_rate = k / n
        expected_reject = r / n
        if not approx_equal(cal.get("false_release_rate"), expected_rate, 1e-6):
            arithmetic_ok = False
            audit.add(
                "GATE_CALIBRATION_ARITHMETIC_MISMATCH",
                "$.calibration.false_release_rate",
                "false_release_rate does not equal false_release_count / audited_n",
            )
        if not approx_equal(cal.get("false_reject_rate"), expected_reject, 1e-6):
            arithmetic_ok = False
            audit.add(
                "GATE_CALIBRATION_ARITHMETIC_MISMATCH",
                "$.calibration.false_reject_rate",
                "false_reject_rate does not equal false_reject_count / audited_n",
            )

        pre_floor = cal.get("pre_registered_sample_floor")
        floor_ok = (
            cal.get("sample_floor_met") is True
            and isinstance(pre_floor, int)
            and not isinstance(pre_floor, bool)
            and pre_floor >= floors["calibration_n"]
            and n >= pre_floor
            and n >= floors["calibration_n"]
        )
        if not floor_ok:
            audit.add(
                "GATE_SAMPLE_FLOOR_NOT_MET",
                "$.calibration.audited_n",
                "Calibration sample floor is not met or not pre-registered at the required floor",
            )

        expected_ci_upper = wilson_upper(k, n)
        ci_method_ok = cal.get("false_release_ci_method") == "WILSON_SCORE_95"
        stored_ci = cal.get("false_release_ci_upper")
        ci_matches = approx_equal(stored_ci, expected_ci_upper, 0.001)
        if not ci_method_ok or not ci_matches:
            arithmetic_ok = False
            audit.add(
                "GATE_CALIBRATION_CI_MISMATCH",
                "$.calibration.false_release_ci_upper",
                "Calibration CI must be WILSON_SCORE_95 and match the audited n/k",
            )

        target = cal.get("target_false_release_max")
        threshold = float(releases.get("checker_false_release_max", 0.05))
        if isinstance(target, (int, float)) and not isinstance(target, bool):
            threshold = min(threshold, float(target))
        else:
            ci_ok = False

        if isinstance(stored_ci, (int, float)) and not isinstance(stored_ci, bool):
            ci_ok = (
                expected_ci_upper <= threshold + 1e-12
                and float(stored_ci) <= threshold + 1e-12
                and expected_rate <= threshold + 1e-12
                and cal.get("ci_upper_within_release_line") is True
            )
        if not ci_ok:
            audit.add(
                "GATE_FALSE_RELEASE_CI_EXCEEDED",
                "$.calibration",
                "False-release rate or 95% Wilson upper bound exceeds the pre-registered line",
            )
        if (
            isinstance(target, (int, float))
            and not isinstance(target, bool)
            and target > MIN_RELEASE_LINES["checker_false_release_max"] + 1e-12
        ):
            audit.add(
                "GATE_WEAKENED_RELEASE_LINE",
                "$.calibration.target_false_release_max",
                "Calibration target weakens the <= 5% false-release line",
            )
    else:
        arithmetic_ok = False
        audit.add(
            "GATE_CALIBRATION_ARITHMETIC_MISMATCH",
            "$.calibration",
            "Calibration counts are missing or invalid",
        )

    required_layers = {"G1", "G2", "G3", "G4", "+1"}
    layers_ok = required_layers.issubset(set(as_list(cal.get("calibrated_layers"))))
    as_of = parse_iso_datetime(cal.get("as_of"))
    valid_until = parse_iso_datetime(cal.get("valid_until"))
    time_ok = bool(as_of and valid_until and as_of <= valid_until)
    if not time_ok:
        audit.add(
            "GATE_CALIBRATION_EXPIRED",
            "$.calibration.valid_until",
            "Calibration is expired or has invalid timestamps",
        )

    calibrated_flag = cal.get("calibrated") is True
    if not calibrated_flag:
        audit.add(
            "GATE_UNCALIBRATED_CHECKER",
            "$.calibration.calibrated",
            "Calibration record is not marked calibrated",
        )
    if not layers_ok:
        audit.add(
            "GATE_UNCALIBRATED_CHECKER",
            "$.calibration.calibrated_layers",
            "Calibration does not cover all four gates and +1",
        )

    effective_valid = (
        calibrated_flag and arithmetic_ok and floor_ok and ci_ok and layers_ok and time_ok
    )
    if calibrated_flag and not effective_valid:
        audit.add(
            "GATE_UNCALIBRATED_CHECKER",
            "$.calibration",
            "Calibration claims validity but its floor/CI/arithmetic/layers/time checks fail",
        )
    return effective_valid, calibration_id


def check_cost_funnel(
    doc: dict[str, Any],
    audit: Audit,
    floors: dict[str, int],
) -> None:
    cf = as_dict(doc.get("cost_funnel"))
    if not cf:
        return

    breakdown = as_dict(cf.get("layer_breakdown"))
    cost_sum = 0.0
    cost_ok = True
    for layer_name in ("G1", "G2", "G3", "G4", "+1"):
        item = as_dict(breakdown.get(layer_name))
        cost = item.get("cost_units")
        in_n = item.get("in")
        killed = item.get("killed")
        rate = item.get("kill_rate")
        if (
            isinstance(cost, (int, float))
            and not isinstance(cost, bool)
            and isinstance(in_n, int)
            and not isinstance(in_n, bool)
            and in_n > 0
            and isinstance(killed, int)
            and not isinstance(killed, bool)
            and 0 <= killed <= in_n
            and isinstance(rate, (int, float))
            and not isinstance(rate, bool)
        ):
            cost_sum += float(cost)
            expected_rate = killed / in_n
            if not approx_equal(rate, expected_rate, 1e-4):
                cost_ok = False
                audit.add(
                    "GATE_COST_ARITHMETIC_MISMATCH",
                    f"$.cost_funnel.layer_breakdown.{layer_name}.kill_rate",
                    "Kill rate does not equal killed / in",
                )
            if (
                in_n >= floors["cost_kill_anomaly_min_n"]
                and (killed == 0 or expected_rate >= 0.95)
                and not (
                    cf.get("anomaly_review_required") is True
                    and nonempty_str(cf.get("anomaly_review_ref"))
                )
            ):
                audit.add(
                    "GATE_COST_KILL_RATE_ANOMALY_UNREVIEWED",
                    f"$.cost_funnel.layer_breakdown.{layer_name}",
                    "Extreme long-run kill rate requires a documented criteria review",
                )
        else:
            cost_ok = False
            audit.add(
                "GATE_COST_ARITHMETIC_MISMATCH",
                f"$.cost_funnel.layer_breakdown.{layer_name}",
                "Layer cost/funnel fields are incomplete or invalid",
            )

    total = cf.get("total_cost_units")
    total_ok = isinstance(total, (int, float)) and not isinstance(total, bool)
    if total_ok and cost_ok and not approx_equal(total, cost_sum, 1e-4):
        cost_ok = False
        audit.add(
            "GATE_COST_ARITHMETIC_MISMATCH",
            "$.cost_funnel.total_cost_units",
            "total_cost_units does not equal the sum of layer costs",
        )

    quota = cf.get("track_2_quota_units")
    quota_ok = (
        isinstance(quota, (int, float))
        and not isinstance(quota, bool)
        and quota > 0
        and total_ok
    )
    if quota_ok:
        within = float(total) <= float(quota)
        if cf.get("within_track_2_quota") is not within:
            audit.add(
                "GATE_COST_QUOTA_FLAG_MISMATCH",
                "$.cost_funnel.within_track_2_quota",
                "within_track_2_quota disagrees with total_cost_units <= quota",
            )
        if not within:
            action = cf.get("over_limit_action")
            if not (
                cf.get("downgrade_triggered") is True
                and cf.get("downgrade_applied") is True
                and action == "DOWNGRADE_TO_CORE_BOOKS_FIRST_LONG_TAIL_QUEUE"
            ):
                audit.add(
                    "GATE_COST_OVERFLOW",
                    "$.cost_funnel",
                    "Track-2 quota exceeded without automatic core-first downgrade",
                )


def check_layer_common(
    doc: dict[str, Any],
    layer_name: str,
    layer: dict[str, Any],
    audit: Audit,
    floors: dict[str, int],
    calibration_id: str | None,
    calibration_valid: bool,
) -> None:
    if not layer:
        return
    author_id, author_family, _ = author_identity(doc)
    checker = as_dict(layer.get("checker"))
    checker_id = checker.get("checker_id")
    checker_family = checker.get("model_family")
    checker_intrinsic_ok = (
        checker.get("role") == "INDEPENDENT_CHECKER"
        and nonempty_str(checker_id)
        and nonempty_str(checker_family)
        and checker.get("independent_from_author") is True
        and checker.get("fresh_context") is True
        and checker.get("different_model_family") is True
    )
    author_comparison_ok = (
        (author_id is None or checker_id != author_id)
        and (
            author_family is None
            or (nonempty_str(author_family) and checker_family != author_family)
        )
    )
    independent = checker_intrinsic_ok and author_comparison_ok
    if not independent:
        audit.add(
            "ROLE_SEPARATION_VIOLATION",
            f"$.layers.{layer_name}.checker",
            "Layer checker is not independent, fresh-context, or different-family",
        )

    if (
        checker.get("calibrated") is not True
        or calibration_id is None
        or checker.get("calibration_id") != calibration_id
        or not calibration_valid
    ):
        audit.add(
            "GATE_UNCALIBRATED_CHECKER",
            f"$.layers.{layer_name}.checker",
            "Layer checker is not covered by a valid calibration",
        )

    sample = as_dict(checker.get("audit_sample"))
    sample_n = sample.get("n")
    population_n = sample.get("population_n")
    if not (
        isinstance(sample_n, int)
        and not isinstance(sample_n, bool)
        and isinstance(population_n, int)
        and not isinstance(population_n, bool)
        and sample_n >= floors["checker_audit_n"]
        and population_n >= sample_n
    ):
        audit.add(
            "GATE_SAMPLE_FLOOR_NOT_MET",
            f"$.layers.{layer_name}.checker.audit_sample",
            "Checker audit sample floor is not met or denominator is inconsistent",
        )

    if layer.get("status") == "UNKNOWN":
        audit.add(
            f"{layer_name}_UNKNOWN",
            f"$.layers.{layer_name}.status",
            f"{layer_name} is UNKNOWN and cannot authorize promotion",
        )


def check_g1_checks(
    layer: dict[str, Any],
    audit: Audit,
) -> None:
    checks = as_dict(layer.get("checks"))
    mapping = [
        ("all_units_registered", "G1_MISSING_EVIDENCE"),
        ("no_orphan_claims", "G1_ORPHAN"),
        ("no_internal_conflicts", "G1_CONFLICT"),
        ("closed_loop_complete", "G1_NO_CLOSURE"),
        ("evidence_complete", "G1_MISSING_EVIDENCE"),
        ("emptiness_check_passed", "G1_EMPTY_MECHANISM"),
        ("known_bad_regression_passed", "GATE_KNOWN_BAD_MISSED"),
    ]
    for key, code in mapping:
        if checks.get(key) is not True:
            audit.add(
                code,
                f"$.layers.G1.checks.{key}",
                f"G1 check {key} is not true",
            )
    cov = as_dict(layer.get("coverage"))
    denominator = cov.get("denominator")
    processed = cov.get("processed")
    unresolved = cov.get("unresolved")
    rate = cov.get("coverage_rate")
    coverage_ok = (
        isinstance(denominator, int)
        and not isinstance(denominator, bool)
        and denominator > 0
        and isinstance(processed, int)
        and not isinstance(processed, bool)
        and isinstance(unresolved, int)
        and not isinstance(unresolved, bool)
        and processed == denominator
        and unresolved == 0
        and approx_equal(rate, 1.0, 1e-6)
    )
    if not coverage_ok:
        audit.add(
            "G1_COVERAGE_GAP",
            "$.layers.G1.coverage",
            "G1 coverage is incomplete or inconsistent",
        )


def check_g2_checks(
    layer: dict[str, Any],
    audit: Audit,
) -> None:
    checks = as_dict(layer.get("checks"))
    mapping = [
        ("all_cross_refs_resolved", "G2_DANGLING_REF"),
        ("unique_terminology", "G2_DUPLICATE_CONFLICT"),
        ("duplicate_definitions_deconflicted", "G2_DUPLICATE_CONFLICT"),
        ("conflicts_resolved", "G2_UNRESOLVED_CONFLICT"),
        ("alias_references_blocked", "G2_ALIAS_REFERENCE"),
        ("regression_conflict_pairs_passed", "G2_UNRESOLVED_CONFLICT"),
        ("coverage_complete", "G2_COVERAGE_GAP"),
        ("bad_example_regression_passed", "GATE_KNOWN_BAD_MISSED"),
    ]
    for key, code in mapping:
        if checks.get(key) is not True:
            audit.add(
                code,
                f"$.layers.G2.checks.{key}",
                f"G2 check {key} is not true",
            )
    cov = as_dict(layer.get("coverage"))
    denominator = cov.get("denominator")
    processed = cov.get("processed")
    unresolved = cov.get("unresolved")
    rate = cov.get("coverage_rate")
    coverage_ok = (
        isinstance(denominator, int)
        and not isinstance(denominator, bool)
        and denominator > 0
        and isinstance(processed, int)
        and not isinstance(processed, bool)
        and isinstance(unresolved, int)
        and not isinstance(unresolved, bool)
        and processed == denominator
        and unresolved == 0
        and approx_equal(rate, 1.0, 1e-6)
    )
    if not coverage_ok:
        audit.add(
            "G2_COVERAGE_GAP",
            "$.layers.G2.coverage",
            "G2 cross-book coverage is incomplete or inconsistent",
        )


def check_g3_checks(
    layer: dict[str, Any],
    audit: Audit,
) -> None:
    checks = as_dict(layer.get("checks"))
    mapping = [
        ("hmgf_contract_mapped", "G3_UNMAPPED_OBLIGATION"),
        ("delegation_decay_aligned", "G3_UNMAPPED_OBLIGATION"),
        ("permit_interception_aligned", "G3_UNMAPPED_OBLIGATION"),
        ("effect_reconciliation_aligned", "G3_UNMAPPED_OBLIGATION"),
        ("evolution_eligibility_aligned", "G3_UNMAPPED_OBLIGATION"),
        ("semantic_drift_zero", "G3_SEMANTIC_DRIFT"),
        ("hmgf_conflicts_zero", "G3_HMGF_CONFLICT"),
        ("no_second_authority_root", "G3_SECOND_AUTHORITY_ROOT"),
        ("no_bypass_path", "G3_BYPASS_PATH"),
        ("unmapped_obligations_zero", "G3_UNMAPPED_OBLIGATION"),
        ("unsupported_claims_zero", "G3_UNSUPPORTED_CLAIM"),
        ("bad_example_regression_passed", "GATE_KNOWN_BAD_MISSED"),
    ]
    for key, code in mapping:
        if checks.get(key) is not True:
            audit.add(
                code,
                f"$.layers.G3.checks.{key}",
                f"G3 check {key} is not true",
            )
    cov = as_dict(layer.get("coverage"))
    total = cov.get("mechanisms_total")
    mapped = cov.get("mechanisms_mapped")
    if not (
        isinstance(total, int)
        and not isinstance(total, bool)
        and total > 0
        and isinstance(mapped, int)
        and not isinstance(mapped, bool)
        and mapped == total
    ):
        audit.add(
            "G3_UNMAPPED_OBLIGATION",
            "$.layers.G3.coverage",
            "Not all HMGF mechanisms are mapped",
        )


def check_g4_layer(
    doc: dict[str, Any],
    layer: dict[str, Any],
    audit: Audit,
) -> None:
    checks = as_dict(layer.get("checks"))
    mapping = [
        ("window_enforced", "G4_OUT_OF_WINDOW_SOURCE"),
        ("queries_preregistered", "G4_CHERRY_PICKING"),
        ("challenge_search_complete", "G4_COUNTER_SEARCH_MISSING"),
        ("counter_search_complete", "G4_COUNTER_SEARCH_MISSING"),
        ("all_mechanisms_accounted", "G4_MECHANISM_UNACCOUNTED"),
        ("source_grades_valid", "G4_GRADE_INSUFFICIENT"),
        ("no_vendor_only_support", "G4_GRADE_INSUFFICIENT"),
        ("no_philosophy_as_engineering_evidence", "G4_PHILO_RELIGION_MISUSED"),
        ("no_anchor_downgrades_complete", "G4_NO_ANCHOR_DOWNGRADE"),
        ("cherry_pick_guard_passed", "G4_CHERRY_PICKING"),
        ("bad_example_regression_passed", "GATE_KNOWN_BAD_MISSED"),
    ]
    for key, code in mapping:
        if checks.get(key) is not True:
            audit.add(
                code,
                f"$.layers.G4.checks.{key}",
                f"G4 check {key} is not true",
            )

    scope = as_dict(layer.get("search_scope"))
    window_start_text = scope.get("window_start")
    window_end_text = scope.get("window_end")
    window_start = parse_utc_date(window_start_text)
    window_end = parse_utc_date(window_end_text)
    if window_start_text != G4_WINDOW_START:
        audit.add(
            "G4_OUT_OF_WINDOW_SOURCE",
            "$.layers.G4.search_scope.window_start",
            "G4 external window must start at 2026-11-01",
        )

    registration = as_dict(layer.get("search_registration"))
    if (
        registration.get("registered_before_search") is not True
        or registration.get("window_frozen") is not True
    ):
        audit.add(
            "G4_CHERRY_PICKING",
            "$.layers.G4.search_registration",
            "Search window and queries must be pre-registered and frozen before searching",
        )

    queries = [as_dict(q) for q in as_list(registration.get("queries"))]
    query_purpose = {
        q.get("query_id"): q.get("purpose")
        for q in queries
        if nonempty_str(q.get("query_id"))
    }
    purposes_present = {
        q.get("purpose") for q in queries if isinstance(q.get("purpose"), str)
    }
    if "SUPPORT" not in purposes_present:
        audit.add(
            "G4_CHERRY_PICKING",
            "$.layers.G4.search_registration.queries",
            "No pre-registered SUPPORT query",
        )
    for required_purpose in ("CHALLENGE", "COUNTER_EVIDENCE"):
        if required_purpose not in purposes_present:
            audit.add(
                "G4_COUNTER_SEARCH_MISSING",
                "$.layers.G4.search_registration.queries",
                f"No pre-registered {required_purpose} query",
            )

    receipts = [as_dict(r) for r in as_list(layer.get("search_receipts"))]
    executed_by_query: dict[str, list[bool]] = {}
    for receipt in receipts:
        qid = receipt.get("query_id")
        if isinstance(qid, str):
            executed_by_query.setdefault(qid, []).append(
                receipt.get("executed") is True
            )
    for qid, purpose in query_purpose.items():
        if purpose in ("CHALLENGE", "COUNTER_EVIDENCE"):
            if not any(executed_by_query.get(qid, [])):
                audit.add(
                    "G4_COUNTER_SEARCH_MISSING",
                    "$.layers.G4.search_receipts",
                    f"Missing executed receipt for {purpose} query {qid!r}",
                )
        elif purpose == "SUPPORT" and not any(executed_by_query.get(qid, [])):
            audit.add(
                "G4_CHERRY_PICKING",
                "$.layers.G4.search_receipts",
                f"Missing executed receipt for SUPPORT query {qid!r}",
            )

    philo_records = [
        as_dict(p) for p in as_list(layer.get("philosophy_religion_register"))
    ]
    philo_map: dict[str, dict[str, Any]] = {}
    for record in philo_records:
        sid = record.get("source_id")
        if isinstance(sid, str):
            philo_map[sid] = record
        if (
            record.get("usage") != "SEMANTIC_PROVENANCE_ONLY"
            or not approx_equal(record.get("engineering_weight"), 0.0, 1e-12)
            or record.get("engineering_support") is not False
            or record.get("engineering_counterevidence") is not False
        ):
            audit.add(
                "G4_PHILO_RELIGION_MISUSED",
                "$.layers.G4.philosophy_religion_register",
                "Philosophy/religion records are semantic provenance only and carry zero engineering weight",
            )

    sources = [as_dict(s) for s in as_list(layer.get("sources"))]
    source_map: dict[str, dict[str, Any]] = {}
    for source in sources:
        sid = source.get("source_id")
        if isinstance(sid, str):
            source_map[sid] = source
        published = parse_utc_date(source.get("published_at"))
        if (
            not published
            or not window_start
            or not window_end
            or published < window_start
            or published > window_end
        ):
            audit.add(
                "G4_OUT_OF_WINDOW_SOURCE",
                "$.layers.G4.sources",
                f"Source {sid!r} is outside the registered 2026-11-01+ window",
            )
        if source.get("domain") not in G4_ALLOWED_DOMAINS:
            audit.add(
                "G4_OUT_OF_SCOPE_DOMAIN",
                "$.layers.G4.sources",
                f"Source {sid!r} is outside the engineering/quantum-physics domain scope",
            )

    mechanisms = [as_dict(m) for m in as_list(layer.get("mechanisms"))]
    candidate = as_dict(doc.get("candidate"))
    no_anchor_decl = as_dict(candidate.get("known_no_anchor_declaration"))
    declared_present = no_anchor_decl.get("present") is True
    decl_map: dict[str, dict[str, Any]] = {}
    for decl in as_list(no_anchor_decl.get("declarations")):
        d = as_dict(decl)
        key = d.get("claim_or_mechanism_id")
        if isinstance(key, str):
            decl_map[key] = d

    for mechanism in mechanisms:
        mid = mechanism.get("mechanism_id")
        supports = [x for x in as_list(mechanism.get("support_source_ids")) if isinstance(x, str)]
        counters = [x for x in as_list(mechanism.get("counter_source_ids")) if isinstance(x, str)]

        if any(sid in philo_map for sid in supports + counters):
            audit.add(
                "G4_PHILO_RELIGION_MISUSED",
                f"$.layers.G4.mechanisms[{mid!r}]",
                "Philosophy/religion source is cited as engineering support or counter-evidence",
            )

        dangling = [
            sid for sid in supports + counters if sid not in source_map and sid not in philo_map
        ]
        if dangling:
            audit.add(
                "G4_DANGLING_SOURCE",
                f"$.layers.G4.mechanisms[{mid!r}]",
                f"Mechanism cites missing source IDs: {dangling!r}",
            )

        valid_support: list[str] = []
        weak_support: list[str] = []
        for sid in supports:
            if sid in philo_map:
                continue
            source = source_map.get(sid)
            if not source:
                continue
            published = parse_utc_date(source.get("published_at"))
            in_window = bool(
                published
                and window_start
                and window_end
                and window_start <= published <= window_end
            )
            in_domain = source.get("domain") in G4_ALLOWED_DOMAINS
            if not in_window:
                audit.add(
                    "G4_OUT_OF_WINDOW_SOURCE",
                    f"$.layers.G4.mechanisms[{mid!r}]",
                    f"Cited source {sid!r} is outside the registered window",
                )
                weak_support.append(sid)
                continue
            if not in_domain:
                audit.add(
                    "G4_OUT_OF_SCOPE_DOMAIN",
                    f"$.layers.G4.mechanisms[{mid!r}]",
                    f"Cited source {sid!r} is outside the engineering scope",
                )
                weak_support.append(sid)
                continue
            is_strong = (
                source.get("source_grade") in STRONG_SOURCE_GRADES
                and source.get("independent") is True
                and source.get("vendor_self_report") is False
            )
            if is_strong:
                valid_support.append(sid)
            else:
                weak_support.append(sid)

        for sid in counters:
            if sid in philo_map:
                continue
            source = source_map.get(sid)
            if not source:
                continue
            published = parse_utc_date(source.get("published_at"))
            if not (
                published
                and window_start
                and window_end
                and window_start <= published <= window_end
            ):
                audit.add(
                    "G4_OUT_OF_WINDOW_SOURCE",
                    f"$.layers.G4.mechanisms[{mid!r}]",
                    f"Counter-evidence source {sid!r} is outside the registered window",
                )

        if counters and mechanism.get("counter_disposition") in (None, "", "NONE"):
            audit.add(
                "G4_COUNTER_EVIDENCE_UNPROCESSED",
                f"$.layers.G4.mechanisms[{mid!r}]",
                "Counter-evidence is listed but not disposed of",
            )

        if not valid_support:
            if weak_support:
                audit.add(
                    "G4_GRADE_INSUFFICIENT",
                    f"$.layers.G4.mechanisms[{mid!r}]",
                    "Mechanism has no acceptable independent engineering source; vendor/community-only is insufficient",
                )
            mechanism_downgrade = as_dict(mechanism.get("downgrade"))
            declared = decl_map.get(str(mid))
            mech_ok = (
                mechanism_downgrade.get("required") is True
                and mechanism_downgrade.get("applied") is True
                and isinstance(mechanism_downgrade.get("steps"), int)
                and not isinstance(mechanism_downgrade.get("steps"), bool)
                and mechanism_downgrade.get("steps") >= 1
            )
            decl_ok = (
                declared_present
                and declared is not None
                and declared.get("downgrade_applied") is True
                and isinstance(declared.get("downgrade_steps"), int)
                and not isinstance(declared.get("downgrade_steps"), bool)
                and declared.get("downgrade_steps") >= 1
            )
            if not (mech_ok and decl_ok):
                audit.add(
                    "G4_NO_ANCHOR_DOWNGRADE",
                    f"$.layers.G4.mechanisms[{mid!r}]",
                    "No external anchor requires a declared downgrade before PASS",
                )

    cov = as_dict(layer.get("coverage"))
    total = cov.get("mechanisms_total")
    accounted = cov.get("mechanisms_anchored_or_declared")
    required_counter = cov.get("counter_queries_required")
    present_counter = cov.get("counter_receipts_present")
    if not (
        isinstance(total, int)
        and not isinstance(total, bool)
        and total == len(mechanisms)
        and isinstance(accounted, int)
        and not isinstance(accounted, bool)
        and accounted == total
    ):
        audit.add(
            "G4_MECHANISM_UNACCOUNTED",
            "$.layers.G4.coverage",
            "Not every G4 mechanism is accounted for as anchored or downgraded",
        )
    if (
        not isinstance(required_counter, int)
        or isinstance(required_counter, bool)
        or not isinstance(present_counter, int)
        or isinstance(present_counter, bool)
        or present_counter < required_counter
    ):
        audit.add(
            "G4_COUNTER_SEARCH_MISSING",
            "$.layers.G4.coverage",
            "Counter-evidence receipt coverage is incomplete",
        )


def check_plus1(
    doc: dict[str, Any],
    audit: Audit,
    floors: dict[str, int],
    calibration_id: str | None,
    calibration_valid: bool,
) -> bool:
    """Return declared_four_gates_all_pass for verdict checks."""
    layers = as_dict(doc.get("layers"))
    statuses = {
        name: as_dict(layers.get(name)).get("status") for name in ("G1", "G2", "G3", "G4")
    }
    four_ok = all(statuses[name] == "PASS" for name in statuses)
    plus1 = as_dict(doc.get("plus1"))
    eligibility = as_dict(plus1.get("eligibility"))

    eligibility_matches = (
        eligibility.get("G1") == statuses["G1"]
        and eligibility.get("G2") == statuses["G2"]
        and eligibility.get("G3") == statuses["G3"]
        and eligibility.get("G4") == statuses["G4"]
        and eligibility.get("four_gates_all_pass") is four_ok
        and eligibility.get("eligible") is four_ok
    )
    if not eligibility_matches:
        audit.add(
            "PLUS1_ELIGIBILITY_INCONSISTENT",
            "$.plus1.eligibility",
            "Eligibility flags disagree with G1-G4 statuses",
        )

    status = plus1.get("status")
    experiment = as_dict(plus1.get("experiment"))
    acceptance = as_dict(plus1.get("independent_acceptance"))
    rca = as_dict(plus1.get("rca"))
    executed = experiment.get("executed") is True

    if status in ("PASS", "FAIL") or executed:
        if not four_ok:
            if any(s == "UNKNOWN" for s in statuses.values()):
                audit.add(
                    "UNKNOWN_BLOCKS_PLUS1",
                    "$.plus1",
                    "+1 cannot run while any of G1-G4 is UNKNOWN",
                )
            else:
                audit.add(
                    "FOUR_GATES_NOT_ALL_PASS",
                    "$.plus1",
                    "+1 cannot run unless G1-G4 are all PASS",
                )

    if status == "NOT_RUN":
        if four_ok:
            audit.add(
                "PLUS1_NOT_RUN",
                "$.plus1.status",
                "G1-G4 all PASS but the mandatory +1 experiment/acceptance has not run",
            )
    elif status == "BLOCKED_BY_FOUR_GATES":
        if four_ok:
            audit.add(
                "PLUS1_NOT_RUN",
                "$.plus1.status",
                "+1 is marked blocked even though all four gates passed",
            )
    elif status == "UNKNOWN":
        audit.add(
            "PLUS1_UNKNOWN",
            "$.plus1.status",
            "+1 is UNKNOWN and cannot be treated as final PASS",
        )
    elif status == "FAIL":
        attribution = rca.get("failure_attribution")
        rca_ok = (
            rca.get("required") is True
            and rca.get("performed") is True
            and attribution
            in ("DECODING_BASIS", "IMPLEMENTATION", "EXTERNAL_ANCHOR_FAILURE")
            and nonempty_str(rca.get("root_cause"))
            and nonempty_str(rca.get("repair_plan_ref"))
            and nonempty_str(rca.get("calibration_feedback_ref"))
            and nonempty_str(rca.get("known_bad_entry_ref"))
            and rca.get("full_rerun_required") is True
        )
        if not executed:
            audit.add(
                "PLUS1_UNVERIFIED_CLAIM",
                "$.plus1.experiment.executed",
                "+1 FAIL must be backed by an executed experiment",
            )
        if not rca_ok:
            audit.add(
                "PLUS1_FAILED_RCA",
                "$.plus1.rca",
                "+1 FAIL requires attribution, RCA, repair, calibration feedback, and full-rerun flag",
            )
        else:
            audit.add(
                "PLUS1_NOT_PASSED",
                "$.plus1.status",
                "+1 did not pass; candidate cannot be promoted even with complete RCA",
            )
    elif status == "PASS":
        if (
            not executed
            or experiment.get("result") != "PASS"
            or experiment.get("falsification_condition_met") is not False
        ):
            audit.add(
                "PLUS1_UNVERIFIED_CLAIM",
                "$.plus1.experiment",
                "+1 PASS requires executed A experiment with PASS and no falsification",
            )
        if acceptance.get("decision") != "PASS":
            audit.add(
                "PLUS1_UNVERIFIED_CLAIM",
                "$.plus1.independent_acceptance.decision",
                "+1 PASS requires independent acceptance decision PASS",
            )

        author_id, author_family, checker_id = author_identity(doc)
        acceptor_id = acceptance.get("acceptor_id")
        acceptor_family = acceptance.get("acceptor_model_family")
        if (
            acceptor_id == author_id
            or acceptance.get("independent_from_maker") is not True
        ):
            audit.add(
                "PLUS1_SELF_ACCEPT",
                "$.plus1.independent_acceptance",
                "Maker/author cannot be the independent +1 acceptor",
            )
        elif (
            acceptance.get("different_model_family") is not True
            or (nonempty_str(author_family) and acceptor_family == author_family)
            or acceptance.get("fresh_context") is not True
        ):
            audit.add(
                "ROLE_SEPARATION_VIOLATION",
                "$.plus1.independent_acceptance",
                "+1 acceptor must use a fresh context and different model family",
            )

        if (
            not nonempty_str(acceptor_id)
            or acceptance.get("independent_from_checker") is not True
            or (nonempty_str(checker_id) and acceptor_id == checker_id)
        ):
            audit.add(
                "ROLE_SEPARATION_VIOLATION",
                "$.plus1.independent_acceptance.independent_from_checker",
                "+1 acceptor must be independent from the checker",
            )

        if (
            acceptance.get("calibrated") is not True
            or calibration_id is None
            or acceptance.get("calibration_id") != calibration_id
            or not calibration_valid
        ):
            audit.add(
                "GATE_UNCALIBRATED_CHECKER",
                "$.plus1.independent_acceptance",
                "+1 independent acceptor is not covered by a valid calibration",
            )

        sample_n = acceptance.get("sample_n")
        if not (
            isinstance(sample_n, int)
            and not isinstance(sample_n, bool)
            and sample_n >= floors["plus1_acceptance_n"]
        ):
            audit.add(
                "GATE_SAMPLE_FLOOR_NOT_MET",
                "$.plus1.independent_acceptance.sample_n",
                "+1 acceptance sample floor is not met",
            )

    return four_ok


def check_verdict(
    doc: dict[str, Any],
    audit: Audit,
    four_ok: bool,
) -> None:
    verdict = as_dict(doc.get("verdict"))
    decision = verdict.get("decision")
    is_final = verdict.get("is_final")
    plus1 = as_dict(doc.get("plus1"))
    status = plus1.get("status")
    experiment = as_dict(plus1.get("experiment"))
    acceptance = as_dict(plus1.get("independent_acceptance"))

    plus1_pass_complete = (
        status == "PASS"
        and experiment.get("executed") is True
        and experiment.get("result") == "PASS"
        and experiment.get("falsification_condition_met") is False
        and acceptance.get("decision") == "PASS"
    )

    if decision == "FINAL_PASS":
        if not (four_ok and plus1_pass_complete):
            audit.add(
                "FOUR_OF_FOUR_NOT_FINAL_PASS",
                "$.verdict.decision",
                "FINAL_PASS requires G1-G4 PASS plus an executed +1 PASS and independent acceptance",
            )
        if is_final is not True:
            audit.add(
                "VERDICT_INCONSISTENT",
                "$.verdict.is_final",
                "FINAL_PASS must set is_final=true",
            )
    elif decision == "FINAL_FAIL":
        if is_final is not True:
            audit.add(
                "VERDICT_INCONSISTENT",
                "$.verdict.is_final",
                "FINAL_FAIL must set is_final=true",
            )
    elif decision in ("NOT_FINAL", "UNKNOWN"):
        if is_final is True:
            audit.add(
                "VERDICT_INCONSISTENT",
                "$.verdict.is_final",
                f"{decision} cannot claim is_final=true",
            )


def run_business_audit(doc: dict[str, Any]) -> Audit:
    audit = Audit()
    floors, releases = check_pre_registration(doc, audit)
    calibration_valid, calibration_id = check_calibration(
        doc, audit, floors, releases
    )
    check_candidate(doc, audit, calibration_id)
    check_automation(doc, audit)
    check_dev_holdout(doc, audit, floors)
    check_cost_funnel(doc, audit, floors)

    layers = as_dict(doc.get("layers"))
    for layer_name in ("G1", "G2", "G3", "G4"):
        layer = as_dict(layers.get(layer_name))
        check_layer_common(
            doc,
            layer_name,
            layer,
            audit,
            floors,
            calibration_id,
            calibration_valid,
        )
        if layer_name == "G1":
            check_g1_checks(layer, audit)
        elif layer_name == "G2":
            check_g2_checks(layer, audit)
        elif layer_name == "G3":
            check_g3_checks(layer, audit)
        elif layer_name == "G4":
            check_g4_layer(doc, layer, audit)

    four_ok = check_plus1(
        doc, audit, floors, calibration_id, calibration_valid
    )
    check_verdict(doc, audit, four_ok)
    return audit


# ---------------------------------------------------------------------------
# Audit orchestration and suite execution
# ---------------------------------------------------------------------------


def audit_instance(
    doc: Any,
    schema: dict[str, Any],
) -> dict[str, Any]:
    schema_errors = validate_json_schema(doc, schema, schema)
    schema_details = []
    for error in schema_errors:
        schema_details.append(
            {
                "code": classify_schema_error(error),
                "origin": "schema",
                "keyword": error.get("keyword"),
                "path": error.get("path"),
                "message": error.get("message"),
            }
        )

    business = Audit()
    if isinstance(doc, dict):
        try:
            business = run_business_audit(doc)
        except Exception as exc:  # fail closed, never hide a validator crash
            business.add(
                "VALIDATOR_INTERNAL_ERROR",
                "$",
                f"Business audit raised {type(exc).__name__}: {exc}",
            )
    else:
        business.add(
            "SCHEMA_VALIDATION_FAILED",
            "$",
            "Fixture root must be a JSON object",
        )

    details = schema_details + business.violations
    codes = sorted({d["code"] for d in details if isinstance(d.get("code"), str)})
    return {
        "schema_errors": schema_errors,
        "details": details,
        "fail_codes": codes,
        "audit_passed": len(details) == 0,
    }


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def relative_display(path: Path, base: Path) -> str:
    try:
        return str(path.resolve().relative_to(base.resolve())).replace("\\", "/")
    except ValueError:
        return str(path)


def run_suite(
    schema_path: Path,
    fixtures_dir: Path,
    output_path: Path,
    invocation: list[str],
) -> tuple[int, dict[str, Any]]:
    base_dir = Path(__file__).resolve().parent
    schema = load_json(schema_path)
    manifest_path = fixtures_dir / "MANIFEST.json"
    manifest = load_json(manifest_path)

    results: list[dict[str, Any]] = []
    for entry in as_list(manifest.get("fixtures")):
        item = as_dict(entry)
        fixture_name = item.get("file")
        if not isinstance(fixture_name, str):
            continue
        fixture_path = fixtures_dir / fixture_name
        expected_outcome = item.get("expected")
        expected_codes = sorted(
            {str(code) for code in as_list(item.get("expected_fail_codes"))}
        )

        parse_error = None
        try:
            doc = load_json(fixture_path)
        except Exception as exc:
            doc = None
            parse_error = f"{type(exc).__name__}: {exc}"

        if parse_error is None:
            audited = audit_instance(doc, schema)
        else:
            audited = {
                "schema_errors": [],
                "details": [
                    {
                        "code": "SCHEMA_INVALID_JSON",
                        "origin": "schema",
                        "keyword": "json",
                        "path": "$",
                        "message": parse_error,
                    }
                ],
                "fail_codes": ["SCHEMA_INVALID_JSON"],
                "audit_passed": False,
            }

        actual_result = "PASS" if audited["audit_passed"] else "FAIL"
        codes_match = audited["fail_codes"] == expected_codes
        result_match = actual_result == expected_outcome
        expectation_matched = codes_match and result_match
        results.append(
            {
                "fixture": relative_display(fixture_path, base_dir),
                "kind": item.get("kind"),
                "requirement": item.get("requirement"),
                "fixture_sha256": sha256_file(fixture_path),
                "expected_audit_result": expected_outcome,
                "actual_audit_result": actual_result,
                "audit_exit_code": 0 if audited["audit_passed"] else 1,
                "schema_valid": len(audited["schema_errors"]) == 0,
                "schema_error_count": len(audited["schema_errors"]),
                "business_violation_count": sum(
                    1 for d in audited["details"] if d.get("origin") == "business"
                ),
                "fail_codes": audited["fail_codes"],
                "expected_fail_codes": expected_codes,
                "codes_match": codes_match,
                "expectation_matched": expectation_matched,
                "reason_details": audited["details"],
            }
        )

    positive = [r for r in results if r["kind"] == "positive"]
    negative = [r for r in results if r["kind"] == "negative"]
    positive_passed = len(positive) == 1 and all(
        r["actual_audit_result"] == "PASS" and r["expectation_matched"]
        for r in positive
    )
    all_negative_failed = bool(negative) and all(
        r["actual_audit_result"] == "FAIL" and r["expectation_matched"]
        for r in negative
    )
    all_codes_match = all(r["codes_match"] for r in results)
    matched_count = sum(1 for r in results if r["expectation_matched"])
    suite_exit = (
        0
        if positive_passed and all_negative_failed and all_codes_match
        else 1
    )

    summary = {
        "total_fixtures": len(results),
        "positive_total": len(positive),
        "positive_actual_pass": sum(
            1 for r in positive if r["actual_audit_result"] == "PASS"
        ),
        "negative_total": len(negative),
        "negative_actual_fail": sum(
            1 for r in negative if r["actual_audit_result"] == "FAIL"
        ),
        "expectations_matched": matched_count,
        "unexpected": len(results) - matched_count,
        "positive_passed": positive_passed,
        "all_negative_failed": all_negative_failed,
        "all_fail_codes_matched": all_codes_match,
        "suite_result": "PASS" if suite_exit == 0 else "FAIL",
        "suite_exit_code": suite_exit,
    }

    result_doc = {
        "schema_version": "validation-results/0.1.0",
        "paper_status": PAPER_STATUS,
        "validator": "validate_gate.py",
        "validator_version": VALIDATOR_VERSION,
        "python_version": sys.version.split()[0],
        "generated_at": dt.datetime.now(dt.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z"),
        "invocation": invocation,
        "schema_path": relative_display(schema_path, base_dir),
        "schema_sha256": sha256_file(schema_path),
        "manifest_path": relative_display(manifest_path, base_dir),
        "manifest_sha256": sha256_file(manifest_path),
        "summary": summary,
        "results": results,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(result_doc, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return suite_exit, result_doc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate PROPOSED_GEN0_PAPER 4+1 gate fixtures."
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=None,
        help="Path to four_plus_one_gate.schema.json (default: beside script)",
    )
    parser.add_argument(
        "--fixtures-dir",
        type=Path,
        default=None,
        help="Path to fixtures directory containing MANIFEST.json",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Path for VALIDATION-RESULTS.json",
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        default=None,
        help="Optional single fixture audit; prints JSON to stdout",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    script_dir = Path(__file__).resolve().parent
    schema_path = (args.schema or (script_dir / "four_plus_one_gate.schema.json")).resolve()
    fixtures_dir = (args.fixtures_dir or (script_dir / "fixtures")).resolve()
    output_path = (args.out or (script_dir / "VALIDATION-RESULTS.json")).resolve()

    if args.fixture is not None:
        schema = load_json(schema_path)
        doc = load_json(args.fixture.resolve())
        audited = audit_instance(doc, schema)
        payload = {
            "fixture": str(args.fixture.resolve()),
            "actual_audit_result": "PASS" if audited["audit_passed"] else "FAIL",
            "fail_codes": audited["fail_codes"],
            "reason_details": audited["details"],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0 if audited["audit_passed"] else 1

    exit_code, result_doc = run_suite(
        schema_path=schema_path,
        fixtures_dir=fixtures_dir,
        output_path=output_path,
        invocation=[sys.executable, str(Path(__file__).name), *sys.argv[1:]],
    )
    summary = result_doc["summary"]
    print(
        "suite_result={suite} exit={exit_code} total={total} "
        "positive_pass={pos}/{pos_total} negative_fail={neg}/{neg_total} "
        "matched={matched}".format(
            suite=summary["suite_result"],
            exit_code=summary["suite_exit_code"],
            total=summary["total_fixtures"],
            pos=summary["positive_actual_pass"],
            pos_total=summary["positive_total"],
            neg=summary["negative_actual_fail"],
            neg_total=summary["negative_total"],
            matched=summary["expectations_matched"],
        )
    )
    for result in result_doc["results"]:
        print(
            "{status} {fixture} codes={codes} matched={matched}".format(
                status=result["actual_audit_result"],
                fixture=result["fixture"],
                codes=",".join(result["fail_codes"]) or "-",
                matched=result["expectation_matched"],
            )
        )
    print(f"wrote={output_path}")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
