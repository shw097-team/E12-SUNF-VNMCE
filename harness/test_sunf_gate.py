import copy, json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'harness'))
import sunf_gate as g
NOW='2026-12-24T12:00:00Z'; EXP='2027-12-24T12:00:00Z'; D0='0'*64; D1='1'*64; D2='2'*64
AUTH=[{'schema_version':3,'kind':'AuthorityBinding','authority_id':f'A{i}','rank':i,'document':d,'precedence_scope':'v3'} for i,d in enumerate(g.EXPECTED_AUTHORITY,1)]
ALIAS={'schema_version':3,'kind':'LegacyAliasBinding','legacy_term':'ECP','native_terms':['AES Execution Admission','RoundGuard Effect','FDE/Native Host boundary'],'canonical_owner':'AES','allowed_location':'COMPATIBILITY_APPENDIX','primary_architecture_allowed':False,'parallel_authority_allowed':False,'evidence_refs':['AES/src/aes/orchestrator.py:597-690']}
MANIFEST='aes-manifest:sha256:'+D0
HANDOFF={'schema_version':3,'kind':'HandoffEnvelope','handoff_id':'ho:v3:001','from_domain':'FDE','to_domain':'SUNF-VNMCE','work_order_ref':'wo:v3:001','aes_manifest_ref':MANIFEST,'subject_digest':D0,'scope_ref':'scope:v3','scope_digest':D2,'contract_versions':[{'contract':'sunf-hmgf-contract-v3','version':'3.0.0-candidate'}],'ontology_version':'GEN2_ONTOLOGY_V3','mapped_types':['WorkOrder','EffectIntent'],'records':['record:v3:001'],'inputs':['bundle:v3'],'outputs':['projection:v3'],'evidence_refs':['evidence:v3'],'open_crs':[],'requested_authority':'RUNTIME_EFFECT','authority_granted':False,'issued_at':NOW,'expires_at':EXP}
INTENT={'schema_version':3,'kind':'EffectIntent','mission_id':'mission:v3','effect_id':'eff:v3:001','attempt_id':'att:v3:001','idempotency_key':'idem:v3:001','handoff_ref':'ho:v3:001','aes_manifest_ref':MANIFEST,'grant_ref':'grant:v3:001','lease_ref':'lease:v3:001','fencing_token':'fence:v3:001','receiver_id':'receiver:v3:001','payload_digest':D1,'scope_digest':D2,'requested_effect':'apply-approved-demo-change','scope':{'scope_id':'scope:v3','targets':['sandbox:v3'],'may_effect':True},'attempt':1,'created_at':NOW}
GRANT={'mission_id':'mission:v3','grant_id':'grant:v3:001','lease_id':'lease:v3:001','lease_ref':'lease:v3:001','fencing_token':'fence:v3:001','issuer':'principal:aes','subject':'principal:builder','revoked':False,'valid_until':EXP,'payload_digest':D1,'scope_digest':D2,'idempotency_key':'idem:v3:001','scope':{'scope_id':'scope:v3','targets':['sandbox:v3','sandbox:v3b'],'may_effect':True},'retry_permitted':False,'prior_outcome':None}
POLICY={k:True for k in g.AES_POLICY_KEYS}
RECEIPT={'schema_version':3,'kind':'EffectReceipt','mission_id':'mission:v3','effect_id':'eff:v3:001','attempt_id':'att:v3:001','idempotency_key':'idem:v3:001','intent_ref':'eff:v3:001','aes_effect_ref':'aes-effect:eff:v3:001','grant_ref':'grant:v3:001','receiver_id':'receiver:v3:001','payload_digest':D1,'scope_digest':D2,'provider_receipt_ref':'provider:v3:001','observed_outcome':'APPLIED','observed_digest':D1,'readback_ref':'readback:v3:001','readback_digest':D1,'readback_observed_at':NOW,'reconcile_evidence_ref':'evidence:reconcile:001','attempt':1,'reconciled_at':NOW}
GATE={'schema_version':3,'kind':'GateReceipt','gate_id':'AES-FSAR-INDEPENDENT','review_profile':'FSAR','subject_digest':D0,'plan_digest':D0,'oracle_digest':D0,'scope':'scope:v3','scope_digest':D2,'author_principal':'principal:builder','reviewer_context_id':'ctx:fresh:v3','maker_context_id':'ctx:main:v3','issuer_principal':'principal:fsar-independent','issuer_authority':'FSAR','reviewer_authority':'READ_ONLY_NO_REPAIR_NO_TERMINAL','checker_version':'aes-1.0.0-loop1','signature_ref':'sig:fsar:v3','status':'PASS','exact_cases':['case:pos','case:neg'],'expected_cases_manifest_ref':'manifest:expected:v3','skipped_cases':[],'blocking_findings':[],'issued_at':NOW,'expires_at':EXP}
QUAL={'schema_version':3,'kind':'QualificationReceipt','subject_digest':D0,'scope':'scope:v3','scope_digest':D2,'author_principal':'principal:builder','issuer_principal':'principal:fsar-independent','issuer_authority':'FSAR','review_profile':'FSAR','reviewer_context_id':'ctx:fresh:v3','maker_context_id':'ctx:main:v3','reviewer_authority':'READ_ONLY_NO_REPAIR_NO_TERMINAL','checker_version':'aes-1.0.0-loop1','signature_ref':'sig:qual:v3','verdict':'QUALIFIED','expected_cases_manifest_ref':'manifest:expected:v3','exact_cases':['case:pos','case:neg'],'skipped_cases':[],'aes_verify_accept_ref':'aes:verify-accept:mission:v3','pa_assure_ref':'pa:assure:v3','issued_at':NOW,'expires_at':EXP}
GATE_IDS=['AES-EXECUTION-GRANT','AES-EFFECT-RECONCILE','AES-FSAR-INDEPENDENT','AES-VERIFY-ACCEPT-MISSION','PA-ASS-SURE-EXACT-SET','AES-LKG-ROLLBACK']
RELEASE={'schema_version':3,'kind':'ReleaseDecision','subject_digest':D0,'scope_digest':D2,'gate_packet_digest':D1,'required_gates':[{'gate_id':x,'passed':True,'receipt_ref':'receipt:v3:'+x} for x in GATE_IDS],'owner_ack':{'confirmed':True,'ack_ref':'owner-ack:v3','subject_digest':D0,'scope_digest':D2},'local_only_marker':False,'release_scope':'scope:v3','decided_at':NOW}
LKG={'schema_version':3,'kind':'LKGManifest','lkg_id':'lkg:v3:001','subject_digest':D0,'scope_digest':D2,'snapshot_ref':'snapshot:v3:001','manifest_digest':D0,'version_pointer':'version:v3=1','aes_release_pin_ref':'core/release-pin.json','aes_delivery_manifest_ref':'DELIVERY-MANIFEST.json','install_readback_ref':'evidence/v1/delivery/install-readback.json','restore_tested':True,'restore_readback_ref':'evidence/v1/delivery/restore-readback.json','restore_readback_digest':D1,'restore_observed_at':NOW,'rollback_receipt_ref':'evidence/v1/delivery/rollback-receipt.json','effect_ledger_ref':'aes:roundguard:effect-ledger:v3','preserved_history_ref':'aes:history:v3','status':'LKG','verified_at':NOW}
WPS=[{'schema_version':3,'kind':'WorkPackage','id':'M1','priority':'NOW','ontology_phase':'GEN2_NATIVE','depends_on':[],'exit_criteria':['done'],'rollback':'restore'},{'schema_version':3,'kind':'WorkPackage','id':'M2','priority':'NOW','ontology_phase':'COMPATIBILITY_ADAPTER','depends_on':['M1'],'exit_criteria':['done'],'rollback':'restore'}]

