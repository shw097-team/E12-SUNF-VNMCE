from __future__ import annotations
import json, re, hashlib
from pathlib import Path
from typing import Any

EXPECTED_AUTHORITY = [
    "SUNF-VNMCE V2.0-HMGF_討論.md",
    "E12-CRE V2.0 x E12-KAF_討論.md + CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md",
    "12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md",
    "12-EDD_12經統一工程解碼字典_藍圖.md",
    "《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md",
    "HQMCF-QFC V7.0-MCF_藍圖.md",
]
AES_POLICY_KEYS = ["activation_active","plan_current","ticket_issued","freshness_valid","resource_available","invariant_valid","domain_adapter_recognized"]
POLICY_KEYS = AES_POLICY_KEYS
RELEASE_GATE_IDS = {"AES-EXECUTION-GRANT","AES-EFFECT-RECONCILE","AES-FSAR-INDEPENDENT","AES-VERIFY-ACCEPT-MISSION","PA-ASS-SURE-EXACT-SET","AES-LKG-ROLLBACK"}
AUTHORITY_ENUM = {"NONE","READ_ONLY","ENGINEERING_BUILD","RUNTIME_EFFECT"}
LEGACY_TERMS = {"AGENT","SUB_AGENT","SWARM","HARNESS","LOOP","ECP","NATIVE_PEP","TQAEP"}
HEX64 = re.compile(r"^[0-9a-f]{64}$")
DT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")

def sha256_file(path: Path) -> str:
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def _valid_dt(v: Any) -> bool:
    return isinstance(v,str) and bool(DT_RE.match(v))

def _principal_set(value):
    if isinstance(value, str): return {value.strip().casefold()}
    if isinstance(value, (list,tuple,set)): return {str(x).strip().casefold() for x in value if str(x).strip()}
    return set()

def validate_authority_stack(bindings: list[dict]) -> list[str]:
    errs=[]
    if not isinstance(bindings,list) or len(bindings)!=6:
        return ["AUTHORITY_STACK_MUST_HAVE_6"]
    ranks=[]; docs={}; ids=set()
    for b in bindings:
        if not isinstance(b,dict): errs.append("BINDING_NOT_OBJECT"); continue
        r=b.get('rank'); d=b.get('document'); aid=b.get('authority_id')
        if type(r) is not int or not 1 <= r <= 6: errs.append("AUTHORITY_RANK_INVALID")
        if not isinstance(d,str) or not d: errs.append("AUTHORITY_DOCUMENT_MISSING")
        if not isinstance(aid,str) or not aid or aid in ids: errs.append("AUTHORITY_ID_DUPLICATE_OR_MISSING")
        ids.add(aid); ranks.append(r); docs[r]=d
    if [x for x in ranks if type(x) is int] != [1,2,3,4,5,6]: errs.append("AUTHORITY_ORDER_MISMATCH")
    for i,expected in enumerate(EXPECTED_AUTHORITY,1):
        if docs.get(i)!=expected: errs.append(f"AUTHORITY_RANK_{i}_MISMATCH")
    return sorted(set(errs))

def validate_legacy_alias(binding: dict) -> list[str]:
    if not isinstance(binding,dict): return ['LEGACY_ALIAS_NOT_OBJECT']
    errs=[]
    if binding.get('schema_version')!=3 or binding.get('kind')!='LegacyAliasBinding': errs.append('LEGACY_ALIAS_KIND_OR_VERSION')
    term=binding.get('legacy_term')
    if term not in LEGACY_TERMS: errs.append('LEGACY_TERM_INVALID')
    if binding.get('primary_architecture_allowed') is not False: errs.append('LEGACY_PRIMARY_ARCHITECTURE_FORBIDDEN')
    if binding.get('parallel_authority_allowed') is not False: errs.append('LEGACY_PARALLEL_AUTHORITY_FORBIDDEN')
    if binding.get('allowed_location') not in ('COMPATIBILITY_APPENDIX','ADAPTER_CODE','HISTORY_EVIDENCE_ONLY'): errs.append('LEGACY_LOCATION_INVALID')
    nt=binding.get('native_terms')
    if not isinstance(nt,list) or not nt or not all(isinstance(x,str) and x for x in nt): errs.append('LEGACY_NATIVE_TERMS_MISSING')
    owner=binding.get('canonical_owner')
    if term in ('ECP','NATIVE_PEP','TQAEP') and owner not in ('AES','AES_PA_ASES'): errs.append('LEGACY_OWNER_MUST_BE_AES')
    if term in ('AGENT','SUB_AGENT','SWARM','HARNESS','LOOP') and owner not in ('MHC_HOLON','AES'): errs.append('LEGACY_OWNER_MUST_BE_MHC_HOLON_OR_AES')
    if not isinstance(binding.get('evidence_refs'),list) or not binding.get('evidence_refs'): errs.append('LEGACY_EVIDENCE_REFS_MISSING')
    return sorted(set(errs))

