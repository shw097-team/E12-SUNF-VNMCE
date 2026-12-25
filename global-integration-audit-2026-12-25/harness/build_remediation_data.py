from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent.parent
REPO = ROOT.parent


def write(rel: str, obj) -> None:
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def file_facts(path: Path, rel_token: str | None = None) -> dict:
    b = path.read_bytes()
    return {
        "path": rel_token or path.as_posix(),
        "bytes": len(b),
        "lines": len(b.decode("utf-8-sig", errors="replace").splitlines()),
        "sha256": hashlib.sha256(b).hexdigest(),
    }


def walk_files_ext(root: Path) -> list[tuple[str, int]]:
    """Count files/bytes including Windows long paths (>260 chars)."""
    if not root.is_dir():
        return []
    start = str(root.resolve())
    if os.name == "nt":
        start = "\\\\?\\" + start
    out: list[tuple[str, int]] = []
    for dirpath, _dirnames, filenames in os.walk(start):
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            try:
                out.append((p, os.path.getsize(p)))
            except OSError:
                pass
    return out


def build_numeric_ledger() -> dict:
    src = WORKSPACE / "source"
    sf = [p for p in src.rglob("*") if p.is_file()]
    shas = {hashlib.sha256(p.read_bytes()).hexdigest() for p in sf}
    gu = WORKSPACE / "AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23"
    gf = [p for p in gu.rglob("*") if p.is_file()]
    hy = WORKSPACE / "E12-CRE_Workspace" / "HY-LTK_Workspace"
    hf = walk_files_ext(hy)
    db = WORKSPACE / "資料庫" / "SWNF GENIE"
    df = walk_files_ext(db)
    sw = WORKSPACE / "SUNF-VNMCE V2.0-HMGF_Workspace"
    wf = walk_files_ext(sw)
    docs = {
        "canonical_plan": WORKSPACE / "AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23" / "deliverables" / "exports" / "CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md",
        "sunf_v3_blueprint": WORKSPACE / "AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24" / "deliverables" / "SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md",
        "e12_v1_blueprint": REPO / "e12-cre-kaf-blueprint-2026-12-25" / "deliverables" / "E12-CRE × E12-KAF_工程整合藍圖.md",
        "e12_v2_blueprint": ROOT / "deliverables" / "E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md",
        "sunf_v4_blueprint": ROOT / "deliverables" / "SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md",
    }
    doc_facts = {k: file_facts(v, v.relative_to(WORKSPACE).as_posix()) for k, v in docs.items() if v.is_file()}
    return {
        "schema_version": 1,
        "kind": "NUMERIC_LEDGER",
        "as_of": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "claim_scope": "TEST_ENV_ONLY",
        "source": {"files": len(sf), "bytes": sum(p.stat().st_size for p in sf), "unique_sha256": len(shas), "note": "65 physical files / 64 unique SHA; one exact duplicate path."},
        "global_upgrade_run": {"files": len(gf), "bytes": sum(p.stat().st_size for p in gf), "note": "E12 v1 wrote 83 by drift; recomputed 82."},
        "hy_workspace": {"files": len(hf), "bytes": sum(b for _, b in hf), "walk": "extended_length_prefix"},
        "database_swngenie": {"files": len(df), "bytes": sum(b for _, b in df), "walk": "extended_length_prefix"},
        "sunf_workspace": {"files": len(wf), "bytes": sum(b for _, b in wf), "walk": "extended_length_prefix"},
        "documents": doc_facts,
        "known_historical_values": {
            "canonical_plan_source_files_at_2026-12-24": 64,
            "e12_v1_global_upgrade_files_typo": 83,
            "ckrs_tree_prior_observations": ["266f35a8… (v3 official/split lineage)", "25df2984… (E12 v1 split workspace CRLF)", "0b37a6ee… (this run official LF cache)"],
        },
    }


