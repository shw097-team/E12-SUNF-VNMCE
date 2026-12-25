from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
WORKSPACE = ROOT.parent.parent

SUNF_BASE = WORKSPACE / "AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24" / "deliverables" / "SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md"
E12_BASE = REPO / "e12-cre-kaf-blueprint-2026-12-25" / "deliverables" / "E12-CRE × E12-KAF_工程整合藍圖.md"
SUNF_ANNEX = ROOT / "deliverables" / "remediation" / "SUNF_v4_REMEDIATION_ANNEX.md"
E12_ANNEX = ROOT / "deliverables" / "remediation" / "E12_v2_REMEDIATION_ANNEX.md"
TOOL_REGISTER = ROOT / "deliverables" / "remediation" / "TOOL_REGISTER.md"
SUNF_OUT = ROOT / "deliverables" / "SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md"
E12_OUT = ROOT / "deliverables" / "E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md"


def replace_required(text: str, old: str, new: str) -> str:
    if old not in text:
        raise SystemExit(f"REQUIRED_REPLACEMENT_NOT_FOUND: {old[:80]}")
    return text.replace(old, new)


def build_sunf() -> str:
    t = SUNF_BASE.read_text(encoding="utf-8")
    t = t.replace(
        "# SUNF-VNMCE V2.0-HMGF_工程整合藍圖\n",
        "# SUNF-VNMCE V2.0-HMGF_工程整合藍圖（v4.0-global-audit-remediated）\n\n"
        "> **GLOBAL AUDIT REMEDIATION EDITION**：本版為 2026-12-25 全域審查的可加性修補版，normative annex 見本檔末尾；v3 原檔 bytes 保留唯讀。所有本地驗證仍限 `TEST_ENV_ONLY / CANDIDATE / HOLD`；不得把本版當 Owner ACK、formal qualification、J5、host attestation 或 production release。\n",
        1,
    )
    t = replace_required(
        t,
        "**Holonic Manifold Native Architecture｜v3.0-upgraded-repair（AES 功能承接 × V5.5 lineage × Ontology-first clean-room）**",
        "**Holonic Manifold Native Architecture｜v4.0-global-audit-remediated（v3 base × 全域原意保真／契約／工具／回歸修補）**",
    )
    # Update mutable tool row and add explicit LF variant / full-stack versions.
    t = t.replace("266f35a8…", "0b37a6ee…（OFFICIAL_LF；266f35a8… 為 prior observation）")
    old_row_start = "| 本地工具鏈 |"
    lines = t.splitlines()
    replaced = False
    for i, line in enumerate(lines):
        if line.startswith(old_row_start):
            lines[i] = (
                "| 本地工具鏈 | AES `1.0.0`／AMBP `2026.12.23-r14`（bundle `3bfb9bf0…`）＋ CKRS `0.7.0`（official LF tree `0b37a6ee…`；prior split/LF observations 只作 lineage）＋ Blueprint Compiler `0.5.0`＋ FDE Stack `0.4.0`；doctor `ok=true`；live binding `VERIFIED_READBACK`；全部 local `TEST_ENV_ONLY` |"
            )
            replaced = True
            break
    if not replaced:
        raise SystemExit("SUNF_TOOLCHAIN_ROW_NOT_FOUND")
    t = "\n".join(lines) + "\n"
    t = t.replace("完整功能原意", "功能原意（v4 修正：LOCAL_PARTIAL；正式承接仍 CANDIDATE_OWNER_HOLD）")
    overlay = """
## 0.4｜Global Audit Remediation Overlay（v4 前言，normative）

本 v4 版為 v3 的同法位候選升級，不覆寫 v3 原檔；若本文與 v3 有衝突，本文及末尾 `GLOBAL AUDIT REMEDIATION ANNEX` 優先（仍低於 Owner 新 ADR 與上位討論）。本輪已修補：AuthoritySupersessionClause 仍 `CANDIDATE_OWNER_HOLD`、不自我宣告取代上位；SUNDF 七狀態、SUNMF 七路徑、QRAE 六條件、HFP×TY-UFP、L2 七責任、DCL 九欄、BoundaryMap 七欄、Semantic Topology JIT 七集合、QF01–08、Cell Forge 訓練隔離、20 ADR reconciliation、PCRO 四狀態、HJ-CTEP 六責任、32 飛輪、Janus 三面；SUNF 16 契約／24 不變量逐項 traceability；Release 6 conjunct/no_blocking_cr/no_stale；LKG digest/revoke；167 項工具具名；live toolchain verification；source reverse/numeric ledger。
"""
    t = replace_required(t, "## 0. 執行裁決（Executive Decision）", overlay + "\n" + "## 0. 執行裁決（Executive Decision）")
    t += "\n\n# GLOBAL AUDIT REMEDIATION ANNEX（NORMATIVE OVERLAY）\n\n" + SUNF_ANNEX.read_text(encoding="utf-8")
    t += "\n\n# TOOL / TECHNOLOGY / WORKFLOW / OPEN-SOURCE REGISTER（NORMATIVE APPENDIX）\n\n" + TOOL_REGISTER.read_text(encoding="utf-8")
    return t