def validate_handoff(env: dict, mapped_type_registry: set[str]|list[str], now: str, known_aes_manifests=None) -> list[str]:
    errs=[]
    req=['schema_version','kind','handoff_id','from_domain','to_domain','work_order_ref','aes_manifest_ref','subject_digest','scope_ref','scope_digest','contract_versions','ontology_version','mapped_types','records','inputs','outputs','evidence_refs','open_crs','requested_authority','authority_granted','issued_at','expires_at']
    if not isinstance(env,dict): return ['HANDOFF_NOT_OBJECT']
    for k in req:
        if k not in env: errs.append(f'MISSING_{k}')
    allowed=set(req)
    for k in env:
        if k not in allowed:
            errs.append(f'HANDOFF_UNKNOWN_FIELD:{k}')
    for bad in ('grant_ref','lease_ref','execution_grant','runtime_lease','delegated_permissions','parallel_authority','ecp_grant_ref','tqaep_grant_ref','is_authority'):
        if bad in env: errs.append('HANDOFF_CANNOT_CARRY_GRANT_OR_PARALLEL_AUTHORITY')
    if env.get('schema_version')!=3 or env.get('kind')!='HandoffEnvelope': errs.append('HANDOFF_KIND_OR_VERSION')
    if not isinstance(env.get('handoff_id'),str) or not env.get('handoff_id'): errs.append('HANDOFF_ID')
    if not isinstance(env.get('work_order_ref'),str) or not env.get('work_order_ref'): errs.append('HANDOFF_WORK_ORDER_REF')
    am=env.get('aes_manifest_ref')
    if not isinstance(am,str) or not am: errs.append('HANDOFF_AES_MANIFEST_REF_MISSING')
    elif known_aes_manifests is not None and am not in set(known_aes_manifests): errs.append('UNKNOWN_AES_MANIFEST')
    if env.get('ontology_version')!='GEN2_ONTOLOGY_V3': errs.append('HANDOFF_ONTOLOGY_VERSION_INVALID')
    for k in ('subject_digest','scope_digest'):
        if not isinstance(env.get(k),str) or not HEX64.match(env.get(k,'')): errs.append(f'HANDOFF_{k.upper()}')
    if not isinstance(env.get('scope_ref'),str) or not env.get('scope_ref'): errs.append('HANDOFF_SCOPE_REF')
    if env.get('requested_authority') not in AUTHORITY_ENUM: errs.append('HANDOFF_REQUESTED_AUTHORITY')
    if env.get('authority_granted') is not False: errs.append('HANDOFF_CANNOT_GRANT_AUTHORITY')
    if not isinstance(env.get('mapped_types'),list) or not env.get('mapped_types'): errs.append('HANDOFF_MAPPED_TYPES_MISSING')
    else:
        known=set(mapped_type_registry)
        for t in env['mapped_types']:
            if t not in known: errs.append('HANDOFF_UNMAPPED_TYPE')
    if not isinstance(env.get('contract_versions'),list) or not env.get('contract_versions'): errs.append('HANDOFF_CONTRACT_VERSIONS')
    if not isinstance(env.get('records'),list) or not all(isinstance(x,str) and x for x in env.get('records')): errs.append('HANDOFF_RECORDS_LIST')
    if not _valid_dt(env.get('issued_at')) or not _valid_dt(env.get('expires_at')) or env.get('expires_at','') <= now or env.get('issued_at','') > now: errs.append('HANDOFF_EXPIRED_OR_BAD_TIME')
    if env.get('from_domain')==env.get('to_domain'): errs.append('HANDOFF_SAME_DOMAIN')
    for k in ('inputs','outputs','evidence_refs','open_crs'):
        if not isinstance(env.get(k),list) or not all(isinstance(x,str) and x for x in env.get(k)): errs.append(f'HANDOFF_{k.upper()}_LIST')
    return sorted(set(errs))

