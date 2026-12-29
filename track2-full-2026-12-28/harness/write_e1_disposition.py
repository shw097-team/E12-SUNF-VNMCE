#!/usr/bin/env python3
"""Honest E1 HOLON disposition: NOT_RUN because Track1 checker calibration is not current."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import (  # noqa: E402
    CLAIM_CEILING,
    SESSION_DIR,
    sha256_file,
    utc_now,
    write_json,
)

checker_alignment = SESSION_DIR / "checker" / "TRACK1-CHECKER-ALIGNMENT.json"
out = {
    "schema_version": 2,
    "kind": "E12_TRACK2_V2_E1_HOLON_RESULT",
    "generated_at_utc": utc_now(),
    "claim_ceiling": CLAIM_CEILING,
    "real_run_status": "NOT_RUN",
    "groups_total": 12,
    "groups_run": 0,
    "drills_total": 4,
    "drills_run": 0,
    "local_simulation_used": False,
    "local_simulation_as_real_forbidden": True,
    "E1_PROMOTION_ELIGIBLE": False,
    "shared_go_quota_used": 0,
    "owner_touches": 0,
    "model_identity": {
        "required_route": "OpenCode Go DeepSeek V4.1 Flash 1214 direct CLI",
        "available_on_host": True,
        "note": "claude-seat2.ps1 read-only direct CLI exists; not invoked for E1 because preconditions are unmet.",
    },
    "precondition_checks": {
        "track1_checker_calibration_current": False,
        "reason": "Prior track1 calibration snapshots observed false releases with Wilson95 upper above 0.05 and calibrated=false / sole_release_allowed=false; fresh E1 answer-sheet calibration is required before real E1 run.",
        "answer_sheet_sealed_and_pre_reveal_freezed": False,
        "shared_resource_priority_schedule_obtained": False,
    },
    "evidence_refs": [
        {
            "path": "checker/TRACK1-CHECKER-ALIGNMENT.json",
            "sha256": sha256_file(checker_alignment) if checker_alignment.is_file() else None,
        }
    ],
    "residual": {
        "id": "R-E1-01",
        "level": "M",
        "impact": "E1 HOLON 真跑 12 組＋4 演練未完成；不能外推 HOLON 增益或作為正式 E1 認證。",
        "trigger_condition": "軌一 checker 以新封存答案卷重新校準達標，且取得共用 Go/第二席優先序排程與真 E1 workorder 後重跑。",
        "due_date": "2027-01-15",
        "compensation": "本程如實標 NOT_RUN、不佔共用 Go、不用本地模擬冒充；不阻擋其他 must-pass，不聲稱 E1 收益。",
    },
    "note": "E1 HOLON is a real Go/second-seat experiment; this Track2 run does not fabricate it with local deterministic simulation.",
}
write_json(SESSION_DIR / "holon" / "E1-HOLON-RESULT.json", out)
print(json.dumps({"ok": True, "status": out["real_run_status"], "sha256": sha256_file(SESSION_DIR / "holon" / "E1-HOLON-RESULT.json")}, ensure_ascii=False, indent=2))
