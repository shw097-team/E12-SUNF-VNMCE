"""GENIE MAKER Gen1 thin four plus COMPOSE.

This package is a candidate-only compiler plane. It never accepts, verifies,
or completes an artifact, and it never claims an OS-level ARTIFICIAL runtime.
"""

from .compose import compose_candidate
from .handoff import b_check_handoff, build_handoff, validate_handoff
from .intent import compile_intent_card, validate_intent_card
from .primitives import (
    ARTIFICIAL_LEVEL,
    CLAIM_CEILING,
    STATUS_CANDIDATE_ONLY,
    STATUS_HANDED_OFF,
    MakerRefusal,
)
from .registry import SourceRegistry
from .sbb import build_sbb_envelope, validate_sbb_envelope

__all__ = [
    "ARTIFICIAL_LEVEL",
    "CLAIM_CEILING",
    "MakerRefusal",
    "STATUS_CANDIDATE_ONLY",
    "STATUS_HANDED_OFF",
    "SourceRegistry",
    "b_check_handoff",
    "build_handoff",
    "build_sbb_envelope",
    "compile_intent_card",
    "compose_candidate",
    "validate_handoff",
    "validate_intent_card",
    "validate_sbb_envelope",
]