def admit_effect(intent: dict, grant: dict, policy: dict, now: str) -> dict:
    failed=[]
    p=policy if isinstance(policy,dict) else {}
    for k in AES_POLICY_KEYS:
        if p.get(k) is not True or type(p.get(k)) is not bool: failed.append(k)
    if not isinstance(grant,dict): return {'decision':'DENY','failed':['grant_missing']}
    if grant.get('revoked') is not False: failed.append('grant_not_active')
    for k in ('grant_id','lease_id','fencing_token','mission_id','idempotency_key'):
        if not isinstance(grant.get(k),str) or not grant.get(k): failed.append(f'grant_{k}_missing')
    if not isinstance(grant.get('valid_until'),str) or grant.get('valid_until','') <= now: failed.append('grant_expired')
    if str(grant.get('issuer','')).strip().casefold()==str(grant.get('subject','')).strip().casefold(): failed.append('self_issued_grant')
    if grant.get('mission_id')!=intent.get('mission_id'): failed.append('mission_binding_mismatch')
    if grant.get('payload_digest')!=intent.get('payload_digest'): failed.append('payload_binding_mismatch')
    if not isinstance(grant.get('scope_digest'),str) or grant.get('scope_digest')!=intent.get('scope_digest'): failed.append('scope_digest_mismatch')
    if grant.get('lease_ref') not in (None, intent.get('lease_ref')): failed.append('lease_binding_mismatch')
    if grant.get('fencing_token') not in (None, intent.get('fencing_token')): failed.append('fencing_token_mismatch')
    ig=intent.get('scope') or {}; gg=grant.get('scope') or {}
    if ig.get('scope_id')!=gg.get('scope_id') or not set(ig.get('targets') or []).issubset(set(gg.get('targets') or [])): failed.append('scope_not_covered')
    if intent.get('idempotency_key')!=grant.get('idempotency_key'): failed.append('idempotency_binding_mismatch')
    for k in ('mission_id','effect_id','attempt_id'):
        if not isinstance(intent.get(k),str) or not intent.get(k): failed.append(f'intent_{k}_missing')
    att=intent.get('attempt')
    if type(att) is not int or att not in (1,2): failed.append('attempt_invalid')
    if att==2 and not (grant.get('retry_permitted') is True and grant.get('prior_outcome')=='NOT_APPLIED'): failed.append('retry_not_authorized')
    failed=sorted(set(failed))
    return {'decision':'DENY' if failed else 'ALLOW','failed':failed}

