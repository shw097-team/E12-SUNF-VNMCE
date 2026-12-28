"""Pytest path bootstrap and shared read-only pilot fixtures."""

from __future__ import annotations

import copy
from pathlib import Path
import sys

import pytest

GEN1_ROOT = Path(__file__).resolve().parents[1]
SWNGENIE_SRC = (
    GEN1_ROOT.parents[1]
    / "SWNF GENIE_Workspace"
    / "gen1"
    / "src"
)
for _path in (SWNGENIE_SRC, GEN1_ROOT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from pilot.intents import (  # noqa: E402
    PILOT_CASES,
    base_component_specs,
    base_truth_specs,
    build_pilot_registry,
)


@pytest.fixture
def sample_intent_input() -> dict:
    return copy.deepcopy(PILOT_CASES[0]["intent_input"])


@pytest.fixture
def component_specs() -> list[dict]:
    return base_component_specs()


@pytest.fixture
def truth_specs() -> list[dict]:
    return base_truth_specs()


@pytest.fixture(scope="session")
def real_registry():
    return build_pilot_registry()