def build_requirements() -> None:
    goals = [
        ("G-GAUD-01", "原文原意、上位法位與權威承接保真"),
        ("G-GAUD-02", "完整 gap discovery、RCA 與統一 ledger"),
        ("G-GAUD-03", "契約、schema 與 harness 修補並可拒錯"),
        ("G-GAUD-04", "工具、技術、選型、工作流、開源項目具名與防降級"),
        ("G-GAUD-05", "跨文件追溯、數字、引用與 snapshot drift 控制"),
        ("G-GAUD-06", "破壞性缺漏、來源反向與回歸驗收"),
        ("G-GAUD-07", "成熟度、殘餘 HOLD 與 no-overclaim 治理"),
        ("G-GAUD-08", "可重算交付 manifest、Git 出版與外部接手"),
    ]
    wps = [
        ("AUD-W00", [], "control/toolchain/snapshot", ["control/", "assurance/toolchain/"], "Goal/Plan/TASKS、四工具鏈收據、source snapshot、numeric ledger", "保留歷史；不覆寫舊 RUN"),
        ("AUD-W01", ["AUD-W00"], "canonical/SUNF lanes", ["research/lanes/canonical_contract/", "research/lanes/sunf_intent/"], "9+17 gaps、claims、source locator 全命中", "保留 raw lane，不改 canonical"),
        ("AUD-W02", ["AUD-W00"], "E12/lower/tool lanes", ["research/lanes/e12_intent/", "research/lanes/lower_lineage/", "research/lanes/toolchain/"], "23+12+8 gaps、167-row tool matrix、claims", "保留 raw lane，不改 canonical"),
        ("AUD-W03", ["AUD-W00"], "redteam/source reverse lane", ["research/lanes/redteam_gap/"], "29 gaps、47 mutations、source reverse audit", "保留 raw lane；不執行來源程式"),
        ("AUD-W04", ["AUD-W01", "AUD-W02", "AUD-W03"], "unified gap ledger & RCA", ["deliverables/GLOBAL_INTEGRATION_AUDIT_REPORT.md", "deliverables/RCA.md", "deliverables/GAP_REMEDIATION_LEDGER.json"], "98 raw gaps 全有 disposition、RCA、oracle、residual hold", "由 lane outputs 重建 ledger"),
        ("AUD-W05", ["AUD-W04"], "SUNF v4 remediation", ["deliverables/remediation/SUNF_v4_REMEDIATION_ANNEX.md", "deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md"], "v4 additive edition 完整承接 A0–A22 修補且不覆寫 v3", "回退 v3 原檔，保留 v4 草稿為 raw"),
        ("AUD-W06", ["AUD-W04"], "E12 v2 remediation", ["deliverables/remediation/E12_v2_REMEDIATION_ANNEX.md", "deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md"], "v2 additive edition 承接 R-E12-01..25 且不覆寫 v1", "回退 v1 原檔，保留 v2 草稿為 raw"),
        ("AUD-W07", ["AUD-W04"], "strict contract v2", ["deliverables/contracts/e12-cre-kaf-integration-contract-v2.schema.json", "deliverables/contracts/examples-v2/"], "18 definitions／18 valid examples、negative tests", "保留 v1 legacy schema，不交易至 production"),
        ("AUD-W08", ["AUD-W04"], "traceability & tool matrix", ["deliverables/remediation/tool-technology-coverage-matrix.json", "deliverables/remediation/TOOL_REGISTER.md", "deliverables/remediation/sunf-16-contract-traceability.json", "deliverables/remediation/sunf-24-invariant-traceability.json"], "167 tools 具名、16 contracts/24 invariants 完整映射", "保留原始清單與 HOLD 狀態"),
        ("AUD-W09", ["AUD-W05", "AUD-W06", "AUD-W07", "AUD-W08"], "harness/tests/regression", ["harness/", "evidence/unit-tests-global-audit.txt"], "unittest、negative/destructive/source-reverse/cross-doc/verifier 全跑", "保留失敗 raw；退回受影響交付"),
        ("AUD-W10", ["AUD-W09"], "research report/manifest/JIT", ["research/research-report.md", "research/evidence-ledger.json", "research/report-audit.json", "research/delivery-manifest.json"], "CKRS strict audit 無 missing/unresolved、manifest verify ok、JIT COMPLETE", "由 sources/lanes 重建"),
        ("AUD-W11", ["AUD-W10"], "closeout/publish/handoff", ["README.md", "PLAN.md", "TASKS.md", "CLOSEOUT.md", "HANDOFF.md", "MANIFEST.json", "assurance/github/"], "fresh review、Git commit/push/readback、root additive index", "保留本地 git 歷史；不 force push"),
    ]
    wp_doc = {
        "schema_version": 1,
        "kind": "REMEDIATED_WORK_PACKAGE_DAG",
        "work_packages": [
            {
                "schema_version": 2, "kind": "WorkPackage", "wp_id": w[0], "phase": "NOW",
                "title": w[2], "depends_on": w[1], "exit_criteria": [w[4]],
                "rollback": w[5], "write_scope": w[3], "status": "PLANNED",
            }
            for w in wps
        ],
    }
    write("deliverables/remediation/work-packages-remediated.json", wp_doc)

    reqs = [
        ("REQ-GAUD-001", "以指定六層上位順位與 CANONICAL PLAN 骨架審查兩份藍圖，不得反轉或混同權威域。", "G-GAUD-01", "AUD-W04", "AC-GAUD-001"),
        ("REQ-GAUD-002", "AuthoritySupersessionClause 未經 Owner ADR 不得宣稱取代上位，legacy ECP/TQAEP 不得成第二 authority。", "G-GAUD-01", "AUD-W05", "AC-GAUD-002"),
        ("REQ-GAUD-003", "SUNF 討論原始意圖七狀態、七路徑、QRAE、HFP/TY-UFP、DCL、PCRO 等不得遺失。", "G-GAUD-01", "AUD-W05", "AC-GAUD-003"),
        ("REQ-GAUD-004", "E12 討論 14 AES 能力、三向轉譯、科研四契約、AIKD、M01–M12、HY L01–L08 不得抽象或漏列。", "G-GAUD-01", "AUD-W06", "AC-GAUD-004"),
        ("REQ-GAUD-005", "所有 lane gaps 合併為單一 ledger，逐筆 disposition、root cause、oracle、residual hold。", "G-GAUD-02", "AUD-W04", "AC-GAUD-005"),
        ("REQ-GAUD-006", "E12 contract v2 對齊 SUNF v3 Handoff 並補齊 KAF envelope、TypedEdge、EffectIntent/Attempt/Receipt、ExecutionGrant。", "G-GAUD-03", "AUD-W07", "AC-GAUD-006"),
        ("REQ-GAUD-007", "四軸、IR4、Navigator、AFC、Maturity、Registry/Effect ledger 等硬 gate 需有正反例並真實執行。", "G-GAUD-03", "AUD-W09", "AC-GAUD-007"),
        ("REQ-GAUD-008", "SUNF 16 共同契約與 24 不變量逐項映射 owner/carrier/schema/gate/test/status；不得以名稱存在冒充實作。", "G-GAUD-03", "AUD-W08", "AC-GAUD-008"),
        ("REQ-GAUD-009", "全部來源具名工具、技術、選型、工作流、開源項目以 167-row matrix 具名並標狀態/防降級。", "G-GAUD-04", "AUD-W08", "AC-GAUD-009"),
        ("REQ-GAUD-010", "HQMCF namespace 使用 hqmcf-qfc-mcf；HY 使用合法 KAF state + disposition，private 不入庫。", "G-GAUD-04", "AUD-W06", "AC-GAUD-010"),
        ("REQ-GAUD-011", "文件數字、版本、tree digest、引用、snapshot 由 single numeric ledger／source reverse audit 重算。", "G-GAUD-05", "AUD-W08", "AC-GAUD-011"),
        ("REQ-GAUD-012", "Source reverse 檢查不得有 broken/out-of-range locator；舊 citation drift 要明確更正。", "G-GAUD-05", "AUD-W09", "AC-GAUD-012"),
        ("REQ-GAUD-013", "破壞性缺漏／47 redteam mutations 與跨文件回歸由 deterministic tests 與 verifier 檢出。", "G-GAUD-06", "AUD-W09", "AC-GAUD-013"),
        ("REQ-GAUD-014", "A0–A4／B0–B4 全 NOT_RUN；不得宣稱改善率、Owner ACK、formal qualification、J5、production release。", "G-GAUD-07", "AUD-W10", "AC-GAUD-014"),
        ("REQ-GAUD-015", "殘餘 runtime/Owner/rights/tool 實作缺口明列 OPEN_HOLD，不以文件修補冒充。", "G-GAUD-07", "AUD-W06", "AC-GAUD-015"),
        ("REQ-GAUD-016", "交付含可重跑 harness、CKRS strict report audit、delivery manifest、Git push 與 remote readback。", "G-GAUD-08", "AUD-W11", "AC-GAUD-016"),
    ]
    req_doc = {
        "schema_version": 1, "kind": "REMEDIATED_REQUIREMENTS",
        "requirements": [
            {
                "schema_version": 2, "kind": "Requirement", "req_id": rid, "statement": st,
                "priority": "P0", "source_refs": ["deliverables/GAP_REMEDIATION_LEDGER.json"],
                "acceptance_refs": [ac], "status": "CANDIDATE",
            }
            for rid, st, _, _, ac in reqs
        ],
    }
    trace = {
        "schema_version": 1, "kind": "REMEDIATED_INTENT_TRACEABILITY",
        "trace_rows": [
            {"req_id": rid, "goal_ids": [goal], "work_package_ids": [wp], "acceptance_refs": [ac], "status": "CANDIDATE"}
            for rid, _, goal, wp, ac in reqs
        ],
    }
    acceptance_items = [
        "six-layer hierarchy and canonical skeleton audited",
        "authority supersession clause is HOLD and legacy aliases cannot create parallel authority",
        "SUNF source-intent omissions restored",
        "E12 source-intent/tool omissions restored",
        "98 raw gaps have unified disposition",
        "contract v2 schema and examples validate",
        "deterministic gate tests reject destructive mutations",
        "16/24 traceability matrix complete and honest",
        "167-row tool matrix complete with anti-downgrade status",
        "HQMCF/HY namespace and state compatibility",
        "numeric ledger recomputable and citation locators valid",
        "source reverse audit has zero broken/unresolved",
        "regression/negative/source-reverse tests pass",
        "claim ceiling and NOT_RUN preserved",
        "OPEN_HOLD register exists with no false closure",
        "manifest/Git push/remote readback completed or honestly BLOCKED",
    ]
    acc_doc = {
        "schema_version": 1, "kind": "REMEDIATED_ACCEPTANCE_REGISTER",
        "acceptance": [
            {"acceptance_id": ac, "criterion": desc, "evidence_refs": ["assurance/global-audit-verify.json", "evidence/unit-tests-global-audit.txt"], "status": "LOCAL_TEST_ONLY"}
            for ac, desc in zip([f"AC-GAUD-{i:03d}" for i in range(1, 17)], acceptance_items)
        ],
    }
    write("deliverables/remediation/goals-remediated.json", {"schema_version": 1, "goals": [{"goal_id": g, "statement": s} for g, s in goals]})
    write("deliverables/remediation/requirements_remediated.json", req_doc)
    write("deliverables/remediation/intent-traceability-remediated.json", trace)
    write("deliverables/remediation/acceptance-register.json", acc_doc)