def reconcile_effect(receipt: dict, prior_applied: dict|None=None) -> dict:
    if not isinstance(receipt,dict): return {'action':'QUARANTINE','reason':'receipt_not_object'}
    for k in ('mission_id','effect_id','attempt_id','idempotency_key','aes_effect_ref'):
        if not isinstance(receipt.get(k),str) or not receipt.get(k): return {'action':'SAFE_HOLD','reason':f'{k}_missing'}
    outcome=receipt.get('observed_outcome'); key=receipt.get('idempotency_key'); pd=receipt.get('payload_digest'); sd=receipt.get('scope_digest')
    if prior_applied:
        same_key=prior_applied.get('idempotency_key')==key and prior_applied.get('mission_id',receipt.get('mission_id'))==receipt.get('mission_id')
        if same_key and (prior_applied.get('payload_digest')!=pd or prior_applied.get('scope_digest')!=sd):
            return {'action':'QUARANTINE','reason':'idempotency_key_payload_or_scope_conflict'}
        if same_key and prior_applied.get('observed_outcome')=='APPLIED':
            return {'action':'IDEMPOTENT_NOOP','reason':'same_key_same_payload_same_scope'}
    if outcome=='UNKNOWN': return {'action':'SAFE_HOLD','reason':'reconcile_only_no_retry'}
    if outcome=='NOT_APPLIED':
        if not isinstance(receipt.get('reconcile_evidence_ref'),str) or not receipt.get('reconcile_evidence_ref'): return {'action':'SAFE_HOLD','reason':'reconcile_evidence_missing'}
        att=receipt.get('attempt',1)
        if type(att) is int and att<2: return {'action':'RETRY_ALLOWED_ONCE','reason':'authoritative_not_applied'}
        return {'action':'SAFE_HOLD','reason':'retry_budget_exhausted'}
    if outcome=='APPLIED':
        if not isinstance(receipt.get('provider_receipt_ref'),str) or not receipt.get('provider_receipt_ref'): return {'action':'SAFE_HOLD','reason':'provider_receipt_missing'}
        if not isinstance(receipt.get('readback_ref'),str) or not receipt.get('readback_ref'): return {'action':'SAFE_HOLD','reason':'readback_missing'}
        for k in ('observed_digest','readback_digest'):
            if not isinstance(receipt.get(k),str) or not HEX64.match(receipt.get(k,'')): return {'action':'SAFE_HOLD','reason':f'{k}_missing'}
        if not _valid_dt(receipt.get('readback_observed_at')): return {'action':'SAFE_HOLD','reason':'readback_time_missing'}
        return {'action':'APPLIED_VERIFIED','reason':'readback_present'}
    return {'action':'QUARANTINE','reason':'unknown_outcome_vocabulary'}

def validate_gate_receipt(receipt: dict, required_cases: list[str], now: str, author_principals=None, expected_profile=None) -> list[str]:
    errs=[]
    if not isinstance(receipt,dict): return ['GATE_NOT_OBJECT']
    if receipt.get('schema_version')!=3 or receipt.get('kind')!='GateReceipt': errs.append('GATE_KIND_OR_VERSION')
    prof=receipt.get('review_profile')
    if prof not in ('RRR','ABAR','FSAR'): errs.append('REVIEW_PROFILE_INVALID')
    if expected_profile and prof!=expected_profile: errs.append('REVIEW_PROFILE_MISMATCH')
    rctx=str(receipt.get('reviewer_context_id','')).strip(); mctx=str(receipt.get('maker_context_id','')).strip()
    if not rctx or not mctx or rctx.casefold()==mctx.casefold(): errs.append('REVIEW_SELF_REVIEW')
    if receipt.get('reviewer_authority')!='READ_ONLY_NO_REPAIR_NO_TERMINAL': errs.append('REVIEW_AUTHORITY_INVALID')
    issuer=str(receipt.get('issuer_principal','')).strip().casefold(); authors=_principal_set(receipt.get('author_principal'))
    if author_principals is not None: authors |= _principal_set(author_principals)
    if not issuer or issuer in authors: errs.append('SELF_ISSUED_RECEIPT')
    for k in ('scope_digest','subject_digest','plan_digest','oracle_digest'):
        if not isinstance(receipt.get(k),str) or not HEX64.match(receipt.get(k,'')): errs.append(f'{k.upper()}_INVALID')
    for k in ('gate_id','issuer_authority','signature_ref','checker_version','expected_cases_manifest_ref'):
        if not isinstance(receipt.get(k),str) or not receipt.get(k): errs.append(f'GATE_{k.upper()}_MISSING')
    if receipt.get('status')!='PASS': errs.append('GATE_NOT_PASS')
    got=receipt.get('exact_cases')
    if not isinstance(got,list): got=[]
    if sorted(got)!=sorted(required_cases) or len(set(got))!=len(got): errs.append('EXACT_CASE_SET_MISMATCH')
    if receipt.get('skipped_cases') != []: errs.append('SKIPPED_CASES_PRESENT')
    if receipt.get('blocking_findings') != []: errs.append('BLOCKING_FINDINGS_PRESENT')
    if not _valid_dt(receipt.get('expires_at')) or receipt.get('expires_at','') <= now: errs.append('GATE_EXPIRED')
    return sorted(set(errs))

