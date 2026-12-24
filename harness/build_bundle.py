from __future__ import annotations
import hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BP=ROOT/'deliverables'/'SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md'
def sha(data:bytes)->str: return hashlib.sha256(data).hexdigest()
def canonical(o)->bytes: return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def main():
    if not BP.is_file(): raise SystemExit('blueprint missing: '+str(BP))
    bp=BP.read_bytes(); bp_sha=sha(bp)
    packs={
'PACK01.md':f'''# PACK01｜Intent, Authority & v3 Repair Charter

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:{bp_sha}`). Not a second canonical source.

## Owner Intent
Deliver the smallest sufficient, auditable SUNF-VNMCE V2.0-HMGF integration, repaired as v3: keep the canonical authority order; absorb legacy ECP/TQAEP functions into AES 1.0.0/AMBP r14; repair V5.5 ontology lineage; make GEN2 primary ontology ontology-first and move legacy terms to compatibility appendix only.

## Authority Stack (non-invertible)
1. SUNF-VNMCE V2.0-HMGF
2. E12-CRE V2.0 / E12-KAF + CANONICAL PLAN
3. 12-EDD × HY-LTK × SUNF-VNMCE global blueprint
4. 12-EDD 11+1 decoding dictionary
5. Dao ontology engineering translation (including V5.5 vocabulary lineage)
6. HQMCF-QFC V7.0-MCF

## v3 Non-Negotiables
- AES v1.0.0/AMBP r14 canonically implements execution admission, RoundGuard effect lifecycle, RRR/ABAR/FSAR review, verify_accept(MISSION), final_gate, PA-ASES exact-set and local LKG rollback/readback.
- Legacy ONE ECP/Native PEP and ONE TQAEP are compatibility aliases only; no parallel authority, grant, signer or terminal.
- V5.5 上德不德/無形 HARNESS/動力場/勢場 is a concept origin that evolves into RPDF/RPEP, VAGF/MGC/QSRF, Semantic Topology JIT and MHC/Holon.
- Primary architecture uses MHC/Cell/Holon, RPDF/RPEP, VAGF/MGC/QSRF, Semantic Topology JIT; Agent/Harness/Loop appear only in Appendix B compatibility mapping.
- No formal qualification, Owner ACK, J5, host attestation, production release or measured efficiency claim.
''',
'PACK02.md':f'''# PACK02｜Domain, Clean-Room Ontology & Candidate Compiler Inputs

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:{bp_sha}`).

## Clean-Room GEN2 Primary Ontology
- L0 VNMCE invariants and effect boundary.
- L1 SUNDF/SUNMF/World/Capability states.
- L2 RPDF×RPEP, RPS/RPD/RPF, VAGF/MGC/QSRF, FGCC/BGCC, optional HQMCF-QFC guard.
- L3 MHC/Cell/Holon, TY-UFP/HFP/HJ-CTEP, Local Bounded Recovery & Admission Guard.
- L4 Semantic Topology JIT / Dynamic Holarchy.
- L5 Native effect boundary, readback and reconciliation via AES RoundGuard.
- L6 Independent Assurance via AES RRR/ABAR/FSAR + verify_accept + final_gate + PA exact-set.
- L7 Governed evolution (Cell Forge/RCA/RSI candidates) with immutable LKG.

## Crosswalk requirement
V5.5 → E10 V1.3 → E12-EDD/E12_SWOF → Global blueprint → SUNF V2.0 is a continuous lineage under different terms. See blueprint §10.4 and Appendix B. Legacy Agent/Harness/Loop/ECP/TQAEP terminology is not primary schema.
''',
'PACK03.md':f'''# PACK03｜Architecture, Upper Contracts & Safety Invariants

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:{bp_sha}`).

## Five v3 Upper Contract Chapters
1. Responsibility Boundary: AES is the single executable control/assurance core; SUNF is the target domain runtime; no second ECP/TQAEP; legacy aliases map to AES only.
2. Handoff: strict HandoffEnvelope v3 with `aes_manifest_ref`, `ontology_version=GEN2_ONTOLOGY_V3`, `authority_granted=false`, records, scope/digest/version/TTL checks.
3. Effect/Readback: AES RoundGuard canonical fields `mission_id/effect_id/attempt_id`; IN_FLIGHT/APPLIED/UNKNOWN/NOT_APPLIED; UNKNOWN blocks reconcile; NOT_APPLIED one retry; idempotent APPLIED.
4. Execution Admission & Independent Assurance: AES verify-grant + RoundGuard + FDE/Native Host boundary; RRR/ABAR/FSAR + verify_accept(MISSION) + final_gate + PA assure exact-set; reviewer context != maker; read-only/no-repair/no-terminal.
5. LKG: AES release pin + delivery manifest + install readback + rollback receipt + effect ledger/history; immutable snapshot; CAS/fence rollback.
- Strict schema v3: 13 definitions, all schema_version const 3. Harness: 103 structural/negative unit tests.

## Safety invariants
UNKNOWN is SAFE_HOLD/reconcile only; NOT_APPLIED max one retry; author cannot self-sign; local PASS cannot be release; Owner ACK and required gates are hard AND; legacy names cannot create parallel authority.
''',
'PACK04.md':f'''# PACK04｜Implementation DAG, Anti-Anchoring Verification & Rollback

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:{bp_sha}`).

## Execution Sequence
M0 baseline/authority/Oracle/rights → M1 single index + schema v3 → M2 source-pool quarantine/governance → M3 one authorized vertical slice with AES canonical receipt → N1 HY-LTK adapter → N2 CTFE/HQMCF guard → N3 SUNF domain projection + LKG drill → N4 method extraction → L1 A0–A4 equal-budget evaluation → L2 measured bottleneck pilot. R1/R2 rejected.

## Anti-Anchoring Acceptance Tests
AAT-01..10 define acceptance criteria: primary headings/schema have no Agent/Harness/Loop/ECP/TQAEP; legacy terms confined to Appendix B/adapter/history; one canonical AES authority; clean-room generation and migration adapter are NOT_RUN; safety functions retained; no unmeasured efficiency claim. Only static heading/schema/definition checks ran.

## Work Packages
WP00–WP15 in `dag.tsv`, each with ontology_phase and rollback. Any cycle, unknown dependency, missing exit criterion or legacy primary phase blocks.

## Rollback
Stop new AES grants/leases, checkpoint RoundGuard effects, reconcile UNKNOWN, choose immutable LKG, restore isolated, verify digest, readback, atomic pointer switch, smoke/reconcile, independent review. Local receipts remain TEST_ENV_ONLY.
'''}
    (ROOT/'bundle'/'packs').mkdir(parents=True,exist_ok=True)
    for name,text in packs.items(): (ROOT/'bundle'/'packs'/name).write_bytes(text.encode('utf-8'))
    rows=[
('WP00',[],'NOW','GEN2_NATIVE','Baseline, authority, rights, Oracle, permissions and LKG inputs frozen','Keep prior baseline read-only; do not start downstream'),
('WP01',['WP00'],'NOW','GEN2_NATIVE','Authority matrix and legacy-to-native alias registry pass schema/negative tests','Restore prior architecture index'),
('WP02',['WP01'],'NOW','GEN2_NATIVE','MHC/Holon common contracts and clean-room ontology meet static definition checks; AAT-07/08 behavioral acceptance NOT_RUN','Disable new MHC path; retain old records'),
('WP03',['WP02'],'NEXT','GEN2_NATIVE','TY-UFP/HFP proposals remain bounded candidates; no new Runtime','Revert to candidate-only reference'),
('WP04',['WP02'],'NEXT','GEN2_NATIVE','SUNDF local/global projection and AES RoundGuard effect reconciliation align','Keep old state store; builders rebuildable'),
('WP05',['WP02','WP04'],'NEXT','GEN2_NATIVE','SUNMF/FMF binding and withholding rules proven in sandbox','Unbind model; return to deterministic mode'),
('WP06',['WP02','WP04'],'NEXT','GEN2_NATIVE','RPDF/QSRF relation field and boundary compatibility reject conflicts','Stop broker; preserve ledger'),
('WP07',['WP01','WP02'],'NOW','GEN2_NATIVE','VNMCE hard-AND constraints and common feasibility reject violations','Freeze policy; revert to old constraints'),
('WP08',['WP02','WP04'],'NEXT','COMPATIBILITY_ADAPTER','HQMCF-QFC adapter stays FAIL-CLOSED and rejects IR4 without bridge','Disable math profile; keep classical profile'),
('WP09',['WP03','WP06'],'NEXT','GEN2_NATIVE','HJ-CTEP horizons are declared and resource-bounded','Disable predictor; keep bookkeeping'),
('WP10',['WP03','WP04','WP06','WP09'],'NEXT','GEN2_NATIVE','Semantic Topology JIT validates DAG, lease and budget','Dissolve composition; restore previous topology'),
('WP11',['WP02','WP07'],'NEXT','GEN2_NATIVE','Native Habitat sandbox, fencing and resource isolation proven','Terminate habitat; restore LKG'),
('WP12',['WP02','WP07','WP11'],'NOW','COMPATIBILITY_ADAPTER','AES execution admission + independent assurance wired to FDE/PA; no parallel ECP/TQAEP','Hold all effects; restore read-only mode'),
('WP13',['WP06','WP08','WP10','WP12'],'LATER','GEN2_NATIVE','Cell Forge proposals remain candidates until independent qualification','Discard candidate; preserve accepted LKG'),
('WP14',['WP00','WP01','WP12'],'NOW','COMPATIBILITY_ADAPTER','E12-EDD/CTFE/AES canonical compile+handoff+verify_accept passes negative tests','Return to prior compiler/control version'),
('WP15',['WP05','WP08','WP09','WP10','WP11','WP12','WP13','WP14'],'LATER','GEN2_NATIVE','Full integration passes AAT-01..10 behavioral acceptance, four-axis, rollback and freshness drills','Restore LKG; mark downstream STALE'),
]
    dag='id\tdepends_on\tpriority\tontology_phase\texit_criteria\trollback\n'
    for pid,deps,pri,phase,exit_,roll in rows: dag += f'{pid}\t{",".join(deps)}\t{pri}\t{phase}\t{exit_}\t{roll}\n'
    (ROOT/'bundle'/'dag.tsv').write_bytes(dag.encode('utf-8'))
    payload=['packs/PACK01.md','packs/PACK02.md','packs/PACK03.md','packs/PACK04.md','dag.tsv']; members=[]; lines=[]
    for rel in payload:
        b=(ROOT/'bundle'/rel).read_bytes(); h=sha(b); members.append({'path':rel,'bytes':len(b),'sha256':h}); lines.append(f'{rel}\t{h}\n')
    content_digest=sha(''.join(lines).encode('utf-8'))
    meta={'schema_version':3,'kind':'SUNF_HMGF_STRICT_BUNDLE','bundle_id':'SUNF-VNMCE-V2.0-HMGF-V3-REPAIR-R1','base_ref':{'canonical_plan_sha256':'6a8f309f470de2f52223aca5631b2915286ab01549ea18384b9ca19ed13b3b69','sources_manifest_sha256':sha((ROOT/'research'/'source-manifest.json').read_bytes())},'canonical_blueprint':{'path':'deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md','bytes':len(bp),'sha256':bp_sha},'members':members,'content_digest':content_digest,'bundle_digest_rule':'sha256(canonical_json({schema_version,bundle_id,base_ref,canonical_blueprint,members,content_digest}))'}
    meta['bundle_digest']=sha(canonical(meta)); (ROOT/'bundle'/'bundle.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({'ok':True,'payload_members':len(members),'six_member_set':sorted(['bundle.json']+payload),'content_digest':content_digest,'bundle_digest':meta['bundle_digest']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
