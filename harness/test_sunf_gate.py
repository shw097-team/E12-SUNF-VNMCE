import copy, json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'harness'))
import sunf_gate as g
NOW='2026-12-24T12:00:00Z'; EXP='2027-12-24T12:00:00Z'; D0='0'*64; D1='1'*64; D2='2'*64
AUTH=[
 {'schema_version':1,'kind':'AuthorityBinding','authority_id':'A1','rank':1,'document':g.EXPECTED_AUTHORITY[0],'precedence_scope':'all'},
 {'schema_version':1,'kind':'AuthorityBinding','authority_id':'A2','rank':2,'document':g.EXPECTED_AUTHORITY[1],'precedence_scope':'engineering'},
 {'schema_version':1,'kind':'AuthorityBinding','authority_id':'A3','rank':3,'document':g.EXPECTED_AUTHORITY[2],'precedence_scope':'domain'},
 {'schema_version':1,'kind':'AuthorityBinding','authority_id':'A4','rank':4,'document':g.EXPECTED_AUTHORITY[3],'precedence_scope':'dictionary'},
 {'schema_version':1,'kind':'AuthorityBinding','authority_id':'A5','rank':5,'document':g.EXPECTED_AUTHORITY[4],'precedence_scope':'philosophy'},
 {'schema_version':1,'kind':'AuthorityBinding','authority_id':'A6','rank':6,'document':g.EXPECTED_AUTHORITY[5],'precedence_scope':'math'},
]
HANDOFF={'schema_version':1,'kind':'HandoffEnvelope','handoff_id':'ho:1','from_domain':'FDE','to_domain':'SUNF-VNMCE','work_order_ref':'wo:1','subject_digest':D0,'scope_ref':'scope:1','scope_digest':D2,'contract_versions':[{'contract':'sunf-hmgf-contract-v1','version':'1.1.0-candidate'}],'mapped_types':['WorkOrder','EffectIntent'],'inputs':['bundle:1'],'outputs':['candidate:1'],'evidence_refs':['ev:1'],'open_crs':[],'requested_authority':'RUNTIME_EFFECT','authority_granted':False,'issued_at':NOW,'expires_at':EXP}
INTENT={'schema_version':1,'kind':'EffectIntent','effect_id':'eff:1','idempotency_key':'idem:1','handoff_ref':'ho:1','grant_ref':'grant:1','receiver_id':'rcv:1','payload_digest':D1,'scope_digest':D2,'requested_effect':'apply','scope':{'scope_id':'scope:1','targets':['resource:a'],'may_effect':True},'attempt':1,'created_at':NOW}
GRANT={'grant_id':'grant:1','issuer':'principal:ecp','subject':'principal:builder','revoked':False,'valid_until':EXP,'payload_digest':D1,'scope_digest':D2,'idempotency_key':'idem:1','scope':{'scope_id':'scope:1','targets':['resource:a','resource:b'],'may_effect':True},'retry_permitted':False,'prior_outcome':None}
POLICY={k:True for k in g.POLICY_KEYS}
RECEIPT={'schema_version':1,'kind':'EffectReceipt','effect_id':'eff:1','idempotency_key':'idem:1','intent_ref':'eff:1','grant_ref':'grant:1','receiver_id':'rcv:1','payload_digest':D1,'scope_digest':D2,'provider_receipt_ref':'provider:1','observed_outcome':'APPLIED','observed_digest':D1,'readback_ref':'rb:1','readback_digest':D1,'readback_observed_at':NOW,'attempt':1,'reconciled_at':NOW}
GATE={'schema_version':1,'kind':'GateReceipt','gate_id':'TQAEP-DEMO','subject_digest':D0,'scope':'scope:1','scope_digest':D2,'author_principal':'principal:builder','issuer_principal':'principal:tqaep','issuer_authority':'ONE_TQAEP','checker_version':'tqaep-1','signature_ref':'sig:gate:1','status':'PASS','exact_cases':['pos','neg'],'skipped_cases':[],'issued_at':NOW,'expires_at':EXP}
QUAL={'schema_version':1,'kind':'QualificationReceipt','subject_digest':D0,'scope':'scope:1','scope_digest':D2,'author_principal':'principal:builder','issuer_principal':'principal:tqaep','issuer_authority':'ONE_TQAEP','checker_version':'tqaep-1','signature_ref':'sig:qual:1','verdict':'QUALIFIED','expected_cases_manifest_ref':'manifest:expected:1','exact_cases':['pos','neg'],'skipped_cases':[],'issued_at':NOW,'expires_at':EXP}
RELEASE={'schema_version':1,'kind':'ReleaseDecision','subject_digest':D0,'scope_digest':D2,'gate_packet_digest':D1,'required_gates':[{'gate_id':x,'passed':True,'receipt_ref':'receipt:'+x} for x in ['AES-ENGINEERING','E12-DOMAIN-COMPILER','SUNF-NATIVE-EFFECT','TQAEP-INDEPENDENT','REGRESSION','LKG-RESTORE']],'owner_ack':{'confirmed':True,'ack_ref':'owner-ack:1','subject_digest':D0,'scope_digest':D2},'local_only_marker':False,'release_scope':'scope:1','decided_at':NOW}
LKG={'schema_version':1,'kind':'LKGManifest','lkg_id':'lkg:1','subject_digest':D0,'snapshot_ref':'snap:1','manifest_digest':D0,'version_pointer':'version:1','restore_tested':True,'restore_readback_ref':'rb:restore:1','restore_readback_digest':D1,'restore_observed_at':NOW,'rollback_ref':'rollback:1','effect_ledger_ref':'effect-ledger:1','preserved_history_ref':'history:1','status':'LKG','verified_at':NOW}
WPS=[{'id':'M1','priority':'NOW','depends_on':[],'exit_criteria':['done'],'rollback':'restore'},{'id':'M2','priority':'NOW','depends_on':['M1'],'exit_criteria':['done'],'rollback':'restore'}]
class GateTests(unittest.TestCase):
 def test_authority_ok(self): self.assertEqual(g.validate_authority_stack(copy.deepcopy(AUTH)),[])
 def test_authority_swap_rejected(self):
  x=copy.deepcopy(AUTH); x[0]['rank'],x[1]['rank']=x[1]['rank'],x[0]['rank']; self.assertIn('AUTHORITY_ORDER_MISMATCH',g.validate_authority_stack(x))
 def test_authority_bool_rank_rejected(self):
  x=copy.deepcopy(AUTH); x[0]['rank']=True; self.assertIn('AUTHORITY_RANK_INVALID',g.validate_authority_stack(x))
 def test_authority_missing_rejected(self): self.assertIn('AUTHORITY_STACK_MUST_HAVE_6',g.validate_authority_stack(AUTH[:5]))
 def test_handoff_ok(self): self.assertEqual(g.validate_handoff(copy.deepcopy(HANDOFF),{'WorkOrder','EffectIntent'},NOW),[])
 def test_handoff_cannot_carry_grant(self):
  x=copy.deepcopy(HANDOFF); x['grant_ref']='grant:1'; self.assertIn('HANDOFF_CANNOT_CARRY_GRANT',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_cannot_assert_authority(self):
  x=copy.deepcopy(HANDOFF); x['authority_granted']=True; self.assertIn('HANDOFF_CANNOT_GRANT_AUTHORITY',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_unmapped_type_rejected(self):
  x=copy.deepcopy(HANDOFF); x['mapped_types']=['Unknown']; self.assertIn('HANDOFF_UNMAPPED_TYPE',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_expired_rejected(self):
  x=copy.deepcopy(HANDOFF); x['expires_at']='2026-12-23T00:00:00Z'; self.assertIn('HANDOFF_EXPIRED_OR_BAD_TIME',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_bad_digest_rejected(self):
  x=copy.deepcopy(HANDOFF); x['subject_digest']='xyz'; self.assertIn('HANDOFF_SUBJECT_DIGEST',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_same_domain_rejected(self):
  x=copy.deepcopy(HANDOFF); x['to_domain']=x['from_domain']; self.assertIn('HANDOFF_SAME_DOMAIN',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_effect_admit_ok(self): self.assertEqual(g.admit_effect(INTENT,GRANT,POLICY,NOW),{'decision':'ALLOW','failed':[]})
 def test_effect_missing_invariant_denies(self):
  p=copy.deepcopy(POLICY); p['invariant_valid']=False; self.assertIn('invariant_valid',g.admit_effect(INTENT,GRANT,p,NOW)['failed'])
 def test_effect_missing_grant_denies(self): self.assertEqual(g.admit_effect(INTENT,None,POLICY,NOW)['decision'],'DENY')
 def test_effect_expired_grant_denies(self):
  gr=copy.deepcopy(GRANT); gr['valid_until']='2026-01-01T00:00:00Z'; self.assertIn('grant_expired',g.admit_effect(INTENT,gr,POLICY,NOW)['failed'])
 def test_effect_payload_mismatch_denies(self):
  gr=copy.deepcopy(GRANT); gr['payload_digest']=D0; self.assertIn('payload_binding_mismatch',g.admit_effect(INTENT,gr,POLICY,NOW)['failed'])
 def test_effect_scope_expansion_denies(self):
  i=copy.deepcopy(INTENT); i['scope']['targets']=['resource:z']; self.assertIn('scope_not_covered',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_retry_unauthorized_denies(self):
  i=copy.deepcopy(INTENT); i['attempt']=2; self.assertIn('retry_not_authorized',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_self_issued_grant_denies(self):
  gr=copy.deepcopy(GRANT); gr['subject']=gr['issuer']; self.assertIn('self_issued_grant',g.admit_effect(INTENT,gr,POLICY,NOW)['failed'])
 def test_effect_bool_policy_denies(self):
  p=copy.deepcopy(POLICY); p['scope_valid']=1; self.assertIn('scope_valid',g.admit_effect(INTENT,GRANT,p,NOW)['failed'])
 def test_effect_unknown_safe_hold(self):
  r=copy.deepcopy(RECEIPT); r['observed_outcome']='UNKNOWN'; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_applied_without_readback_holds(self):
  r=copy.deepcopy(RECEIPT); r['readback_ref']=None; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_not_applied_retry_once(self):
  r=copy.deepcopy(RECEIPT); r['observed_outcome']='NOT_APPLIED'; r['attempt']=1; self.assertEqual(g.reconcile_effect(r)['action'],'RETRY_ALLOWED_ONCE')
 def test_effect_not_applied_second_attempt_holds(self):
  r=copy.deepcopy(RECEIPT); r['observed_outcome']='NOT_APPLIED'; r['attempt']=2; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_idempotency_conflict_quarantines(self):
  p=copy.deepcopy(RECEIPT); p['payload_digest']=D0; self.assertEqual(g.reconcile_effect(RECEIPT,prior_applied=p)['action'],'QUARANTINE')
 def test_effect_idempotent_noop(self):
  self.assertEqual(g.reconcile_effect(RECEIPT,prior_applied=copy.deepcopy(RECEIPT))['action'],'IDEMPOTENT_NOOP')
 def test_gate_ok(self): self.assertEqual(g.validate_gate_receipt(copy.deepcopy(GATE),['pos','neg'],NOW),[])
 def test_gate_self_issued_rejected(self):
  x=copy.deepcopy(GATE); x['issuer_principal']=x['author_principal']; self.assertIn('SELF_ISSUED_RECEIPT',g.validate_gate_receipt(x,['pos','neg'],NOW))
 def test_gate_case_mismatch_rejected(self):
  self.assertIn('EXACT_CASE_SET_MISMATCH',g.validate_gate_receipt(GATE,['pos'],NOW))
 def test_gate_expired_rejected(self):
  x=copy.deepcopy(GATE); x['expires_at']='2026-01-01T00:00:00Z'; self.assertIn('GATE_EXPIRED',g.validate_gate_receipt(x,['pos','neg'],NOW))
 def test_gate_local_only_rejected(self):
  x=copy.deepcopy(GATE); x['status']='PASS_LOCAL_ONLY'; self.assertIn('GATE_NOT_PASS',g.validate_gate_receipt(x,['pos','neg'],NOW))
 def test_qualification_ok(self): self.assertEqual(g.validate_qualification(copy.deepcopy(QUAL),['pos','neg'],NOW),[])
 def test_qualification_self_issued_rejected(self):
  x=copy.deepcopy(QUAL); x['issuer_principal']=x['author_principal']; self.assertIn('SELF_ISSUED_QUALIFICATION',g.validate_qualification(x,['pos','neg'],NOW))
 def test_qualification_expired_rejected(self):
  x=copy.deepcopy(QUAL); x['expires_at']='2026-01-01T00:00:00Z'; self.assertIn('QUALIFICATION_EXPIRED',g.validate_qualification(x,['pos','neg'],NOW))
 def test_release_eligible_when_all_true(self): self.assertEqual(g.evaluate_release(copy.deepcopy(RELEASE)),{'status':'RELEASE_ELIGIBLE_CANDIDATE','failed':[]})
 def test_release_owner_ack_false_fails(self):
  x=copy.deepcopy(RELEASE); x['owner_ack']['confirmed']=False; self.assertEqual(g.evaluate_release(x)['status'],'FAIL_CLOSED')
 def test_release_local_marker_fails(self):
  x=copy.deepcopy(RELEASE); x['local_only_marker']=True; self.assertIn('local_only_marker_present',g.evaluate_release(x)['failed'])
 def test_release_missing_required_gate_fails(self):
  x=copy.deepcopy(RELEASE); x['required_gates']=x['required_gates'][:-1]; self.assertIn('required_gate_missing:LKG-RESTORE',g.evaluate_release(x)['failed'])
 def test_release_integer_is_not_bool(self):
  x=copy.deepcopy(RELEASE); x['required_gates'][0]['passed']=1; self.assertEqual(g.evaluate_release(x)['status'],'FAIL_CLOSED')
 def test_release_duplicate_gate_fails(self):
  x=copy.deepcopy(RELEASE); x['required_gates'].append(copy.deepcopy(x['required_gates'][0])); self.assertIn('duplicate_gate_id',g.evaluate_release(x)['failed'])
 def test_lkg_ok(self): self.assertEqual(g.validate_lkg(copy.deepcopy(LKG)),[])
 def test_lkg_untested_rejected(self):
  x=copy.deepcopy(LKG); x['restore_tested']=False; self.assertIn('LKG_RESTORE_NOT_TESTED',g.validate_lkg(x))
 def test_lkg_missing_readback_rejected(self):
  x=copy.deepcopy(LKG); x['restore_readback_ref']=None; self.assertIn('LKG_RESTORE_READBACK_REF_MISSING',g.validate_lkg(x))
 def test_work_packages_ok(self): self.assertEqual(g.validate_work_packages(copy.deepcopy(WPS)),[])
 def test_work_packages_cycle_rejected(self):
  x=copy.deepcopy(WPS); x[0]['depends_on']=['M2']; self.assertIn('WP_CYCLE:M1',g.validate_work_packages(x))
 def test_work_packages_unknown_dep_rejected(self):
  x=copy.deepcopy(WPS); x[1]['depends_on']=['M9']; self.assertIn('WP_UNKNOWN_DEP:M2->M9',g.validate_work_packages(x))
 def test_work_packages_self_dep_rejected(self):
  x=copy.deepcopy(WPS); x[0]['depends_on']=['M1']; self.assertIn('WP_SELF_DEP:M1',g.validate_work_packages(x))
 def test_effect_scope_digest_mismatch_denies(self):
  i=copy.deepcopy(INTENT); i['scope_digest']=D0; self.assertIn('scope_digest_mismatch',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_applied_missing_readback_digest_holds(self):
  r=copy.deepcopy(RECEIPT); r['readback_digest']=None; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_gate_skipped_cases_rejected(self):
  x=copy.deepcopy(GATE); x['skipped_cases']=['skip']; self.assertIn('SKIPPED_CASES_PRESENT',g.validate_gate_receipt(x,['pos','neg'],NOW))
 def test_gate_alias_author_principal_rejected(self):
  self.assertIn('SELF_ISSUED_RECEIPT',g.validate_gate_receipt(GATE,['pos','neg'],NOW,author_principals=['PRINCIPAL:TQAEP','  principal:builder ']))
 def test_release_owner_ack_subject_mismatch_fails(self):
  x=copy.deepcopy(RELEASE); x['owner_ack']['subject_digest']=D1; self.assertIn('owner_ack_subject_mismatch',g.evaluate_release(x)['failed'])
 def test_lkg_missing_effect_ledger_rejected(self):
  x=copy.deepcopy(LKG); x['effect_ledger_ref']=''; self.assertIn('LKG_EFFECT_LEDGER_REF_MISSING',g.validate_lkg(x))
 def test_stale_closure(self):
  graph={'source':[],'claim':['source'],'afc':['claim'],'test':['afc'],'other':['source']}
  self.assertEqual(g.stale_closure(graph,'claim'),['afc','claim','test'])
 def test_qualification_case_mismatch_rejected(self):
  self.assertIn('QUALIFICATION_EXACT_CASE_SET_MISMATCH',g.validate_qualification(copy.deepcopy(QUAL),['pos'],NOW))
 def test_qualification_skipped_cases_rejected(self):
  x=copy.deepcopy(QUAL); x['skipped_cases']=['skip']; self.assertIn('QUALIFICATION_SKIPPED_CASES_PRESENT',g.validate_qualification(x,['pos','neg'],NOW))
 def test_qualification_manifest_ref_missing_rejected(self):
  x=copy.deepcopy(QUAL); x['expected_cases_manifest_ref']=''; self.assertIn('EXPECTED_CASES_MANIFEST_REF_MISSING',g.validate_qualification(x,['pos','neg'],NOW))
 def test_release_unknown_gate_fails_closed(self):
  x=copy.deepcopy(RELEASE); x['required_gates'][0]['gate_id']='UNKNOWN-GATE'; self.assertIn('unknown_gate:UNKNOWN-GATE',g.evaluate_release(x)['failed'])
 def test_schema_examples_validate(self):
  schema=json.loads((ROOT/'deliverables'/'contracts'/'sunf-hmgf-contract-v1.schema.json').read_text(encoding='utf-8'))
  for p in (ROOT/'deliverables'/'contracts'/'examples').glob('*.json'):
   with self.subTest(p.name): self.assertEqual(g.validate_json_schema_subset(schema,json.loads(p.read_text(encoding='utf-8'))),[])
 def test_schema_extra_field_rejected(self):
  schema=json.loads((ROOT/'deliverables'/'contracts'/'sunf-hmgf-contract-v1.schema.json').read_text(encoding='utf-8'))
  x=json.loads((ROOT/'deliverables'/'contracts'/'examples'/'example-handoff.json').read_text(encoding='utf-8')); x['extra']='bad'
  self.assertTrue(g.validate_json_schema_subset(schema,x))

if __name__=='__main__': unittest.main(verbosity=2)


