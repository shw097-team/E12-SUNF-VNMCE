from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canon(o) -> bytes:
    return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def main() -> int:
    bdir = ROOT / "bundle"
    packs = bdir / "packs"
    packs.mkdir(parents=True, exist_ok=True)
    e12 = ROOT / "deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md"
    sunf = ROOT / "deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md"
    wps = json.loads((ROOT / "deliverables/remediation/work-packages-remediated.json").read_text(encoding="utf-8"))["work_packages"]
    pack1 = """# PACK01｜意圖、權威與範圍

- 主契約骨架：CANONICAL PLAN v2.0-upgraded 00–05；上位六層法位不反轉。
- 本輪對 SUNF v3 與 E12 v1 做完整審查、RCA、修補、回歸與 fresh review。
- AuthoritySupersessionClause `ASC-SUNF-E12-001` 為 `CANDIDATE_OWNER_HOLD`；未經 Owner ADR，RUNTIME_EFFECT 全 HOLD，舊 ECP/TQAEP 只作 alias。
- Claim ceiling：`TEST_ENV_ONLY / CANDIDATE / HOLD / FAIL-CLOSED`；不宣稱 Owner ACK、formal qualification、J5、host attestation、production release。
"""
    pack2 = """# PACK02｜領域需求、缺口與原意

- 98 raw gaps：canonical 9／SUNF intent 17／E12 intent 23／lower lineage 12／toolchain 8／redteam 29。
- 68 closed in document/schema/local-harness scope；30 partial with explicit residual Owner/Runtime HOLD；98/98 有 remediation_refs、oracle、residual_hold。
- SUNF 補回 SUNDF 七狀態、SUNMF 七路徑、QRAE 六條件、HFP×TY-UFP、L2 七責任、DCL 九欄、BoundaryMap 七欄、ST-JIT 七交集、QF01–08、Cell Forge 訓練隔離、20 ADR、PCRO、HJ-CTEP、32 飛輪、Janus。
- E12 補回 14 AES 能力、AIKD、科研四契約、三向轉譯/四閉環、M01–M12、8 record kinds、HY L01–L08、Owner Operating Contract、Engineering Methods Collection、外部研究 ledger。
"""
    pack3 = """# PACK03｜架構、契約與工具選型

- contract v2：18 definitions／18 examples；KAF envelope metadata、TypedEdge、Handoff v2、EffectIntent/Attempt/Receipt v2、ExecutionGrant、ResearchDecision。
- strict gates：四軸 hard AND、IR4 approved bridge+CP/TP/TNI、Navigator span disposition、AFC multi-to-multi、RegistryLedger collision/stale、EffectLedger idempotency/UNKNOWN、Gate/Qualification/Release/LKG。
- 16 共同契約與 24 不變量逐項 traceability；12 事件 owner mapping；Release 6 conjunct + no_blocking_cr + no_stale。
- 167-row 工具/技術/選型/工作流/開源項目矩陣全數具名；狀態候選/HOLD/NOT_RUN；無 Polars 憑空加入；anti-downgrade 完整。
"""
    pack4 = """# PACK04｜施工 DAG、HARNESS、回歸與交接

- 12 WPs `AUD-W00..W11`，write_scope 互斥、DAG 無環；Main 唯一 canonical writer。
- 23 unittest tests PASS；47 redteam negative mutations 保留；global_audit_verify 全 checks 重算；CKRS strict report audit/locator 0 unresolved。
- 12 OPEN_HOLD：Owner/K0/Oracle/rights、RUNTIME_EFFECT authority、SUNF Runtime/readback/LKG、KAF product Registry、source rights/名冊、HY private/L3-L5、HQMCF/IR4、A0-A4/B0-B4、AAT-07/08、tool TRC、簽章/principal、external drift。
- 唯一下一步：Owner 另開 scope 並批准 ASC/S-ADR，先做 M3 唯讀垂直切片；不得由 local PASS 升格。
"""
    (packs / "PACK01.md").write_bytes(pack1.encode("utf-8"))
    (packs / "PACK02.md").write_bytes(pack2.encode("utf-8"))
    (packs / "PACK03.md").write_bytes(pack3.encode("utf-8"))
    (packs / "PACK04.md").write_bytes(pack4.encode("utf-8"))
    dag_lines = ["id\tphase\ttitle\tdepends_on\texpected\trollback\twrite_scope"]
    for w in wps:
        dag_lines.append(
            "\t".join(
                [
                    w["wp_id"], w["phase"], w["title"], ",".join(w["depends_on"]),
                    " | ".join(w["exit_criteria"]), w["rollback"], ",".join(w["write_scope"]),
                ]
            )
        )
    (bdir / "dag.tsv").write_bytes(("\n".join(dag_lines) + "\n").encode("utf-8"))
    member_paths = ["packs/PACK01.md", "packs/PACK02.md", "packs/PACK03.md", "packs/PACK04.md", "dag.tsv"]
    members = []
    for rel in member_paths:
        b = (bdir / rel).read_bytes()
        members.append({"path": rel, "sha256": sha(b), "bytes": len(b)})
    content_digest = sha("".join(f"{m['path']}\t{m['sha256']}\n" for m in members).encode("utf-8"))
    meta = {
        "schema_version": 1,
        "kind": "GLOBAL_INTEGRATION_AUDIT_BUNDLE_V1",
        "mission_id": "e12-sunf-global-audit-20261225",
        "revision": "2026-12-25-global-audit-r1",
        "base_ref": "none",
        "target_ref": "refs/heads/main",
        "acceptance_ref": "acceptance://global-integration-audit-remediation/2026-12-25",
        "scope_ref": "scope://authorized/E12-SUNF-VNMCE-Workspace/global-audit-remediation",
        "scope_state": "OPEN",
        "claim_scope": "TEST_ENV_ONLY",
        "canonical_blueprint": {"path": "deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md", "sha256": sha(e12.read_bytes()), "bytes": e12.stat().st_size},
        "reference_blueprints": [
            {"path": "deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖_v4_global_audit.md", "sha256": sha(sunf.read_bytes()), "bytes": sunf.stat().st_size},
            {"path": "deliverables/E12-CRE × E12-KAF_工程整合藍圖_v2_global_audit.md", "sha256": sha(e12.read_bytes()), "bytes": e12.stat().st_size},
        ],
        "members": members,
        "content_digest": content_digest,
        "limitations": ["Structural bundle only; no authority, qualification, runtime effect, or release is granted."],
    }
    meta["bundle_digest"] = sha(canon(meta))
    (bdir / "bundle.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "members": len(members) + 1, "content_digest": content_digest, "bundle_digest": meta["bundle_digest"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