def validate_qualification(receipt: dict, required_cases: list[str], now: str, author_principals=None) -> list[str]:
    errs=[]
    if not isinstance(receipt,dict): return ['QUALIFICATION_NOT_OBJECT']
    if receipt.get('schema_version')!=3 or receipt.get('kind')!='QualificationReceipt': errs.append('QUALIFICATION_KIND_OR_VERSION')
    if receipt.get('review_profile')!='FSAR': errs.append('QUALIFICATION_REVIEW_PROFILE_NOT_FSAR')
    rctx=str(receipt.get('reviewer_context_id','')).strip(); mctx=str(receipt.get('maker_context_id','')).strip()
    if not rctx or not mctx or rctx.casefold()==mctx.casefold(): errs.append('QUALIFICATION_SELF_REVIEW')
    if receipt.get('reviewer_authority')!='READ_ONLY_NO_REPAIR_NO_TERMINAL': errs.append('QUALIFICATION_REVIEW_AUTHORITY_INVALID')
    issuer=str(receipt.get('issuer_principal','')).strip().casefold(); authors=_principal_set(receipt.get('author_principal'))
    if author_principals is not None: authors |= _principal_set(author_principals)
    if not issuer or issuer in authors: errs.append('SELF_ISSUED_QUALIFICATION')
    if receipt.get('verdict')!='QUALIFIED': errs.append('NOT_QUALIFIED_VERDICT')
    got=receipt.get('exact_cases') if isinstance(receipt.get('exact_cases'),list) else []
    if not got: errs.append('EXACT_CASES_MISSING')
    if sorted(got)!=sorted(required_cases) or len(set(got))!=len(got): errs.append('QUALIFICATION_EXACT_CASE_SET_MISMATCH')
    if receipt.get('skipped_cases') != []: errs.append('QUALIFICATION_SKIPPED_CASES_PRESENT')
    if not isinstance(receipt.get('expected_cases_manifest_ref'),str) or not receipt.get('expected_cases_manifest_ref'): errs.append('EXPECTED_CASES_MANIFEST_REF_MISSING')
    if not _valid_dt(receipt.get('expires_at')) or receipt.get('expires_at','') <= now: errs.append('QUALIFICATION_EXPIRED')
    for k in ('subject_digest','scope_digest'):
        if not isinstance(receipt.get(k),str) or not HEX64.match(receipt.get(k,'')): errs.append(f'{k.upper()}_INVALID')
    for k in ('issuer_authority','signature_ref','checker_version','aes_verify_accept_ref','pa_assure_ref'):
        if not isinstance(receipt.get(k),str) or not receipt.get(k): errs.append(f'QUALIFICATION_{k.upper()}_MISSING')
    return sorted(set(errs))