def build_adr_and_support() -> None:
    adr_domains = [
        ("AD01", "SUNF 原生 HMGF 化", ["ADR-BP-01", "ADR-BP-02"], "CANDIDATE"),
        ("AD02", "MHC 統一運算本體", ["ADR-BP-02", "ADR-BP-12"], "CANDIDATE"),
        ("AD03", "全尺度 Holon 相容契約", ["ADR-BP-02"], "CANDIDATE"),
        ("AD04", "角色、自治及組合正交", ["ADR-BP-12"], "CANDIDATE"),
        ("AD05", "TY-UFP／HFP 生成責任", ["ADR-BP-05"], "CANDIDATE"),
        ("AD06", "HJ-CTEP 時序責任", ["ADR-BP-05"], "CANDIDATE"),
        ("AD07", "SUNDF 唯一正式狀態權威", ["U-ADR-04"], "CANDIDATE"),
        ("AD08", "SUNMF 模型與身分分離", ["ADR-BP-12"], "CANDIDATE"),
        ("AD09", "混合數學運算剖面", ["ADR-BP-05"], "CANDIDATE"),
        ("AD10", "Boundary／Sheaf 相容性", ["ADR-BP-05"], "CANDIDATE"),
        ("AD11", "動態 Holarchy／DCL", ["ADR-BP-02"], "CANDIDATE"),
        ("AD12", "Semantic Topology JIT", ["ADR-BP-05"], "CANDIDATE"),
        ("AD13", "QFC 八功能族繼承", ["ADR-BP-08"], "CANDIDATE"),
        ("AD14", "VNMCE 硬性共同約束", ["U-ADR-01"], "CANDIDATE"),
        ("AD15", "ONE ECP／Native PEP", ["ASC-SUNF-E12-001"], "OWNER_HOLD_AUTHORITY"),
        ("AD16", "PER／Re-charting", ["ADR-BP-02"], "CANDIDATE"),
        ("AD17", "Cell Forge／受治理演化", ["ADR-BP-08"], "CANDIDATE"),
        ("AD18", "CTFE D0-D7 及 11+1", ["ADR-BP-05"], "CANDIDATE"),
        ("AD19", "AES／FDE 施工權威", ["U-ADR-03", "ASC-SUNF-E12-001"], "OWNER_HOLD_AUTHORITY"),
        ("AD20", "獨立驗收、增量遷移、LKG", ["ASC-SUNF-E12-001"], "OWNER_HOLD_AUTHORITY"),
    ]
    write(
        "deliverables/remediation/CANONICAL_ADR_RECONCILIATION.json",
        {
            "schema_version": 1, "kind": "CANONICAL_ADR_RECONCILIATION",
            "source": "source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860",
            "note": "20 ADR domains are reconciliation classes, not new competing ADRs; authority-affecting AD15/AD19/AD20 remain OWNER_HOLD.",
            "domains": [
                {
                    "domain": d, "decision": t,
                    "derived_from": ["source/SUNF-VNMCE V2.0-HMGF_討論.md:14824-14860"],
                    "reconciles_to": refs, "status": st,
                    "owner": "OWNER" if st.startswith("OWNER") else "MAIN_CANDIDATE",
                    "supersedes": [],
                }
                for d, t, refs, st in adr_domains
            ],
        },
    )

    clause = {
        "schema_version": 1,
        "clause_id": "ASC-SUNF-E12-001",
        "scope_class": "RUNTIME_EFFECT",
        "superseded_refs": [
            "CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:22",
            "CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:234-235",
            "CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:252",
            "CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:315",
            "source/SUNF-VNMCE V2.0-HMGF_討論.md:13515",
            "source/SUNF-VNMCE V2.0-HMGF_討論.md:13519",
            "source/SUNF-VNMCE V2.0-HMGF_討論.md:14669",
        ],
        "superseding_authority": "AES",
        "legacy_aliases": ["ONE ECP", "Native PEP", "ONE TQAEP"],
        "allowed_locations": ["APPENDIX_B", "ADAPTER", "HISTORY_EVIDENCE_ONLY"],
        "ratifier": "OWNER_ADR",
        "effective_from": "HOLD",
        "status": "CANDIDATE_OWNER_HOLD",
        "declared_effect": "CANDIDATE_PROJECTION_ONLY",
        "parallel_authority_allowed": False,
        "single_writer_required": True,
        "fail_closed_code": "AUTHORITY_UNRATIFIED_HOLD",
        "notes": "AES-EAG/IAG are candidate functional projections; no formal supersession until Owner ADR and runtime evidence. No second grant/ledger/terminal/issuer.",
    }
    write("deliverables/remediation/AUTHORITY_SUPERSESSION_CLAUSE.json", clause)

    # 32 flywheel perspectives, 8 responsibility domains (source lines 14284-14302).
    domains = {
        "G1": ("生成", ["任務解構", "能力導航", "JIT", "Forge"]),
        "G2": ("認知", ["Self-Core", "Chart 適應", "認知成熟"]),
        "G3": ("因果", ["預測校準", "風險預防", "效果對帳"]),
        "G4": ("拓撲", ["Holon 組合", "Janus", "Stigmergy", "動態中心", "邊界對齊", "Sheaf", "Adaptive Cover"]),
        "G5": ("修復", ["RCA", "RSI", "Re-charting", "降級復原"]),
        "G6": ("價值", ["資源循環", "互惠", "治理簡化", "邊界治理"]),
        "G7": ("能力", ["Skill 蒸餾", "模型蒸餾", "跨尺度蒸餾", "解組及重組"]),
        "G8": ("科研", ["知識累積", "架構演化", "CTFE 回流"]),
    }
    flywheels = []
    idx = 0
    for domain, (label, names) in domains.items():
        for name in names:
            idx += 1
            flywheels.append(
                {
                    "id": f"HF-{idx:02d}", "domain": domain, "domain_label": label, "perspective": name,
                    "trigger": "bounded event/owner scope", "input": "typed evidence/state", "output": "candidate improvement",
                    "resource_cap": "per-run budget; no unbounded loop", "stop": "budget exhausted, acceptance reached, or UNKNOWN/HOLD",
                    "benefit": "NOT_MEASURED", "negative_feedback": "counterevidence/stale/revoke triggers stop or downgrade",
                    "qualification": "CANDIDATE/HOLD; independent review required", "status": "NOT_RUN",
                }
            )
    write(
        "deliverables/remediation/FLYWHEEL_REGISTRY.json",
        {
            "schema_version": 1, "kind": "FLYWHEEL_REGISTRY_REMEDIATION",
            "source": "source/SUNF-VNMCE V2.0-HMGF_討論.md:14284-14302",
            "domains": {k: {"label": v[0], "count": len(v[1])} for k, v in domains.items()},
            "perspectives_total": len(flywheels),
            "perspectives": flywheels,
            "legacy_sunf_14": [{"id": f"SUNF-FLY-{i:02d}", "mapping": "PENDING_SOURCE_EXTRACTION_HOLD", "status": "HOLD"} for i in range(1, 15)],
            "net_gain": "NOT_MEASURED",
        },
    )

    external = [
        ("ARIS", "source/E12-CRE V2.0 x E12-KAF_討論.md:1979-2034", "research workflow/method donor", "research method inspiration", "cannot prove this project's performance or correctness", "RESEARCH_EVIDENCE_ONLY / NOT_RUN"),
        ("SuperARIS", "source/E12-CRE V2.0 x E12-KAF_討論.md:2034-2049", "research workflow", "workflow patterns", "no benchmark transfer", "RESEARCH_EVIDENCE_ONLY / NOT_RUN"),
        ("Lab-Games", "source/E12-CRE V2.0 x E12-KAF_討論.md:2098-2111", "mechanism discovery", "evaluation design caution", "not our experiment", "RESEARCH_EVIDENCE_ONLY / NOT_RUN"),
        ("PhysClosureBench", "source/E12-CRE V2.0 x E12-KAF_討論.md:2112-2123", "research closure benchmark", "distinguish local success vs closure", "not our benchmark", "RESEARCH_EVIDENCE_ONLY / NOT_RUN"),
        ("OpenAI research-supervision evidence", "source/E12-CRE V2.0 x E12-KAF_討論.md:2066-2081", "risk evidence", "human oversight/closure cautions", "no causal proof for our system", "RESEARCH_EVIDENCE_ONLY / NOT_RUN"),
        ("Jaynes bicameral/global history hypotheses", "source/SUNF-VNMCE V2.0-HMGF_討論.md:5488-5630", "historical hypothesis with boundaries", "method caution/alternative framing", "cannot establish global synchronized evolution or AI consciousness transfer", "SUPPORT_ONLY / NOT_RUN"),
    ]
    write(
        "deliverables/remediation/EXTERNAL_RESEARCH_LEDGER.json",
        {
            "schema_version": 1, "kind": "EXTERNAL_RESEARCH_NONCLAIMS_LEDGER",
            "items": [
                {"name": n, "source_locator": loc, "role": role, "can_support": cs, "cannot_support": cn, "status": st}
                for n, loc, role, cs, cn, st in external
            ],
            "note": "All external evidence is supplementary method/counterevidence; not retrieved or re-run in this local run.",
        },
    )

    modules = [
        ("M01", "Canonical Corpus", "Knowledge", "Data source refs / SourceSpan", "CRE-EVIDENCE", "AUD-W06"),
        ("M02", "Lexical Dictionary", "Knowledge", "knowledge / sense candidate", "CRE-SEMANTICS", "AUD-W06"),
        ("M03", "Semantic Ontology", "Knowledge", "knowledge / ontology", "CRE-SEMANTICS", "AUD-W06"),
        ("M04", "Relational Dictionary", "Knowledge", "TypedEdge/TypedRelation", "CRE-RELATIONS", "AUD-W06"),
        ("M05", "HPEI", "Data", "projection/source refs", "CRE-VIEW", "AUD-W06"),
        ("M06", "CTFE", "Algorithm", "CompileStageRecord", "CRE-COMPILER", "AUD-W06"),
        ("M07", "Function Dictionary", "Function", "Function contract/AFC", "CRE-AFC", "AUD-W06"),
        ("M08", "Architecture Mapping", "Knowledge", "ARC / architecture mapping", "CRE-ARCH", "AUD-W06"),
        ("M09", "Dynamics Dictionary", "Algorithm", "dynamics/QF/pattern", "CRE-DYNAMICS", "AUD-W06"),
        ("M10", "Evolution Dictionary", "Algorithm", "evolution candidate/ResearchDecision", "CRE-EVOLUTION", "AUD-W06"),
        ("M11", "Evidence & Conflict", "Knowledge", "CONFLICT/evidence challenge", "CRE-EVIDENCE", "AUD-W06"),
        ("M12", "Compilation & Assurance", "Code", "RECEIPT/Gate refs", "CRE-ASSURANCE", "AUD-W06"),
    ]
    kinds = [
        ("LEX", "Knowledge", "raw_surface/pos/sense_candidates/context/alternatives"),
        ("REL", "Knowledge+TypedEdge", "from/to/predicate/domain/range/guard/witness"),
        ("PAT", "Knowledge+Algorithm", "role_slots/io/non_applicable/negative_cases"),
        ("ARC", "Knowledge+ArchitectureMapping", "owner/contract/revision/route/losses/ADR/test"),
        ("IR", "CompileStageRecord", "HPEI/stage/source/sense/assumptions/pre_post/invariant"),
        ("AFC", "AfcCandidate", "ir_ref/domain/algorithm/function/code/cases/receipts"),
        ("CONFLICT", "KafRecordEnvelope(knowledge,CONFLICTED)", "alternatives/scope/challenge/adjudicator/resolution"),
        ("RECEIPT", "External gate receipt ref", "gate_id/exact_inputs/oracle/subject/issuer/raw/independent/result"),
    ]
    write(
        "deliverables/remediation/M01_M12_MAPPING.json",
        {
            "schema_version": 1, "kind": "M01_M12_AND_RECORD_KIND_MAPPING",
            "source": "source/12-EDD_12經統一工程解碼字典_藍圖.md:130-175",
            "modules": [
                {"id": mid, "name": n, "facet": f, "carrier": c, "responsibility": r, "work_package": w}
                for mid, n, f, c, r, w in modules
            ],
            "record_kinds": [
                {"kind": k, "kaf_facet_or_subtype": f, "required_payload": p}
                for k, f, p in kinds
            ],
            "orphan_count": 0,
            "status": "MAPPING_ONLY_IMPLEMENTATION_NOT_RUN",
        },
    )

    profiles = {
        "schema_version": 1,
        "kind": "PROFILE_GATE_STATUS_REGISTER",
        "profiles": {
            "HY-LTK": {"status": "FAIL-CLOSED", "local_closeout": "LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED", "public_commit": "91a1148f093ce5afe959b9af3c01a02cff489910", "public_label": "PUBLIC_CANDIDATE_SYNCED (not L5)", "tests": "44 shape-only NOT_RUN", "records": {"baseline": 419, "delta": 161, "effective": 533, "revisions": 580}, "stale_patterns": [f"HY-PAT-{i:03d}" for i in range(1, 11)], "missing": ["owner_ratification", "source_truth", "flywheel_net_gain", "trusted_receipts"], "qualified": False},
            "hqmcf-qfc-mcf": {"status": "FAIL-CLOSED", "gates": {"G0": "ADJUDICATION_OPEN", "G1": "PASS_LOCAL_ONLY", "G2": "MISSING", "G3": "PARTIAL", "G4": "MISSING_NEW_THEOREM", "G5": "PARTIAL", "G6": "MISSING", "G7": "MISSING", "G8": "MISSING", "G9": "MISSING", "G10": "BLOCKED", "G11": "BLOCKED"}, "crs_open": [f"CR-V701-{i:03d}" for i in range(1, 6)] + ["CR-V701-720 OPEN"], "qfc_families": [f"QF{i:02d}" for i in range(1, 9)], "qualified": False},
        },
        "claim_scope": "TEST_ENV_ONLY",
    }
    write("deliverables/remediation/profile-gate-status-register.json", profiles)


