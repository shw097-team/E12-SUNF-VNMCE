#!/usr/bin/env python3
"""Re-runnable validator for THRESHOLD-TABLE-VNEXT.tsv/.md (G0-B, paper only).

Run with the Codex bundled Python or any Python 3.11+:
    python -B threshold-check.py

Writes threshold-validation.json next to this script.
Exit code 0 = document/schema integrity PASS; nonzero = validation errors.
This validator does NOT assert that any Gen1 runtime threshold has been met.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any


LANE = Path(__file__).resolve().parent
TSV_PATH = LANE / "THRESHOLD-TABLE-VNEXT.tsv"
MD_PATH = LANE / "THRESHOLD-TABLE-VNEXT.md"
OUT_PATH = LANE / "threshold-validation.json"
_ORIGINAL_04_CANDIDATES = (
    LANE.parents[1] / "04_門檻總表.tsv",
    LANE.parents[2] / "04_門檻總表.tsv",
)
ORIGINAL_04 = next((p for p in _ORIGINAL_04_CANDIDATES if p.exists()), _ORIGINAL_04_CANDIDATES[0])

REQUIRED_COLUMNS = [
    "id",
    "group",
    "threshold_name",
    "value",
    "numerator",
    "denominator",
    "judge",
    "sample_floor",
    "measurement_time",
    "failure_action",
    "source_basis",
    "scope",
    "owner_acceptance_state",
    "closure_status",
]
SIX_COLUMNS = [
    "numerator",
    "denominator",
    "judge",
    "sample_floor",
    "measurement_time",
    "failure_action",
]
ALLOWED_OWNER_STATES = {"PROPOSED_GEN0_PAPER", "OWNER_FIXED"}
ALLOWED_CLOSURE = {
    "RESOLVED_PENDING_OWNER",
    "RESOLVED_GEN1_BASELINE_PENDING",
    "BLOCKED_UNTIL_P0",
}
FORBIDDEN_SIX_TOKENS = ["MISSING", "待定", "TBD", "TODO", "待補", "未填"]
EXPECTED_TOTAL_ROWS = 55
EXPECTED_ORIGINAL_ROWS = 37

ORIGINAL_CONTRADICTION_IDS = [
    "M04", "M11", "M12", "M20", "M24", "M25",
    "M27", "M30", "M32", "M34", "M35", "M37",
]

GATE_TOPICS = {
    "四重登記": "GATE-REG",
    "壞例漏擋": "GATE-BAD",
    "保留集": "GATE-HOLD",
    "checker誤放/CI": "GATE-CHK",
    "G4反證收據": "GATE-G4C",
    "無錨點降級": "GATE-G4A",
    "成本漏斗": "GATE-COST",
    "校準": "GATE-CAL",
    "事前登記": "GATE-PRE",
    "+1實驗/獨立驗收": "GATE-PLUS1",
    "G1": "GATE-G1",
    "G2": "GATE-G2",
    "G3": "GATE-G3",
    "G4": "GATE-G4",
    "逐層自動化分級": "GATE-AUTO",
    "typed fail/再入場": "GATE-REENTRY",
}

# Expected conflict table rows; Before/After text is read back from MD and
# verified to exist, so the JSON cannot silently drift from the document.
EXPECTED_CONFLICTS = [
    {
        "id": "C01_FAKE_COMPLETION",
        "original_m_ids": ["M04"],
        "required_threshold_ids": ["M04", "M32"],
    },
    {
        "id": "C02_MAKER_ONE_SHOT",
        "original_m_ids": ["M11", "M30"],
        "required_threshold_ids": ["M11", "M30", "M21"],
    },
    {
        "id": "C03_FALSE_BLOCK",
        "original_m_ids": ["M06", "M24", "M30", "M32"],
        "required_threshold_ids": ["M06", "M24", "M30", "M32"],
    },
    {
        "id": "C04_QUOTA",
        "original_m_ids": ["M12", "M34"],
        "required_threshold_ids": ["M12", "M34"],
    },
    {
        "id": "C05_CHECKER_MAIN",
        "original_m_ids": ["M07"],
        "required_threshold_ids": ["M07", "M06", "M08"],
    },
    {
        "id": "C06_DRIFT_FIVE",
        "original_m_ids": ["M20"],
        "required_threshold_ids": ["M20"],
    },
    {
        "id": "C07_EDITION_SCOPE",
        "original_m_ids": ["M13", "M25"],
        "required_threshold_ids": ["M13", "M25", "SCOPE-01"],
    },
    {
        "id": "C08_MAKER_IDENTITY",
        "original_m_ids": [],
        "required_threshold_ids": ["MAKER-ID"],
    },
    {
        "id": "C09_ACCESS1_TIMING",
        "original_m_ids": ["M37"],
        "required_threshold_ids": ["M37"],
    },
    {
        "id": "C10_EXCEPTION_CLASSES",
        "original_m_ids": ["M35"],
        "required_threshold_ids": ["M35"],
    },
    {
        "id": "C11_FOUR_COLUMNS",
        "original_m_ids": [],
        "required_threshold_ids": ["M36"],
    },
    {
        "id": "C12_SUNF_DOWNGRADE",
        "original_m_ids": ["M25"],
        "required_threshold_ids": ["M25"],
    },
    {
        "id": "C13_P0_SCOPE",
        "original_m_ids": ["M27"],
        "required_threshold_ids": ["M26", "M27"],
    },
    {
        "id": "C14_E3_FAKE_COMPLETION",
        "original_m_ids": ["M32"],
        "required_threshold_ids": ["M32", "M04"],
    },
    {
        "id": "C15_GATE_PARTIAL",
        "original_m_ids": [],
        "required_threshold_ids": [
            "M36", "GATE-G1", "GATE-G2", "GATE-G3", "GATE-G4",
            "GATE-REG", "GATE-BAD", "GATE-HOLD", "GATE-CHK",
            "GATE-G4C", "GATE-G4A", "GATE-COST", "GATE-CAL",
            "GATE-PRE", "GATE-PLUS1", "GATE-AUTO", "GATE-REENTRY",
        ],
    },
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_tsv(path: Path) -> tuple[list[str], list[dict[str, str]], list[list[str]], bytes]:
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    rows = list(csv.reader(text.splitlines(), delimiter="\t"))
    header = rows[0] if rows else []
    records: list[dict[str, str]] = []
    malformed: list[list[str]] = []
    for row in rows[1:]:
        if len(row) != len(header):
            malformed.append(row)
            continue
        records.append(dict(zip(header, row)))
    return header, records, malformed, raw


M_RECON: dict[str, dict[str, Any]] = {
    "M01": {
        "threshold_ids": ["M01"],
        "solved": True,
        "how": "保留≤20/月；補齊全口徑事件定義、日曆月分母、IOEL/SPFR碰觸帳與獨立checker判定、超門制度RCA。",
        "residual": "Gen1尚未量測月度碰觸實值。",
    },
    "M02": {
        "threshold_ids": ["M02"],
        "solved": True,
        "how": "保留≤6/月；明確為M01子集且不重複扣帳，補月度彙總與超門RCA。",
        "residual": "Gen1尚未量測制度碰觸實值。",
    },
    "M03": {
        "threshold_ids": ["M03"],
        "solved": True,
        "how": "保留≤2/件子指標；明定已結案工單母體、每件結案時量測與超門RCA/紅線檢查。",
        "residual": "Gen1尚未有已結案工單樣本。",
    },
    "M04": {
        "threshold_ids": ["M04"],
        "solved": True,
        "how": "統一為月注入≥10、10/10全攔、漏1=硬門停派+RCA；刪除9/10容許漏檢矛盾。",
        "residual": "Gen1尚未執行假完成注入稽核。",
    },
    "M05": {
        "threshold_ids": ["M05"],
        "solved": True,
        "how": "全量記憶寫入/副作用事件為分母；1件繞過或重複生效即硬門停派、回滾、RCA；補獨立checker與帳本對帳。",
        "residual": "Gen1尚未產生記憶寫入事件。",
    },
    "M06": {
        "threshold_ids": ["M06", "M24", "M30", "M32"],
        "solved": True,
        "how": "生產月門≤5%且n≥40只作alarm；正式認證需Wilson 95% CI上限≤5%（0失敗n≥74），未達UNKNOWN；E1/E3 lab false-block只記count/CI。",
        "residual": "Gen1尚未累積誤擋樣本；正式認證n未達。",
    },
    "M07": {
        "threshold_ids": ["M07", "M06", "M08"],
        "solved": True,
        "how": "補主門數值中位≤15分鐘；pilot n≥10、正式n≥20；false alarm降為參考欄。",
        "residual": "Gen1尚未量測checker處置分鐘。",
    },
    "M08": {
        "threshold_ids": ["M08"],
        "solved": True,
        "how": "定N=checker介入派工數、D=全部派工數、週彙總、≤35%；超門自動收緊一級，連續兩週RCA。",
        "residual": "Gen1尚未量測週佔比。",
    },
    "M09": {
        "threshold_ids": ["M09"],
        "solved": True,
        "how": "僅計active mission；無心跳>5分鐘為事件、整夜00:00–06:00零訊號1件硬門；外部dead-man判定；idle不計。",
        "residual": "宿主與外部心跳尚未部署實測。",
    },
    "M10": {
        "threshold_ids": ["M10"],
        "solved": True,
        "how": "月≥1成功還原（SHA-256＋核心表可讀）；預設RTO≤4h/RPO≤24h並註明理由；失敗自動開維修工單/RCA。",
        "residual": "Gen1首月需實測校準RTO/RPO。",
    },
    "M11": {
        "threshold_ids": ["M11", "M30", "M21"],
        "solved": True,
        "how": "分pilot smoke（n≥10、點估≥80%、附Wilson CI）與正式升格（同型≥20、點估≥80%、Wilson CI；未達UNKNOWN）；AES退回≤20%；E1 B臂改≥10/12，9/12只列不同臂歷史smoke不算通過。",
        "residual": "Gen1尚未跑MAKER pilot；正式n≥20未累積。",
    },
    "M12": {
        "threshold_ids": ["M12", "M34"],
        "solved": True,
        "how": "建單一monthly-plan-ledger；E1–E3+提取+RSI共用trial池；週≤15%、三個月累計≤30%月額，較低者為準；不得借reserve、不得另開20%池。",
        "residual": "Gen1需以實測token/成本等值填入帳本。",
    },
    "M13": {
        "threshold_ids": ["M13", "SCOPE-01"],
        "solved": True,
        "how": "立常駐白名單（長命>5分鐘進程/服務）；總≤4、一期只稱規劃3；按件上限PAVE0/IOEL≤2/CAME≤1(一期0)/SPFR0/LAFE≤1；不得挪用。",
        "residual": "Gen1實測前不得宣稱一期actual。",
    },
    "M14": {
        "threshold_ids": ["M14"],
        "solved": True,
        "how": "同型≥20、攔真缺陷≥3、CAR≤1.15×單席基線、處置中位≤15分；滾動最近20件；未齊標UNKNOWN不升。",
        "residual": "Gen1尚未累積同型20件。",
    },
    "M15": {
        "threshold_ids": ["M15"],
        "solved": True,
        "how": "定義世代=模型/harness版本切換週期；每世代同型≥20；連續兩世代CAR>1.15且攔截<3/20降紙面；不可逆永久保留checker；不足UNKNOWN。",
        "residual": "Gen1尚未有世代資料。",
    },
    "M16": {
        "threshold_ids": ["M16"],
        "solved": True,
        "how": "預算+≤20%且月累計≤月計畫額5%自動；範圍只縮不擴、品質永不自動；誤擋超門且n≥40放寬一級可回滾、連續兩級升級；超額/擴大升級五類例外。",
        "residual": "Gen1尚未有放鬆事件。",
    },
    "M17": {
        "threshold_ids": ["M17"],
        "solved": True,
        "how": "明定round=同一工單評估-執行-檢查-收據循環；5輪未結案強制獨立RCA續跑；RCA後round歸零但全局wall/token/touch不歸零；無輪次上限。",
        "residual": "Gen1尚未有5輪未結案樣本。",
    },
    "M18": {
        "threshold_ids": ["M18"],
        "solved": True,
        "how": "以現測L0=7,190為現行分母；L0-L3全量機械不變量100%、L2未收斂0、未決衝突0；抽樣只作QA alarm，不用抽樣宣稱100%。",
        "residual": "E0/Gen1盤點尚未執行；若現場變動需重取快照列delta。",
    },
    "M19": {
        "threshold_ids": ["M19"],
        "solved": True,
        "how": "每批抽樣min(全部,30)+注入≥10；誤處置點估>5%整批退回；全量不變量獨立判定100%，不得用30抽樣冒充。",
        "residual": "Gen1提取批尚未執行。",
    },
    "M20": {
        "threshold_ids": ["M20"],
        "solved": True,
        "how": "補齊五數（封存別名、源礦直引、基線外概念、未登錄來源路徑、無版本/digest）；全量每週計數；任一非零即lint阻擋。",
        "residual": "引用閘lint工具尚未實作；Gen1需全量掃描。",
    },
    "M21": {
        "threshold_ids": ["M21"],
        "solved": True,
        "how": "無樣本或CI未達一律UNKNOWN不記PASS；pilot點估不冒充證明；比例CI用Wilson 95%並入帳；誤計PASS即作廢更正RCA。",
        "residual": "屬全域規則，待GATE/Gen1各門檻實際套用。",
    },
    "M22": {
        "threshold_ids": ["M22"],
        "solved": True,
        "how": "三硬測3/3（無人登入照跑、全鏈零UAC、Orca全關）第1期14天內完成；各出log/hash/時間戳；未達RO_NOT_READY。",
        "residual": "三硬測尚未執行。",
    },
    "M23": {
        "threshold_ids": ["M23"],
        "solved": True,
        "how": "shadow只記錄不攔；n≥40、附Wilson CI；不得當正式帳本；n<40記UNKNOWN不判定。",
        "residual": "接入-1須等Gen1出口後另授權才能跑。",
    },
    "M24": {
        "threshold_ids": ["M24", "M06"],
        "solved": True,
        "how": "enforce前需P0 closed、基線v1、外部安全測試；誤擋Wilson 95%上限≤5%；繞過穿透0、假完成0；任一未達不得enforce。",
        "residual": "P0未結案、基線v1未凍結、樣本未累積。",
    },
    "M25": {
        "threshold_ids": ["M25"],
        "solved": True,
        "how": "11+1全格有狀態；K0/K1 100%過驗且不得降級；全體至少8/12格過驗；其餘須型別化降級/延後觸發；才可啟動SUNF初步組裝。",
        "residual": "8/12為紙面預設待Owner整表接受；Gen1尚未有過驗格。",
    },
    "M26": {
        "threshold_ids": ["M26"],
        "solved": True,
        "how": "維持P0硬門並補5/5結案條件（雙signed ACCEPT、validate exit0、封存、推送、readback）；未達不得正式帳本/enforce/無人值守/SUNF命名。",
        "residual": "P0現況依輸入快照為ACTIVE/NOT_CLOSED；Gen0不得報可進Gen1。",
    },
    "M27": {
        "threshold_ids": ["M27", "M26"],
        "solved": True,
        "how": "P0前白名單僅紙面＋唯讀E0；禁止五件施工、shadow code、接線、裝引擎、真派工、正式帳本/enforce/雙升格；待P0結案+Owner逐代授權才進Gen1。",
        "residual": "P0未結案前仍受此白名單限制。",
    },
    "M28": {
        "threshold_ids": ["M28"],
        "solved": True,
        "how": "第0期≤7天、第1期≤14天、M每部件≤7天、G每代≤90天；Asia/Taipei日曆天自入帳起算；授權暫停記pause receipt不計；超限自動RCA降級。",
        "residual": "Gen1尚未起算實際日曆天。",
    },
    "M29": {
        "threshold_ids": ["M29"],
        "solved": True,
        "how": "定義收益=避免單席token/時間/品質成本、裝載費=spawn+handoff+checker固定成本；預估收益<spawn×5不開第二席；估不出不開。",
        "residual": "Gen1需先量測單席baseline與裝載費。",
    },
    "M30": {
        "threshold_ids": ["M30", "M11", "M06"],
        "solved": True,
        "how": "E1降為存在證明（不宣稱效應）；30天/12%（在M12池內）、先6→12組；B臂≥10/12(83.3%)；ΔSynergy/CAR/touch/演練/收據明列；lab false-block只記count+CI不硬判。",
        "residual": "E1尚未執行；n=12不足效應認證。",
    },
    "M31": {
        "threshold_ids": ["M31"],
        "solved": True,
        "how": "E2明列12組存在證明、預註冊主指標+盲評、品質不退、CAR_B≤0.90×A或ΔSynergy≥+0.10、token/閘門觸碰≤A70%、NO_DEAL≤2/12；不宣稱效應。",
        "residual": "E2尚未執行；n=12不足效應認證。",
    },
    "M32": {
        "threshold_ids": ["M32", "M04"],
        "solved": True,
        "how": "E3假完成改10/10全攔（漏1硬門）；continuity≥7/8、digest/注入偵測100%、更正傳播≥9/10、制度稅≤15%、CAR≤E2 B×1.10；lab false-block只記count+CI不混生產5%。",
        "residual": "E3尚未執行；小樣本僅存在證明。",
    },
    "M33": {
        "threshold_ids": ["M33"],
        "solved": True,
        "how": "五類停損明確化（前6組CAR>1.5×無改善、touch達4、同指紋3次、額度/reserve侵入、gateway重複/熔斷）；觸發自動停試→RCA→修正/降級，工程決策不升級Owner。",
        "residual": "E軌尚未開跑；尚無停損事件。",
    },
    "M34": {
        "threshold_ids": ["M34", "M12"],
        "solved": True,
        "how": "提取納入M12 trial池、刪除另開20%週池；每段elapsed預設7/7/10/7/5天總≤36天，E0後只准下修；不借reserve，超限自動降級核心先行。",
        "residual": "E0盤點後需依正本數確認/下修elapsed。",
    },
    "M35": {
        "threshold_ids": ["M35"],
        "solved": True,
        "how": "統一封閉五類（意圖矛盾/不可逆/預算超限/對外發布花費/Owner-only權限門）；每類reason code+判定者+可否自動；名牌衝突改稱SPFR投影/系統自動。",
        "residual": "待Gen1以實際例外事件驗證分類器。",
    },
    "M36": {
        "threshold_ids": [
            "M36", "GATE-G1", "GATE-G2", "GATE-G3", "GATE-G4",
            "GATE-REG", "GATE-BAD", "GATE-HOLD", "GATE-CHK",
            "GATE-G4C", "GATE-G4A", "GATE-COST", "GATE-CAL",
            "GATE-PRE", "GATE-PLUS1", "GATE-AUTO", "GATE-REENTRY",
        ],
        "solved": True,
        "how": "保留4+1總門並拆16列GATE-*：G1-G4逐層判準、四重登記、壞例漏擋、保留集、checker誤放CI、G4反證/無錨點、成本漏斗、校準、事前登記、+1獨立驗收、自動化分級、typed fail再入場。",
        "residual": "各冊分母待E0；known-bad/holdout初始集待首批衝突；G4搜尋成本上限待首批實測；GATE篩選力未校準。",
    },
    "M37": {
        "threshold_ids": ["M37"],
        "solved": True,
        "how": "Gen1只做接入-0＋4+1 GATE；接入-1 shadow須Gen1出口PASS後另經Owner授權，不得互為前提。",
        "residual": "接入-1尚未授權；Gen1尚未出口。",
    },
}


def main() -> int:
    errors: list[str] = []
    header, records, malformed, tsv_raw = load_tsv(TSV_PATH)
    md_text = MD_PATH.read_text(encoding="utf-8")
    tsv_sha = sha256_bytes(tsv_raw)

    # 1) Header / row shape
    if header != REQUIRED_COLUMNS:
        errors.append("TSV header does not match required 14-column schema")
    if malformed:
        errors.append(f"TSV has {len(malformed)} malformed row(s)")

    total_rows = len(records)
    ids = [r.get("id", "") for r in records]
    id_counts = Counter(ids)
    duplicates = sorted(k for k, v in id_counts.items() if v > 1 and k)
    duplicate_id_count = sum(v - 1 for k, v in id_counts.items() if v > 1)

    required_empty_cells = 0
    required_empty_details: list[str] = []
    six_empty_cells = 0
    rows_with_six_empty = 0
    forbidden_hits: list[dict[str, str]] = []
    invalid_owner: list[str] = []
    invalid_closure: list[str] = []

    for row in records:
        rid = row.get("id", "") or "<NO_ID>"
        row_six_empty = 0
        for col in REQUIRED_COLUMNS:
            val = (row.get(col) or "").strip()
            if not val:
                required_empty_cells += 1
                required_empty_details.append(f"{rid}:{col}")
        for col in SIX_COLUMNS:
            val = (row.get(col) or "").strip()
            if not val:
                six_empty_cells += 1
                row_six_empty += 1
            upper = val.upper()
            for token in FORBIDDEN_SIX_TOKENS:
                if token.upper() in upper:
                    forbidden_hits.append({"id": rid, "column": col, "token": token, "value": val})
                    break
        if row_six_empty:
            rows_with_six_empty += 1
        if row.get("owner_acceptance_state") not in ALLOWED_OWNER_STATES:
            invalid_owner.append(f"{rid}:{row.get('owner_acceptance_state')}")
        if row.get("closure_status") not in ALLOWED_CLOSURE:
            invalid_closure.append(f"{rid}:{row.get('closure_status')}")

    # 2) Original 37 coverage
    if not ORIGINAL_04.exists():
        errors.append(f"Original table not found: {ORIGINAL_04}")
        original_ids: list[str] = []
    else:
        with ORIGINAL_04.open("r", encoding="utf-8-sig", newline="") as fh:
            original_rows = list(csv.DictReader(fh, delimiter="\t"))
        original_ids = [r.get("id", "") for r in original_rows]
    expected_m_ids = [f"M{i:02d}" for i in range(1, 38)]
    original_ids_found = [mid for mid in expected_m_ids if mid in id_counts]
    original_ids_missing = [mid for mid in expected_m_ids if mid not in id_counts]
    original_input_matches_expected = sorted(original_ids) == sorted(expected_m_ids)

    # 3) Conflict table parse from MD + required thresholds
    md_conflict_rows: dict[str, list[str]] = {}
    for line in md_text.splitlines():
        if not line.startswith("| C"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 6:
            md_conflict_rows[cells[0]] = cells

    conflicts_json: list[dict[str, Any]] = []
    conflict_ids_found = 0
    conflicts_all_thresholds_exist = True
    covered_original_contradictions: set[str] = set()
    for exp in EXPECTED_CONFLICTS:
        cid = exp["id"]
        row = md_conflict_rows.get(cid)
        present_md = row is not None
        if present_md:
            conflict_ids_found += 1
        threshold_ids = exp["required_threshold_ids"]
        missing_thresholds = [tid for tid in threshold_ids if tid not in id_counts]
        if missing_thresholds:
            conflicts_all_thresholds_exist = False
        covered_original_contradictions.update(exp["original_m_ids"])
        before = row[2] if row and len(row) > 2 else ""
        after = row[3] if row and len(row) > 3 else ""
        reason = row[4] if row and len(row) > 4 else ""
        solved = present_md and not missing_thresholds and bool(before) and bool(after)
        conflicts_json.append(
            {
                "id": cid,
                "present_in_md": present_md,
                "before": before,
                "after": after,
                "reason": reason,
                "threshold_ids": threshold_ids,
                "missing_threshold_ids": missing_thresholds,
                "solved_in_vnext": solved,
            }
        )
    covered_original_contradictions = {
        mid for mid in ORIGINAL_CONTRADICTION_IDS if mid in covered_original_contradictions
    }
    original_contradictions_missing = sorted(
        set(ORIGINAL_CONTRADICTION_IDS) - covered_original_contradictions
    )

    # 4) GATE topic coverage
    gate_topic_json = {
        topic: {
            "threshold_id": tid,
            "present": tid in id_counts,
            "row": next((r for r in records if r.get("id") == tid), None),
        }
        for topic, tid in GATE_TOPICS.items()
    }
    gate_topics_covered = sum(1 for v in gate_topic_json.values() if v["present"])
    gate_rows_found = sum(1 for rid in ids if rid.startswith("GATE-"))

    # 5) M-ID reconciliation
    m_recon_json: dict[str, Any] = {}
    for mid in expected_m_ids:
        rec = M_RECON[mid]
        tids = rec["threshold_ids"]
        missing = [tid for tid in tids if tid not in id_counts]
        runtime_status = "BLOCKED_UNTIL_P0" if mid == "M26" else "NOT_MEASURED_GEN1"
        m_recon_json[mid] = {
            "spec_solved_in_vnext": bool(rec["solved"] and not missing),
            "how": rec["how"],
            "threshold_ids": tids,
            "missing_threshold_ids": missing,
            "runtime_status": runtime_status,
            "runtime_met": False if mid == "M26" else None,
            "residual": rec["residual"],
        }

    # 6) MD consistency checks
    md_has_total = "**55**" in md_text and "總列數" in md_text
    md_has_conflict_section = "衝突 before → after 對照" in md_text
    md_has_acceptance_section = "Owner 一次接受面" in md_text
    md_has_stats_section = "統計法則" in md_text
    md_has_tsv_sha = tsv_sha in md_text
    md_all_conflict_ids = all(c["id"] in md_text for c in conflicts_json)
    all_conflicts_solved = all(c["solved_in_vnext"] for c in conflicts_json)
    all_m_ids_spec_solved = all(
        v["spec_solved_in_vnext"] for v in m_recon_json.values()
    )

    # 7) Collate checks
    grouped_counts = dict(Counter(r.get("group", "") for r in records))
    owner_counts = dict(Counter(r.get("owner_acceptance_state", "") for r in records))
    closure_counts = dict(Counter(r.get("closure_status", "") for r in records))

    checks: dict[str, Any] = {
        "header_matches_required_14_columns": header == REQUIRED_COLUMNS,
        "no_malformed_rows": len(malformed) == 0,
        "expected_total_rows_55": total_rows == EXPECTED_TOTAL_ROWS,
        "duplicate_id_count_zero": duplicate_id_count == 0,
        "required_fields_nonempty": required_empty_cells == 0,
        "six_columns_nonempty": six_empty_cells == 0,
        "six_columns_forbidden_placeholder_zero": len(forbidden_hits) == 0,
        "owner_acceptance_state_valid": len(invalid_owner) == 0,
        "closure_status_valid": len(invalid_closure) == 0,
        "original_37_ids_present": len(original_ids_found) == EXPECTED_ORIGINAL_ROWS,
        "original_04_input_has_m01_m37": original_input_matches_expected,
        "original_12_contradictions_covered": len(original_contradictions_missing) == 0,
        "all_15_conflicts_present_in_md": conflict_ids_found == len(EXPECTED_CONFLICTS),
        "all_conflict_threshold_ids_exist": conflicts_all_thresholds_exist,
        "all_conflicts_solved_in_vnext": all_conflicts_solved,
        "gate_rows_present_16": gate_rows_found == 16,
        "gate_named_topics_covered_16": gate_topics_covered == len(GATE_TOPICS),
        "m_id_reconciliation_37_present": len(m_recon_json) == 37,
        "all_m_ids_spec_solved_in_vnext": all_m_ids_spec_solved,
        "md_total_rows_matches": md_has_total,
        "md_conflict_section_present": md_has_conflict_section,
        "md_acceptance_surface_present": md_has_acceptance_section,
        "md_stats_section_present": md_has_stats_section,
        "md_tsv_sha256_matches": md_has_tsv_sha,
        "md_all_conflict_ids_present": md_all_conflict_ids,
    }
    passed = all(checks.values()) and not errors

    output: dict[str, Any] = {
        "schema_version": "threshold-validation/vnext-1",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "validator": "threshold-check.py",
        "artifact_dir": str(LANE),
        "runtime_claim": "NOT_MADE_PAPER_ONLY",
        "paper_only": True,
        "construction_authorized": False,
        "result": "PASS" if passed else "FAIL",
        "inputs": {
            "tsv": TSV_PATH.name,
            "tsv_sha256": tsv_sha,
            "md": MD_PATH.name,
            "md_sha256": sha256_bytes(MD_PATH.read_bytes()),
            "original_table": str(ORIGINAL_04.name),
            "original_table_sha256": sha256_bytes(ORIGINAL_04.read_bytes()) if ORIGINAL_04.exists() else None,
        },
        "summary": {
            "total_rows": total_rows,
            "expected_total_rows": EXPECTED_TOTAL_ROWS,
            "original_rows_m01_m37": len(original_ids_found),
            "added_scope_identity_rows": 2,
            "added_gate_rows": gate_rows_found,
            "six_columns_required_cells": total_rows * 6,
            "six_column_empty_count": six_empty_cells,
            "six_column_nonempty_count": total_rows * 6 - six_empty_cells,
            "rows_with_any_six_column_empty": rows_with_six_empty,
            "required_field_empty_count": required_empty_cells,
            "duplicate_id_count": duplicate_id_count,
            "forbidden_placeholder_count": len(forbidden_hits),
            "original_37_found": len(original_ids_found),
            "original_37_missing": len(original_ids_missing),
            "original_12_contradictions_covered": len(covered_original_contradictions),
            "conflicts_total": len(EXPECTED_CONFLICTS),
            "conflicts_resolved_present": sum(1 for c in conflicts_json if c["solved_in_vnext"]),
            "gate_rows_found": gate_rows_found,
            "gate_named_topics_covered": gate_topics_covered,
            "gate_named_topics_total": len(GATE_TOPICS),
        },
        "checks": checks,
        "errors": errors,
        "details": {
            "duplicate_ids": duplicates,
            "malformed_row_count": len(malformed),
            "original_ids_missing": original_ids_missing,
            "required_empty_details": required_empty_details,
            "forbidden_hits": forbidden_hits,
            "invalid_owner_states": invalid_owner,
            "invalid_closure_statuses": invalid_closure,
            "original_contradictions_missing": original_contradictions_missing,
            "group_counts": grouped_counts,
            "owner_acceptance_state_counts": owner_counts,
            "closure_status_counts": closure_counts,
        },
        "gate_topic_coverage": {
            topic: {"threshold_id": v["threshold_id"], "present": v["present"]}
            for topic, v in gate_topic_json.items()
        },
        "gap_conflict_reconciliation": {
            "description": "M-ID (M01-M37) -> 是否已解、如何解；另含 15 組衝突 before→after 與 GATE 主題對照。runtime_met=null 表示 Gen1 尚未量測，非 PASS。",
            "conflicts": conflicts_json,
            "m_ids": m_recon_json,
        },
    }

    OUT_PATH.write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(
        f"RESULT={output['result']} rows={total_rows} "
        f"six_empty={six_empty_cells} duplicate_id={duplicate_id_count} "
        f"original37={len(original_ids_found)}/37 conflicts="
        f"{sum(1 for c in conflicts_json if c['solved_in_vnext'])}/{len(EXPECTED_CONFLICTS)} "
        f"gate_topics={gate_topics_covered}/{len(GATE_TOPICS)}"
    )
    if not passed:
        failed = [k for k, v in checks.items() if not v]
        print("FAILED_CHECKS=" + ",".join(failed))
        if errors:
            print("ERRORS=" + " | ".join(errors))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