def evaluate_release(decision: dict) -> dict:
    if not isinstance(decision,dict) or decision.get('schema_version')!=3 or decision.get('kind')!='ReleaseDecision': return {'status':'FAIL_CLOSED','failed':['decision_invalid']}
    failed=[]
    for k in ('subject_digest','scope_digest','gate_packet_digest'):
        if not isinstance(decision.get(k),str) or not HEX64.match(decision.get(k,'')): failed.append(f'{k}_invalid')
    gates=decision.get('required_gates')
    if not isinstance(gates,list) or not gates: failed.append('required_gates_missing')
    else:
        ids=[]
        for g in gates:
            if not isinstance(g,dict): failed.append('gate_not_object'); continue
            gid=g.get('gate_id'); passed=g.get('passed'); ids.append(gid)
            if gid not in RELEASE_GATE_IDS: failed.append(f'unknown_gate:{gid}')
            if type(passed) is not bool or passed is not True: failed.append(f'gate_not_true:{gid}')
            if not isinstance(g.get('receipt_ref'),str) or not g.get('receipt_ref'): failed.append(f'gate_receipt_missing:{gid}')
        if len(ids)!=len(set(ids)): failed.append('duplicate_gate_id')
        for required in sorted(RELEASE_GATE_IDS):
            if required not in ids: failed.append(f'required_gate_missing:{required}')
    ack=decision.get('owner_ack')
    if not isinstance(ack,dict) or ack.get('confirmed') is not True: failed.append('owner_ack_false')
    else:
        if not isinstance(ack.get('ack_ref'),str) or not ack.get('ack_ref'): failed.append('owner_ack_ref_missing')
        if ack.get('subject_digest')!=decision.get('subject_digest'): failed.append('owner_ack_subject_mismatch')
        if ack.get('scope_digest')!=decision.get('scope_digest'): failed.append('owner_ack_scope_mismatch')
    if decision.get('local_only_marker') is not False: failed.append('local_only_marker_present')
    return {'status':'FAIL_CLOSED' if failed else 'RELEASE_ELIGIBLE_CANDIDATE','failed':sorted(set(failed))}

def validate_lkg(lkg: dict) -> list[str]:
    errs=[]
    if not isinstance(lkg,dict): return ['LKG_NOT_OBJECT']
    if lkg.get('schema_version')!=3 or lkg.get('kind')!='LKGManifest': errs.append('LKG_KIND_OR_VERSION')
    if lkg.get('status')!='LKG': errs.append('LKG_STATUS_NOT_LKG')
    if lkg.get('restore_tested') is not True: errs.append('LKG_RESTORE_NOT_TESTED')
    for k in ('restore_readback_ref','snapshot_ref','rollback_receipt_ref','version_pointer','subject_digest','manifest_digest','effect_ledger_ref','preserved_history_ref','aes_release_pin_ref','aes_delivery_manifest_ref','install_readback_ref','scope_digest'):
        if not isinstance(lkg.get(k),str) or not lkg.get(k): errs.append(f'LKG_{k.upper()}_MISSING')
    if not _valid_dt(lkg.get('restore_observed_at')): errs.append('LKG_RESTORE_TIME_MISSING')
    for k in ('manifest_digest','restore_readback_digest','subject_digest','scope_digest'):
        if not isinstance(lkg.get(k),str) or not HEX64.match(lkg.get(k,'')): errs.append(f'LKG_{k.upper()}_INVALID')
    return sorted(set(errs))

def validate_work_packages(packages: list[dict]) -> list[str]:
    errs=[]; ids=[]; graph={}
    if not isinstance(packages,list) or not packages: return ['WP_LIST_EMPTY']
    for p in packages:
        if not isinstance(p,dict) or not p.get('id'): errs.append('WP_INVALID'); continue
        pid=p['id']; ids.append(pid); graph[pid]=p.get('depends_on') or []
        if p.get('priority') not in ('NOW','NEXT','LATER','REJECT'): errs.append(f'WP_BAD_PRIORITY:{pid}')
        if p.get('ontology_phase') not in ('GEN2_NATIVE','COMPATIBILITY_ADAPTER'): errs.append(f'WP_BAD_ONTOLOGY_PHASE:{pid}')
        if not p.get('exit_criteria') or not p.get('rollback'): errs.append(f'WP_EXIT_OR_ROLLBACK_MISSING:{pid}')
    if len(ids)!=len(set(ids)): errs.append('WP_DUPLICATE_ID')
    idset=set(ids)
    for pid,deps in graph.items():
        if not isinstance(deps,list): errs.append(f'WP_DEP_NOT_LIST:{pid}'); continue
        for d in deps:
            if d==pid: errs.append(f'WP_SELF_DEP:{pid}')
            if d not in idset: errs.append(f'WP_UNKNOWN_DEP:{pid}->{d}')
    state={}
    def dfs(n):
        if state.get(n)==1: errs.append(f'WP_CYCLE:{n}'); return
        if state.get(n)==2: return
        state[n]=1
        for d in graph.get(n,[]):
            if d in graph: dfs(d)
        state[n]=2
    for n in graph: dfs(n)
    return sorted(set(errs))

