from __future__ import annotations
import hashlib, json, csv, io
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BP=ROOT/'deliverables'/'SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md'
def sha(data:bytes)->str: return hashlib.sha256(data).hexdigest()
def canonical(o)->bytes: return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def main():
    if not BP.is_file(): raise SystemExit('blueprint missing: '+str(BP))
    bp=bp_bytes=BP.read_bytes(); bp_sha=sha(bp)
    packs={
'PACK01.md':f'''# PACK01｜Intent, Authority & Outcomes

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:{bp_sha}`). This PACK does not create a second canonical source.

## Owner Intent
Deliver the smallest sufficient, auditable SUNF-VNMCE V2.0-HMGF integration: one Runtime, one engineering control plane, one Registry, one IR family, one ECP/Native PEP admission authority, one TQAEP independent acceptance authority, and one immutable LKG discipline.

## Authority Stack (non-invertible)
1. SUNF-VNMCE V2.0-HMGF
2. E12-CRE V2.0 / E12-KAF + current CANONICAL PLAN
3. 12-EDD × HY-LTK × SUNF-VNMCE global integration blueprint
4. 12-EDD 11+1 decoding dictionary
5. Dao ontology engineering translation
6. HQMCF-QFC V7.0-MCF

## Success Conditions
- Handoff is typed and never grants authority.
- Effect is read back and reconciled; UNKNOWN is SAFE_HOLD; retry only after authoritative NOT_APPLIED and at most once.
- ONE ECP/Native PEP enforces hard-AND admission; ONE TQAEP remains independent; author cannot self-sign.
- LKG is immutable, restore-tested, and accompanied by readback and effect-ledger continuity.
- Every release gate is exact-true; missing/blocked/local-only/stale is HOLD or FAIL_CLOSED.

## Non-Goals / Claims Not Made
No formal qualification, Owner ACK, J5, host attestation, production release, new physical theorem, or measured improvement claim.
''',
'PACK02.md':f'''# PACK02｜Domain, Source Lineage & Candidate Compiler Inputs

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:{bp_sha}`).

## Domain Stack
- SUNF L0 VNMCE Meta-Constitution.
- L1 SUNDF/SUNMF/World/Capability fabrics.
- L2 HQCD/HQMCF-QFC + RPDF/QSRF + VAGF/MGC.
- L3 MHC Native Runtime / TY-UFP / HFP / HJ-CTEP.
- L4 Dynamic Holarchy & Semantic Topology JIT.
- L5 RPEP / Native Habitat / ONE ECP / Native PEP.
- L6 SUNDF / PER / Effect Ledger / ONE TQAEP.
- L7 MCRM/RCA/RSI/RCI/Cell Forge/SREM/FCFM.

## Subordinate Profiles
- 12-EDD / E12-CTFE: semantic and mathematical capability compiler; IR0–IR4 and AFC candidate assets; not a Runtime.
- HY-LTK: Huayan reference candidate; FAIL-CLOSED; D06/D07; never dispatches, trains, grants, or releases.
- HQMCF-QFC: optional mathematical domain guard and profile; FAIL-CLOSED; not a ninth QF, Kernel, or second IR.
- Dao ontology translation: design vocabulary only; never a physics or consciousness theorem.
- Source pools/tutorials: isolated research corpus; no execution/import; rights/hash/version first.
''',
'PACK03.md':f'''# PACK03｜Architecture, Upper Contracts & Safety Invariants

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:{bp_sha}`).

## Upper Contract Chapters
1. Responsibility Boundary: Owner intent/approval; AES engineering Goal/Plan/Grant/Receipt; AES-CKRS evidence; 12-EDD/CTFE candidate compilation; E12-KAF single Registry; PA-ASES/FDE bundle + single Writer; SUNF Runtime; ONE ECP/Native PEP admission; ONE TQAEP acceptance; LKG snapshot/rollback.
2. Handoff: `HandoffEnvelope` carries scope, subject digest, versions, mapped types, evidence, open CRs, and `requested_authority`. `authority_granted=false`; no grant/lease fields; missing mapped type => HOLD/REJECT.
3. Effect/Readback: `EffectIntent → admission → receiver → actual readback → EffectReceipt → reconcile`. Same key/same payload is idempotent; same key/different payload is QUARANTINE; UNKNOWN is SAFE_HOLD; NOT_APPLIED allows one retry only.
4. ONE ECP / ONE TQAEP: Permit = identity ∧ grant ∧ scope ∧ freshness ∧ local admission ∧ resource ∧ invariants. Independent TQAEP requires exact case set, non-self issuer, scope/digest binding, validity, and four-axis AND.
5. LKG: immutable snapshot + manifest digest + version pointer + rollback ref + restore readback; stale/revocation propagates to all dependents; rollback preserves effect ledger.

## Structural Contract Assets
- `deliverables/contracts/sunf-hmgf-contract-v1.schema.json` (11 strict definitions).
- `harness/sunf_gate.py` and 60 unit tests for authority, handoff, effect, gate, LKG, DAG, and release negatives.
''',
'PACK04.md':f'''# PACK04｜Implementation DAG, Verification & Rollback

**Projection of** `deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` (`sha256:{bp_sha}`).

## Execution Sequence
M0 baseline/Owner/Oracle/rights/budget freeze → M1 single index + contracts → M2 source-pool quarantine/governance → M3 one authorized vertical slice → N1 HY-LTK adapter → N2 CTFE/HQMCF guard → N3 handoff/ECP/TQAEP/LKG drill → N4 method extraction → L1 A0–A4 equal-budget evaluation → L2 only if measured bottleneck/net gain. R1/R2 are rejected.

## Work Packages
WP00–WP15 are encoded in `dag.tsv`; any cycle, self-dependency, unknown dependency, missing exit criterion, or shared write scope without serialization blocks.

## Acceptance
Functional ∧ Effect/Readback ∧ Governance ∧ Evolution AND; A0–A4 all NOT_RUN until executed with equal budgets and holdout; any required gate MISSING/BLOCKED/PARTIAL/STALE/LOCAL-ONLY => HOLD/FAIL_CLOSED.

## Rollback
Restore LKG snapshot → recompute digest → invoke minimal read-only entry → verify readback; revoke stale/affected leases; reconcile UNKNOWN effects before any retry. Local receipts remain TEST_ENV_ONLY.
'''}
    (ROOT/'bundle'/'packs').mkdir(parents=True,exist_ok=True)
    for name,text in packs.items(): (ROOT/'bundle'/'packs'/name).write_bytes(text.encode('utf-8'))
    rows=[
('WP00',[],'NOW','Baseline, rights, Oracle, permissions and LKG inputs frozen','Keep prior baseline read-only; do not start downstream'),
('WP01',['WP00'],'NOW','Responsibility matrix and reconciliation register pass schema and negative tests','Restore prior architecture index'),
('WP02',['WP01'],'NOW','MHC common contract and lifecycle states pass strict schema','Disable new MHC path; retain old records'),
('WP03',['WP02'],'NEXT','TY-UFP/HFP proposals remain bounded candidates; no new Runtime','Revert to candidate-only reference'),
('WP04',['WP02'],'NEXT','SUNDF local/global projection and effect ledger reconcile correctly','Keep old state store; builders rebuildable'),
('WP05',['WP02','WP04'],'NEXT','SUNMF/FMF binding and withholding rules proven in sandbox','Unbind model; return to deterministic mode'),
('WP06',['WP02','WP04'],'NEXT','RPDF/QSRF relation and boundary compatibility rejects conflicts','Stop broker; preserve ledger'),
('WP07',['WP01','WP02'],'NOW','VNMCE hard-AND constraints and common feasibility reject violations','Freeze policy; revert to old constraints'),
('WP08',['WP02','WP04'],'NEXT','HQMCF-QFC adapter stays FAIL-CLOSED and rejects IR4 without bridge','Disable math profile; keep classical profile'),
('WP09',['WP03','WP06'],'NEXT','HJ-CTEP horizons are declared and resource-bounded','Disable predictor; keep bookkeeping'),
('WP10',['WP03','WP04','WP06','WP09'],'NEXT','JIT composition validates DAG, leader lease and budget','Dissolve composition; restore previous topology'),
('WP11',['WP02','WP07'],'NEXT','Native Habitat sandbox, fencing and resource isolation proven','Terminate habitat; restore LKG'),
('WP12',['WP02','WP07','WP11'],'NOW','ONE ECP/Native PEP and ONE TQAEP independent acceptance implemented','Hold all effects; restore read-only mode'),
('WP13',['WP06','WP08','WP10','WP12'],'LATER','Cell Forge proposals remain candidates until independent qualification','Discard candidate; preserve accepted LKG'),
('WP14',['WP00','WP01','WP12'],'NOW','E12-EDD/CTFE/AES compile and handoff path passes negative tests','Return to prior compiler/control version'),
('WP15',['WP05','WP08','WP09','WP10','WP11','WP12','WP13','WP14'],'LATER','Full integration passes four-axis, rollback and freshness drills','Restore LKG; mark downstream STALE'),
]
    dag='id\tdepends_on\tpriority\texit_criteria\trollback\n'
    for pid,deps,pri,exit_,roll in rows:
        dag += f'{pid}\t{",".join(deps)}\t{pri}\t{exit_}\t{roll}\n'
    (ROOT/'bundle'/'dag.tsv').write_bytes(dag.encode('utf-8'))
    payload=['packs/PACK01.md','packs/PACK02.md','packs/PACK03.md','packs/PACK04.md','dag.tsv']
    members=[]
    lines=[]
    for rel in payload:
        b=(ROOT/'bundle'/rel).read_bytes(); h=sha(b)
        members.append({'path':rel,'bytes':len(b),'sha256':h})
        lines.append(f'{rel}\t{h}\n')
    content_digest=sha(''.join(lines).encode('utf-8'))
    meta={'schema_version':1,'kind':'SUNF_HMGF_STRICT_BUNDLE','bundle_id':'SUNF-VNMCE-V2.0-HMGF-CANDIDATE-R1','base_ref':{'canonical_plan_sha256':'6a8f309f470de2f52223aca5631b2915286ab01549ea18384b9ca19ed13b3b69','sources_manifest_sha256':sha((ROOT/'research'/'source-manifest.json').read_bytes())},'canonical_blueprint':{'path':'deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md','bytes':len(bp),'sha256':bp_sha},'members':members,'content_digest':content_digest,'bundle_digest_rule':'sha256(canonical_json({schema_version,bundle_id,base_ref,canonical_blueprint,members,content_digest}))'}
    meta['bundle_digest']=sha(canonical(meta))
    (ROOT/'bundle'/'bundle.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({'ok':True,'payload_members':len(members),'six_member_set':sorted(['bundle.json']+payload),'content_digest':content_digest,'bundle_digest':meta['bundle_digest']},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