def main() -> int:
    nl = build_numeric_ledger()
    write("research/numeric-ledger.json", nl)
    write(
        "research/session-inventory.json",
        {
            "schema_version": 1,
            "kind": "SESSION_INVENTORY_CURRENT_SNAPSHOT",
            "as_of": nl["as_of"],
            "claim_scope": "TEST_ENV_ONLY",
            "source": nl["source"],
            "global_upgrade_run": nl["global_upgrade_run"],
            "hy_workspace": nl["hy_workspace"],
            "database_swngenie": nl["database_swngenie"],
            "sunf_workspace": nl["sunf_workspace"],
            "note": "Recomputed with Windows extended-length prefix to include >260-char paths; naive rglob counted 2,409 files / 385,552,435 bytes for database; HY counted 5,796 files / 770,325,182 bytes in both walks; extended-prefix DB count 2,953 / 407,955,505 is the current denominator.",
        },
    )
    inv = json.loads((ROOT / "research" / "source-inventory.json").read_text(encoding="utf-8"))
    manifest_rels = {
        "source/SUNF-VNMCE V2.0-HMGF_討論.md",
        "source/E12-CRE V2.0 x E12-KAF_討論.md",
        "source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md",
        "source/12-EDD_12經統一工程解碼字典_藍圖.md",
        "source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md",
        "source/HQMCF-QFC V7.0-MCF_藍圖.md",
        "AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md",
    }
    write(
        "research/source-manifest.json",
        {
            "schema_version": 1,
            "kind": "SOURCE_MANIFEST",
            "as_of": nl["as_of"],
            "claim_scope": "TEST_ENV_ONLY",
            "files": [e for e in inv.get("files", []) if e.get("relative_path") in manifest_rels],
            "note": "Six core authority sources + CANONICAL PLAN; derived from the current authorized source inventory snapshot. Full 71-entry inventory is research/source-inventory.json.",
        },
    )
    build_requirements()
    build_adr_and_support()
    print(json.dumps({"ok": True, "numeric_ledger": "research/numeric-ledger.json", "session_inventory": "research/session-inventory.json", "requirements": 16, "work_packages": 12, "flywheel_perspectives": 32}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