def build_e12() -> str:
    t = E12_BASE.read_text(encoding="utf-8")
    t = replace_required(
        t,
        "# E12-CRE × E12-KAF_工程整合藍圖\n",
        "# E12-CRE × E12-KAF_工程整合藍圖（v2.0-global-audit-remediated）\n\n"
        "> **GLOBAL AUDIT REMEDIATION EDITION**：本版為 2026-12-25 全域審查的可加性修補版，normative annex 見本檔末尾；v1.0.0-candidate 原檔 bytes 保留唯讀。所有本地驗證仍限 `TEST_ENV_ONLY / CANDIDATE / HOLD`。\n",
    )
    t = replace_required(
        t,
        "**版本**：`v1.0.0-candidate / session 2026-12-25`",
        "**版本**：`v2.0-global-audit-remediated / session 2026-12-25`（additive over v1.0.0-candidate）",
    )
    t = replace_required(
        t,
        "**Mission**：`e12-cre-kaf-blueprint-20261225`｜**Goal**：`G-E12-CRE-KAF-BLUEPRINT-20261225`｜**Plan**：`P-E12-CRE-KAF-BLUEPRINT`",
        "**Mission**：`e12-sunf-global-audit-20261225`｜**Goal**：`G-E12-SUNF-GLOBAL-AUDIT-REMEDIATION-20261225`｜**Plan**：`P-E12-SUNF-GLOBAL-AUDIT`（繼承 base session `G-E12-CRE-KAF-BLUEPRINT-20261225`）",
    )
    t = t.replace("state=SUPPORT_ONLY", "state=CANDIDATE，disposition=SUPPORT_ONLY")
    t = t.replace("state=QUARANTINED_CANDIDATE", "state=CANDIDATE，disposition=QUARANTINED")
    t = t.replace("| 83 | 723,040 |", "| 82 | 723,040（v1 83 為 drift 已更正） |")
    t = t.replace("25df2984…", "0b37a6ee…（OFFICIAL_LF；25df2984… 為 split CRLF prior observation）")
    t = replace_required(
        t,
        "本藍圖不宣稱這 16 項已全量機讀落地；現行 v3 JSON Schema 是 13 definitions，16→schema 映射仍列 CR-KAF-06。",
        "v1 原稿不宣稱這 16 項已全量機讀落地；v2 已建立逐項 traceability（見 `sunf-16-contract-traceability.json`），但實作／正式凍結仍列 CR-KAF-06（HOLD），不得以映射表冒充已落地。",
    )
    t = replace_required(
        t,
        "任一缺即 `INSUFFICIENT_BRIDGE`。IR0–IR2 的正式名稱與欄位在 Owner 凍結前標 `HOLD`",
        "任一缺即 `INSUFFICIENT_BRIDGE`；v2 另補 `approved_bridge` 與 CP/TP/TNI 子證（R-E12-07）。IR0–IR2 的正式名稱與欄位在 Owner 凍結前標 `HOLD`",
    )
    overlay = """
### 0.5｜Global Audit Remediation Overlay（v2 前言，normative）

本 v2 版為 v1.0.0-candidate 的同法位候選升級，不覆寫 v1 原檔；若本文與 v1 有衝突，本文及末尾 `GLOBAL AUDIT REMEDIATION ANNEX` 優先（仍低於 Owner 新 ADR 與上位討論）。本輪已新增：18 definitions／18 examples contract v2；canonical envelope 欄位；strict TypedEdge、Handoff v2、EffectIntent/AttemptRecord/EffectReceipt v2、ExecutionGrant、ResearchDecision；state 與 disposition 分離；IR4 CP/TP/TNI；Navigator span disposition；AFC multi-to-multi；167 項工具矩陣；AuthoritySupersessionClause CANDIDATE_OWNER_HOLD。
"""
    t = replace_required(t, "## 01｜原始意圖、設計／升級原意、需求痛點、功能定位與技術選型", overlay + "\n" + "## 01｜原始意圖、設計／升級原意、需求痛點、功能定位與技術選型")
    t += "\n\n# GLOBAL AUDIT REMEDIATION ANNEX（NORMATIVE OVERLAY）\n\n" + E12_ANNEX.read_text(encoding="utf-8")
    t += "\n\n# TOOL / TECHNOLOGY / WORKFLOW / OPEN-SOURCE REGISTER（NORMATIVE APPENDIX）\n\n" + TOOL_REGISTER.read_text(encoding="utf-8")
    return t


def main() -> int:
    SUNF_OUT.parent.mkdir(parents=True, exist_ok=True)
    SUNF_OUT.write_text(build_sunf(), encoding="utf-8")
    E12_OUT.write_text(build_e12(), encoding="utf-8")
    print(f"sunf_v4={SUNF_OUT.stat().st_size} bytes, e12_v2={E12_OUT.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
