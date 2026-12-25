from __future__ import annotations

import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "research" / "lanes" / "toolchain" / "tool_selection_matrix.json"
OUT = ROOT / "deliverables" / "remediation" / "tool-technology-coverage-matrix.json"
OUT_MD = ROOT / "deliverables" / "remediation" / "TOOL_REGISTER.md"

STATUS_MAP = {
    "ADOPT": "ADAPT_CANDIDATE",
    "ADAPT": "ADAPT_CANDIDATE",
    "CANDIDATE": "CONDITIONAL_CANDIDATE",
    "HOLD": "EXPERIMENTAL_HOLD",
    "NOT_RUN": "NOT_RUN",
    "REJECT": "REJECT_AS_CORE",
    "SUPPORT_ONLY": "SUPPORT_ONLY",
}
ANTI_MAP = {
    "PRESERVED": "PRESERVED",
    "NAME_ONLY": "NAME_ONLY_REPAIRED",
    "OMITTED": "OMITTED_REPAIRED",
    "DOWNGRADED": "DOWNGRADED_REPAIRED",
    "OVERCLAIMED": "OVERCLAIM_REPAIRED",
}


def main() -> int:
    src = json.loads(LANE.read_text(encoding="utf-8"))
    rows = src["rows"]
    out_rows = []
    for r in rows:
        mapped_status = STATUS_MAP.get(r["status"], "CONDITIONAL_CANDIDATE")
        mapped_anti = ANTI_MAP.get(r["anti_downgrade"], "PRESERVED")
        out_rows.append(
            {
                "term": r["name"],
                "item_id": r.get("item_id"),
                "category": r.get("category"),
                "source_locator": r.get("source_locator"),
                "role": r.get("role_in_source"),
                "sunf_v4_status": mapped_status,
                "e12_v2_status": mapped_status,
                "status": mapped_status,
                "anti_downgrade": mapped_anti,
                "owner_gate_required": True,
                "source_disposition": r.get("status"),
                "source_anti_downgrade": r.get("anti_downgrade"),
                "named_in_sunf_v3": r.get("named_in_sunf_v3"),
                "named_in_e12_blueprint": r.get("named_in_e12_blueprint"),
                "sunf_v3_locator": r.get("sunf_v3_locator"),
                "e12_locator": r.get("e12_locator"),
                "remediated_named_in": ["SUNF_V4_GLOBAL_AUDIT_TOOL_REGISTER", "E12_V2_GLOBAL_AUDIT_TOOL_REGISTER"],
                "repair": r.get("repair"),
                "residual_hold": r.get("residual_hold"),
            }
        )
    counts = collections.Counter(x["status"] for x in out_rows)
    anti_counts = collections.Counter(x["anti_downgrade"] for x in out_rows)
    matrix = {
        "schema_version": 1,
        "kind": "TOOL_TECHNOLOGY_COVERAGE_MATRIX",
        "claim_scope": "TEST_ENV_ONLY",
        "purpose": "已將來源實際具名的 167 個工具、技術、工作流、開源項目及架構構件全數具名納入 remediated 兩份藍圖；狀態為治理處置，不代表已安裝、已合格或已實跑。",
        "status_legend": {
            "REQUIRED_LOCAL": "本輪已實際使用、可重算的 local 工具；仍限 TEST_ENV_ONLY",
            "ADAPT_CANDIDATE": "來源 ADOPT/ADAPT 方法，列為候選接線；需 TRC／版本／權利／Owner scope",
            "CONDITIONAL_CANDIDATE": "條件式候選；只在特定問題型別與 Owner scope 下啟用",
            "SUPPORT_ONLY": "只作參考、方法供體或反證背景，不作核心依賴",
            "RESEARCH_EVIDENCE_ONLY": "外部研究／benchmark 證據，不作產品或已實測主張",
            "EXPERIMENTAL_HOLD": "實驗性／維護狀態不足或尚未核准，維持 HOLD",
            "NOT_RUN": "只登錄，未執行或未測試",
            "REJECT_AS_CORE": "不選作核心或預設依賴；保留反例與歷史紀錄",
        },
        "anti_downgrade_legend": {
            "PRESERVED": "來源具名且角色與邊界保留",
            "NAME_ONLY_REPAIRED": "原為名稱但無責任/退出；本輪補入責任、狀態與 gate",
            "OMITTED_REPAIRED": "原藍圖漏列；本輪已具名並另列狀態/退出",
            "DOWNGRADED_REPAIRED": "原責任被弱化；本輪補回責任與禁止越界",
            "OVERCLAIM_REPAIRED": "原狀態高於證據；本輪降回候選/HOLD 或明示拒絕",
        },
        "summary": {
            "total_rows": len(out_rows),
            "by_status": dict(sorted(counts.items())),
            "by_anti_downgrade": dict(sorted(anti_counts.items())),
            "original_named_in_sunf_v3": sum(1 for x in out_rows if x.get("named_in_sunf_v3") is True),
            "original_named_in_e12_blueprint": sum(1 for x in out_rows if x.get("named_in_e12_blueprint") is True),
            "remediated_named_in_both": len(out_rows),
        },
        "tools": out_rows,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(matrix, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# TOOL_REGISTER｜具名工具、技術、工作流與開源項目全量承接表",
        "",
        f"> 共 {len(out_rows)} 項；來源為 `research/lanes/toolchain/tool_selection_matrix.json`（E12 討論＋SUNF/canonical＋下位來源實際具名者，未添加 Polars）。",
        "> 本表全部列入 SUNF v4 與 E12 v2 的 normative remediation annex；狀態只為治理處置，非已安裝／已 qualification。",
        "",
        "| # | 名稱 | 類別 | 治理狀態 | 防降級判定 | 原 SUNF v3 具名 | 原 E12 v1 具名 | 來源定位 |",
        "|---:|---|---|---|---|---|---|---|",
    ]
    for i, x in enumerate(out_rows, 1):
        term = str(x["term"]).replace("|", "\\|")
        loc = str(x.get("source_locator") or "").replace("|", "\\|")
        lines.append(
            f"| {i} | `{term}` | {x['category']} | `{x['status']}` | `{x['anti_downgrade']}` | {x.get('named_in_sunf_v3')} | {x.get('named_in_e12_blueprint')} | {loc} |"
        )
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(out_rows), "summary": matrix["summary"], "matrix": str(OUT), "register": str(OUT_MD)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