def stale_closure(dep_graph: dict[str,list[str]], changed: str) -> list[str]:
    if changed not in dep_graph: raise ValueError('unknown node')
    reverse={n:[] for n in dep_graph}
    for n,deps in dep_graph.items():
        for d in deps or []:
            if d in reverse: reverse[d].append(n)
    out=set([changed]); stack=[changed]
    while stack:
        x=stack.pop()
        for y in reverse.get(x,[]):
            if y not in out: out.add(y); stack.append(y)
    return sorted(out)

def _json_equal(a: Any, b: Any) -> bool:
    """JSON-type-strict equality: booleans must not compare equal to 0/1."""
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(_json_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_json_equal(a[k], b[k]) for k in a)
    return a == b

def validate_json_schema_subset(schema: dict, value: Any, root: dict|None=None, path='$') -> list[str]:
    if root is None: root=schema
    errs=[]
    if not isinstance(schema,dict): return [f'{path}:schema_invalid']
    if '$ref' in schema:
        ref=schema['$ref']; cur=root
        if not ref.startswith('#/'): return [f'{path}:external_ref_unsupported']
        for part in ref[2:].split('/'):
            cur=cur.get(part.replace('~1','/').replace('~0','~'), {})
        return validate_json_schema_subset(cur,value,root,path)
    if 'oneOf' in schema:
        oks=[]
        for sub in schema['oneOf']:
            e=validate_json_schema_subset(sub,value,root,path)
            if not e: oks.append(True)
        if len(oks)!=1: errs.append(f'{path}:oneOf_matched_{len(oks)}')
    if 'const' in schema and not _json_equal(value, schema['const']): errs.append(f'{path}:const')
    if 'enum' in schema and not any(_json_equal(value, x) for x in schema['enum']): errs.append(f'{path}:enum')
    t=schema.get('type')
    if t is not None:
        ts=t if isinstance(t,list) else [t]
        ok=False
        for x in ts:
            if x=='object' and isinstance(value,dict): ok=True
            elif x=='array' and isinstance(value,list): ok=True
            elif x=='string' and isinstance(value,str): ok=True
            elif x=='integer' and type(value) is int: ok=True
            elif x=='number' and type(value) in (int,float): ok=True
            elif x=='boolean' and type(value) is bool: ok=True
            elif x=='null' and value is None: ok=True
        if not ok: errs.append(f'{path}:type')
    if isinstance(value,dict):
        req=schema.get('required') or []
        for k in req:
            if k not in value: errs.append(f'{path}:required:{k}')
        props=schema.get('properties') or {}
        if schema.get('additionalProperties') is False:
            for k in value:
                if k not in props: errs.append(f'{path}:extra:{k}')
        for k,sub in props.items():
            if k in value: errs.extend(validate_json_schema_subset(sub,value[k],root,f'{path}.{k}'))
    if isinstance(value,list):
        if schema.get('minItems') is not None and len(value)<schema['minItems']: errs.append(f'{path}:minItems')
        if schema.get('maxItems') is not None and len(value)>schema['maxItems']: errs.append(f'{path}:maxItems')
        if schema.get('uniqueItems') is True:
            seen=[]
            for x in value:
                if x in seen: errs.append(f'{path}:uniqueItems')
                seen.append(x)
        if 'items' in schema:
            for i,x in enumerate(value): errs.extend(validate_json_schema_subset(schema['items'],x,root,f'{path}[{i}]'))
    if isinstance(value,str) and 'pattern' in schema and not re.search(schema['pattern'],value): errs.append(f'{path}:pattern')
    if isinstance(value,str) and 'minLength' in schema and len(value)<schema['minLength']: errs.append(f'{path}:minLength')
    if type(value) in (int,float):
        if schema.get('minimum') is not None and value<schema['minimum']: errs.append(f'{path}:minimum')
        if schema.get('maximum') is not None and value>schema['maximum']: errs.append(f'{path}:maximum')
    return errs