class GateTests(unittest.TestCase):
 def test_authority_ok(self): self.assertEqual(g.validate_authority_stack(copy.deepcopy(AUTH)),[])
 def test_authority_swap_rejected(self):
  x=copy.deepcopy(AUTH); x[0]['rank'],x[1]['rank']=x[1]['rank'],x[0]['rank']; self.assertIn('AUTHORITY_ORDER_MISMATCH',g.validate_authority_stack(x))
 def test_authority_bool_rank_rejected(self):
  x=copy.deepcopy(AUTH); x[0]['rank']=True; self.assertIn('AUTHORITY_RANK_INVALID',g.validate_authority_stack(x))
 def test_authority_missing_rejected(self): self.assertIn('AUTHORITY_STACK_MUST_HAVE_6',g.validate_authority_stack(AUTH[:5]))
 def test_legacy_alias_ok(self): self.assertEqual(g.validate_legacy_alias(copy.deepcopy(ALIAS)),[])
 def test_legacy_primary_true_rejected(self):
  x=copy.deepcopy(ALIAS); x['primary_architecture_allowed']=True; self.assertIn('LEGACY_PRIMARY_ARCHITECTURE_FORBIDDEN',g.validate_legacy_alias(x))
 def test_legacy_parallel_true_rejected(self):
  x=copy.deepcopy(ALIAS); x['parallel_authority_allowed']=True; self.assertIn('LEGACY_PARALLEL_AUTHORITY_FORBIDDEN',g.validate_legacy_alias(x))
 def test_legacy_ecp_owner_must_be_aes(self):
  x=copy.deepcopy(ALIAS); x['canonical_owner']='MHC_HOLON'; self.assertIn('LEGACY_OWNER_MUST_BE_AES',g.validate_legacy_alias(x))
 def test_legacy_bad_location_rejected(self):
  x=copy.deepcopy(ALIAS); x['allowed_location']='CORE_ARCHITECTURE'; self.assertIn('LEGACY_LOCATION_INVALID',g.validate_legacy_alias(x))
 def test_handoff_ok(self): self.assertEqual(g.validate_handoff(copy.deepcopy(HANDOFF),{'WorkOrder','EffectIntent'},NOW,[MANIFEST]),[])
 def test_handoff_missing_aes_manifest_rejected(self):
  x=copy.deepcopy(HANDOFF); del x['aes_manifest_ref']; self.assertIn('MISSING_aes_manifest_ref',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_unknown_aes_manifest_rejected(self):
  self.assertIn('UNKNOWN_AES_MANIFEST',g.validate_handoff(HANDOFF,{'WorkOrder','EffectIntent'},NOW,['other']))
 def test_handoff_bad_ontology_version_rejected(self):
  x=copy.deepcopy(HANDOFF); x['ontology_version']='LEGACY_AGENT_HARNESS'; self.assertIn('HANDOFF_ONTOLOGY_VERSION_INVALID',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_missing_records_rejected(self):
  x=copy.deepcopy(HANDOFF); del x['records']; self.assertIn('MISSING_records',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_cannot_carry_grant(self):
  x=copy.deepcopy(HANDOFF); x['grant_ref']='grant:1'; self.assertIn('HANDOFF_CANNOT_CARRY_GRANT_OR_PARALLEL_AUTHORITY',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_parallel_authority_rejected(self):
  x=copy.deepcopy(HANDOFF); x['parallel_authority']=True; self.assertIn('HANDOFF_CANNOT_CARRY_GRANT_OR_PARALLEL_AUTHORITY',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_cannot_assert_authority(self):
  x=copy.deepcopy(HANDOFF); x['authority_granted']=True; self.assertIn('HANDOFF_CANNOT_GRANT_AUTHORITY',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_unmapped_type_rejected(self):
  x=copy.deepcopy(HANDOFF); x['mapped_types']=['Unknown']; self.assertIn('HANDOFF_UNMAPPED_TYPE',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_expired_rejected(self):
  x=copy.deepcopy(HANDOFF); x['expires_at']='2026-12-23T00:00:00Z'; self.assertIn('HANDOFF_EXPIRED_OR_BAD_TIME',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_same_domain_rejected(self):
  x=copy.deepcopy(HANDOFF); x['to_domain']=x['from_domain']; self.assertIn('HANDOFF_SAME_DOMAIN',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_bad_digest_rejected(self):
  x=copy.deepcopy(HANDOFF); x['subject_digest']='xyz'; self.assertIn('HANDOFF_SUBJECT_DIGEST',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_handoff_unknown_field_rejected(self):
  x=copy.deepcopy(HANDOFF); x['unexpected_extension']='bad'; self.assertIn('HANDOFF_UNKNOWN_FIELD:unexpected_extension',g.validate_handoff(x,{'WorkOrder','EffectIntent'},NOW))
 def test_effect_admit_ok(self): self.assertEqual(g.admit_effect(INTENT,GRANT,POLICY,NOW),{'decision':'ALLOW','failed':[]})
 def test_effect_missing_grant_denies(self): self.assertEqual(g.admit_effect(INTENT,None,POLICY,NOW)['decision'],'DENY')
 def test_effect_missing_activation_denies(self):
  p=copy.deepcopy(POLICY); p['activation_active']=False; self.assertIn('activation_active',g.admit_effect(INTENT,GRANT,p,NOW)['failed'])
 def test_effect_missing_plan_denies(self):
  p=copy.deepcopy(POLICY); p['plan_current']=False; self.assertIn('plan_current',g.admit_effect(INTENT,GRANT,p,NOW)['failed'])
 def test_effect_missing_ticket_denies(self):
  p=copy.deepcopy(POLICY); p['ticket_issued']=False; self.assertIn('ticket_issued',g.admit_effect(INTENT,GRANT,p,NOW)['failed'])
 def test_effect_missing_invariant_denies(self):
  p=copy.deepcopy(POLICY); p['invariant_valid']=False; self.assertIn('invariant_valid',g.admit_effect(INTENT,GRANT,p,NOW)['failed'])
 def test_effect_bool_as_int_policy_denies(self):
  p=copy.deepcopy(POLICY); p['freshness_valid']=1; self.assertIn('freshness_valid',g.admit_effect(INTENT,GRANT,p,NOW)['failed'])
 def test_effect_revoked_grant_denies(self):
  gr=copy.deepcopy(GRANT); gr['revoked']=True; self.assertIn('grant_not_active',g.admit_effect(INTENT,gr,POLICY,NOW)['failed'])
 def test_effect_expired_grant_denies(self):
  gr=copy.deepcopy(GRANT); gr['valid_until']='2026-01-01T00:00:00Z'; self.assertIn('grant_expired',g.admit_effect(INTENT,gr,POLICY,NOW)['failed'])
 def test_effect_payload_mismatch_denies(self):
  gr=copy.deepcopy(GRANT); gr['payload_digest']=D0; self.assertIn('payload_binding_mismatch',g.admit_effect(INTENT,gr,POLICY,NOW)['failed'])
 def test_effect_mission_mismatch_denies(self):
  gr=copy.deepcopy(GRANT); gr['mission_id']='mission:other'; self.assertIn('mission_binding_mismatch',g.admit_effect(INTENT,gr,POLICY,NOW)['failed'])
 def test_effect_scope_digest_mismatch_denies(self):
  i=copy.deepcopy(INTENT); i['scope_digest']=D0; self.assertIn('scope_digest_mismatch',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_scope_expansion_denies(self):
  i=copy.deepcopy(INTENT); i['scope']['targets']=['sandbox:other']; self.assertIn('scope_not_covered',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_idempotency_mismatch_denies(self):
  i=copy.deepcopy(INTENT); i['idempotency_key']='idem:other'; self.assertIn('idempotency_binding_mismatch',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_lease_mismatch_denies(self):
  i=copy.deepcopy(INTENT); i['lease_ref']='lease:other'; self.assertIn('lease_binding_mismatch',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_fence_mismatch_denies(self):
  i=copy.deepcopy(INTENT); i['fencing_token']='fence:other'; self.assertIn('fencing_token_mismatch',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_retry_unauthorized_denies(self):
  i=copy.deepcopy(INTENT); i['attempt']=2; self.assertIn('retry_not_authorized',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_self_issued_grant_denies(self):
  gr=copy.deepcopy(GRANT); gr['issuer']=gr['subject']; self.assertIn('self_issued_grant',g.admit_effect(INTENT,gr,POLICY,NOW)['failed'])
 def test_effect_attempt_bool_rejected(self):
  i=copy.deepcopy(INTENT); i['attempt']=True; self.assertIn('attempt_invalid',g.admit_effect(i,GRANT,POLICY,NOW)['failed'])
 def test_effect_reconcile_applied_verified(self): self.assertEqual(g.reconcile_effect(copy.deepcopy(RECEIPT))['action'],'APPLIED_VERIFIED')
 def test_effect_unknown_safe_hold(self):
  r=copy.deepcopy(RECEIPT); r['observed_outcome']='UNKNOWN'; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_not_applied_retry_once(self):
  r=copy.deepcopy(RECEIPT); r['observed_outcome']='NOT_APPLIED'; r['attempt']=1; self.assertEqual(g.reconcile_effect(r)['action'],'RETRY_ALLOWED_ONCE')
 def test_effect_not_applied_second_attempt_holds(self):
  r=copy.deepcopy(RECEIPT); r['observed_outcome']='NOT_APPLIED'; r['attempt']=2; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_not_applied_missing_evidence_holds(self):
  r=copy.deepcopy(RECEIPT); r['observed_outcome']='NOT_APPLIED'; r['reconcile_evidence_ref']=None; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_applied_without_readback_holds(self):
  r=copy.deepcopy(RECEIPT); r['readback_ref']=None; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_applied_missing_readback_digest_holds(self):
  r=copy.deepcopy(RECEIPT); r['readback_digest']=None; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_applied_missing_provider_receipt_holds(self):
  r=copy.deepcopy(RECEIPT); r['provider_receipt_ref']=''; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_missing_aes_effect_ref_holds(self):
  r=copy.deepcopy(RECEIPT); r['aes_effect_ref']=''; self.assertEqual(g.reconcile_effect(r)['action'],'SAFE_HOLD')
 def test_effect_idempotency_payload_conflict_quarantines(self):
  p=copy.deepcopy(RECEIPT); p['payload_digest']=D0; self.assertEqual(g.reconcile_effect(RECEIPT,prior_applied=p)['action'],'QUARANTINE')
 def test_effect_idempotency_scope_conflict_quarantines(self):
  p=copy.deepcopy(RECEIPT); p['scope_digest']=D0; self.assertEqual(g.reconcile_effect(RECEIPT,prior_applied=p)['action'],'QUARANTINE')
 def test_effect_idempotent_noop(self):
  self.assertEqual(g.reconcile_effect(RECEIPT,prior_applied=copy.deepcopy(RECEIPT))['action'],'IDEMPOTENT_NOOP')
 def test_effect_bad_outcome_quarantines(self):
  r=copy.deepcopy(RECEIPT); r['observed_outcome']='MAYBE'; self.assertEqual(g.reconcile_effect(r)['action'],'QUARANTINE')
 def test_gate_ok(self): self.assertEqual(g.validate_gate_receipt(copy.deepcopy(GATE),['case:pos','case:neg'],NOW,expected_profile='FSAR'),[])
 def test_gate_self_review_context_rejected(self):
  x=copy.deepcopy(GATE); x['reviewer_context_id']=x['maker_context_id']; self.assertIn('REVIEW_SELF_REVIEW',g.validate_gate_receipt(x,['case:pos','case:neg'],NOW))
 def test_gate_reviewer_authority_invalid(self):
  x=copy.deepcopy(GATE); x['reviewer_authority']='CAN_REPAIR'; self.assertIn('REVIEW_AUTHORITY_INVALID',g.validate_gate_receipt(x,['case:pos','case:neg'],NOW))
 def test_gate_self_issued_rejected(self):
  x=copy.deepcopy(GATE); x['issuer_principal']=x['author_principal']; self.assertIn('SELF_ISSUED_RECEIPT',g.validate_gate_receipt(x,['case:pos','case:neg'],NOW))
 def test_gate_case_mismatch_rejected(self):
  self.assertIn('EXACT_CASE_SET_MISMATCH',g.validate_gate_receipt(GATE,['case:pos'],NOW))
 def test_gate_skipped_cases_rejected(self):
  x=copy.deepcopy(GATE); x['skipped_cases']=['skip']; self.assertIn('SKIPPED_CASES_PRESENT',g.validate_gate_receipt(x,['case:pos','case:neg'],NOW))
 def test_gate_blocking_findings_rejected(self):
  x=copy.deepcopy(GATE); x['blocking_findings']=['block']; self.assertIn('BLOCKING_FINDINGS_PRESENT',g.validate_gate_receipt(x,['case:pos','case:neg'],NOW))
 def test_gate_expired_rejected(self):
  x=copy.deepcopy(GATE); x['expires_at']='2026-01-01T00:00:00Z'; self.assertIn('GATE_EXPIRED',g.validate_gate_receipt(x,['case:pos','case:neg'],NOW))
 def test_gate_wrong_profile_rejected(self):
  self.assertIn('REVIEW_PROFILE_MISMATCH',g.validate_gate_receipt(GATE,['case:pos','case:neg'],NOW,expected_profile='ABAR'))
 def test_gate_local_only_rejected(self):
  x=copy.deepcopy(GATE); x['status']='PASS_LOCAL_ONLY'; self.assertIn('GATE_NOT_PASS',g.validate_gate_receipt(x,['case:pos','case:neg'],NOW))
 def test_gate_missing_manifest_ref_rejected(self):
  x=copy.deepcopy(GATE); x['expected_cases_manifest_ref']=''; self.assertIn('GATE_EXPECTED_CASES_MANIFEST_REF_MISSING',g.validate_gate_receipt(x,['case:pos','case:neg'],NOW))
 def test_qualification_ok(self): self.assertEqual(g.validate_qualification(copy.deepcopy(QUAL),['case:pos','case:neg'],NOW),[])
 def test_qualification_not_fsar_rejected(self):
  x=copy.deepcopy(QUAL); x['review_profile']='ABAR'; self.assertIn('QUALIFICATION_REVIEW_PROFILE_NOT_FSAR',g.validate_qualification(x,['case:pos','case:neg'],NOW))
 def test_qualification_self_review_rejected(self):
  x=copy.deepcopy(QUAL); x['reviewer_context_id']=x['maker_context_id']; self.assertIn('QUALIFICATION_SELF_REVIEW',g.validate_qualification(x,['case:pos','case:neg'],NOW))
 def test_qualification_self_issued_rejected(self):
  x=copy.deepcopy(QUAL); x['issuer_principal']=x['author_principal']; self.assertIn('SELF_ISSUED_QUALIFICATION',g.validate_qualification(x,['case:pos','case:neg'],NOW))
 def test_qualification_case_mismatch_rejected(self):
  self.assertIn('QUALIFICATION_EXACT_CASE_SET_MISMATCH',g.validate_qualification(copy.deepcopy(QUAL),['case:pos'],NOW))
 def test_qualification_skipped_cases_rejected(self):
  x=copy.deepcopy(QUAL); x['skipped_cases']=['skip']; self.assertIn('QUALIFICATION_SKIPPED_CASES_PRESENT',g.validate_qualification(x,['case:pos','case:neg'],NOW))
 def test_qualification_missing_manifest_ref_rejected(self):
  x=copy.deepcopy(QUAL); x['expected_cases_manifest_ref']=''; self.assertIn('EXPECTED_CASES_MANIFEST_REF_MISSING',g.validate_qualification(x,['case:pos','case:neg'],NOW))
 def test_qualification_missing_verify_accept_ref_rejected(self):
  x=copy.deepcopy(QUAL); x['aes_verify_accept_ref']=''; self.assertIn('QUALIFICATION_AES_VERIFY_ACCEPT_REF_MISSING',g.validate_qualification(x,['case:pos','case:neg'],NOW))
 def test_qualification_missing_pa_assure_ref_rejected(self):
  x=copy.deepcopy(QUAL); x['pa_assure_ref']=''; self.assertIn('QUALIFICATION_PA_ASSURE_REF_MISSING',g.validate_qualification(x,['case:pos','case:neg'],NOW))
 def test_qualification_expired_rejected(self):
  x=copy.deepcopy(QUAL); x['expires_at']='2026-01-01T00:00:00Z'; self.assertIn('QUALIFICATION_EXPIRED',g.validate_qualification(x,['case:pos','case:neg'],NOW))
 def test_release_eligible_when_all_true(self): self.assertEqual(g.evaluate_release(copy.deepcopy(RELEASE)),{'status':'RELEASE_ELIGIBLE_CANDIDATE','failed':[]})
 def test_release_owner_ack_false_fails(self):
  x=copy.deepcopy(RELEASE); x['owner_ack']['confirmed']=False; self.assertEqual(g.evaluate_release(x)['status'],'FAIL_CLOSED')
 def test_release_local_marker_fails(self):
  x=copy.deepcopy(RELEASE); x['local_only_marker']=True; self.assertIn('local_only_marker_present',g.evaluate_release(x)['failed'])
 def test_release_missing_required_gate_fails(self):
  x=copy.deepcopy(RELEASE); x['required_gates']=x['required_gates'][:-1]; self.assertIn('required_gate_missing:AES-LKG-ROLLBACK',g.evaluate_release(x)['failed'])
 def test_release_duplicate_gate_fails(self):
  x=copy.deepcopy(RELEASE); x['required_gates'].append(copy.deepcopy(x['required_gates'][0])); self.assertIn('duplicate_gate_id',g.evaluate_release(x)['failed'])
 def test_release_unknown_gate_fails(self):
  x=copy.deepcopy(RELEASE); x['required_gates'][0]['gate_id']='UNKNOWN-GATE'; self.assertIn('unknown_gate:UNKNOWN-GATE',g.evaluate_release(x)['failed'])
 def test_release_integer_is_not_bool(self):
  x=copy.deepcopy(RELEASE); x['required_gates'][0]['passed']=1; self.assertEqual(g.evaluate_release(x)['status'],'FAIL_CLOSED')
 def test_release_owner_subject_mismatch_fails(self):
  x=copy.deepcopy(RELEASE); x['owner_ack']['subject_digest']=D1; self.assertIn('owner_ack_subject_mismatch',g.evaluate_release(x)['failed'])
 def test_release_owner_scope_mismatch_fails(self):
  x=copy.deepcopy(RELEASE); x['owner_ack']['scope_digest']=D1; self.assertIn('owner_ack_scope_mismatch',g.evaluate_release(x)['failed'])
 def test_release_missing_gate_packet_digest_fails(self):
  x=copy.deepcopy(RELEASE); x['gate_packet_digest']='bad'; self.assertIn('gate_packet_digest_invalid',g.evaluate_release(x)['failed'])
 def test_lkg_ok(self): self.assertEqual(g.validate_lkg(copy.deepcopy(LKG)),[])
 def test_lkg_untested_rejected(self):
  x=copy.deepcopy(LKG); x['restore_tested']=False; self.assertIn('LKG_RESTORE_NOT_TESTED',g.validate_lkg(x))
 def test_lkg_missing_release_pin_rejected(self):
  x=copy.deepcopy(LKG); x['aes_release_pin_ref']=''; self.assertIn('LKG_AES_RELEASE_PIN_REF_MISSING',g.validate_lkg(x))
 def test_lkg_missing_install_readback_rejected(self):
  x=copy.deepcopy(LKG); x['install_readback_ref']=''; self.assertIn('LKG_INSTALL_READBACK_REF_MISSING',g.validate_lkg(x))
 def test_lkg_missing_rollback_receipt_rejected(self):
  x=copy.deepcopy(LKG); x['rollback_receipt_ref']=''; self.assertIn('LKG_ROLLBACK_RECEIPT_REF_MISSING',g.validate_lkg(x))
 def test_lkg_missing_effect_ledger_rejected(self):
  x=copy.deepcopy(LKG); x['effect_ledger_ref']=''; self.assertIn('LKG_EFFECT_LEDGER_REF_MISSING',g.validate_lkg(x))
 def test_lkg_bad_scope_digest_rejected(self):
  x=copy.deepcopy(LKG); x['scope_digest']='bad'; self.assertIn('LKG_SCOPE_DIGEST_INVALID',g.validate_lkg(x))
 def test_work_packages_ok(self): self.assertEqual(g.validate_work_packages(copy.deepcopy(WPS)),[])
 def test_work_packages_bad_ontology_phase_rejected(self):
  x=copy.deepcopy(WPS); x[0]['ontology_phase']='AGENT_HARNESS_LOOP'; self.assertIn('WP_BAD_ONTOLOGY_PHASE:M1',g.validate_work_packages(x))
 def test_work_packages_cycle_rejected(self):
  x=copy.deepcopy(WPS); x[0]['depends_on']=['M2']; self.assertIn('WP_CYCLE:M1',g.validate_work_packages(x))
 def test_work_packages_self_dep_rejected(self):
  x=copy.deepcopy(WPS); x[0]['depends_on']=['M1']; self.assertIn('WP_SELF_DEP:M1',g.validate_work_packages(x))
 def test_work_packages_unknown_dep_rejected(self):
  x=copy.deepcopy(WPS); x[1]['depends_on']=['M9']; self.assertIn('WP_UNKNOWN_DEP:M2->M9',g.validate_work_packages(x))
 def test_stale_closure(self):
  graph={'source':[],'claim':['source'],'afc':['claim'],'test':['afc'],'other':['source']}; self.assertEqual(g.stale_closure(graph,'claim'),['afc','claim','test'])
 def test_schema_examples_validate(self):
  schema=json.loads((ROOT/'deliverables/contracts/sunf-hmgf-contract-v3.schema.json').read_text(encoding='utf-8'))
  for p in sorted((ROOT/'deliverables/contracts/examples').glob('*.json')):
   with self.subTest(p.name): self.assertEqual(g.validate_json_schema_subset(schema,json.loads(p.read_text(encoding='utf-8'))),[])
 def test_schema_extra_field_rejected(self):
  schema=json.loads((ROOT/'deliverables/contracts/sunf-hmgf-contract-v3.schema.json').read_text(encoding='utf-8'))
  x=json.loads((ROOT/'deliverables/contracts/examples/example-handoff.json').read_text(encoding='utf-8')); x['extra']='bad'; self.assertTrue(g.validate_json_schema_subset(schema,x))
 def test_schema_boolean_const_rejects_integers(self):
  schema=json.loads((ROOT/'deliverables/contracts/sunf-hmgf-contract-v3.schema.json').read_text(encoding='utf-8'))
  h=json.loads((ROOT/'deliverables/contracts/examples/example-handoff.json').read_text(encoding='utf-8')); h['authority_granted']=0
  r=json.loads((ROOT/'deliverables/contracts/examples/example-release-decision.json').read_text(encoding='utf-8')); r['owner_ack']['confirmed']=1
  self.assertTrue(g.validate_json_schema_subset(schema,h))
  self.assertTrue(g.validate_json_schema_subset(schema,r))
 def test_schema_enum_json_type_strict(self):
  schema={'enum':[False,0]}
  self.assertEqual(g.validate_json_schema_subset(schema,False),[])
  self.assertEqual(g.validate_json_schema_subset(schema,0),[])
  self.assertTrue(g.validate_json_schema_subset({'enum':[False]},0))
 def test_authority_binding_requires_v3(self):
  schema=json.loads((ROOT/'deliverables/contracts/sunf-hmgf-contract-v3.schema.json').read_text(encoding='utf-8'))
  x=json.loads((ROOT/'deliverables/contracts/examples/example-authority-binding.json').read_text(encoding='utf-8'))
  self.assertEqual(g.validate_json_schema_subset(schema,x),[])
  x['schema_version']=1
  self.assertTrue(g.validate_json_schema_subset(schema,x))

if __name__=='__main__': unittest.main(verbosity=2)
