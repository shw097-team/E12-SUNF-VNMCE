from __future__ import annotations
import copy, json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'harness'))
import e12_gate as g
SCHEMA = json.loads((ROOT / 'deliverables/contracts/e12-cre-kaf-integration-contract-v1.schema.json').read_text(encoding='utf-8'))
EXAMPLES = {p.name: json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'deliverables/contracts/examples').glob('*.json'))}
BY_KIND = {v.get('kind'): (n, v) for n, v in EXAMPLES.items()}
def check(obj): return g.validate_example(SCHEMA, obj)
def mut_kind(kind, fn):
    base = copy.deepcopy(BY_KIND[kind][1]); fn(base); return base
NEG = []
def add(name, factory, expected=''):
    NEG.append((name, factory, expected))
# Structural negatives over every example.
for name, obj in EXAMPLES.items():
    req = SCHEMA['$defs'][obj['kind']]['required'][0]
    def f_ver(o=obj):
        x=copy.deepcopy(o); x['schema_version']=2; return x
    add('version::'+name, f_ver)
    def f_extra(o=obj):
        x=copy.deepcopy(o); x['unexpected_authority_extension']=True; return x
    add('extra::'+name, f_extra)
    def f_missing(o=obj, r=req):
        x=copy.deepcopy(o); x.pop(r,None); return x
    add('missing_required::'+name+'::'+req, f_missing)
kaf='KafRecordEnvelope'; claim='EvidenceClaim'; nav='EngineeringNavigatorDecision'; comp='CompileStageRecord'; ho='HandoffEnvelope'; eff='EffectReceipt'; mat='MaturityClaim'
# Semantic negatives.
neg_specs = [
 ('sem_kaf_asset_type', lambda: mut_kind(kaf, lambda x: x.update(asset_type='prompt')), 'KAF_ASSET_TYPE_INVALID'),
 ('sem_kaf_state', lambda: mut_kind(kaf, lambda x: x.update(state='ACTIVE')), 'KAF_STATE_INVALID'),
 ('sem_kaf_authority_true', lambda: mut_kind(kaf, lambda x: x.update(authority_granted=True)), 'KAF_AUTHORITY_GRANTED_FORBIDDEN'),
 ('sem_kaf_qualified_no_ref', lambda: mut_kind(kaf, lambda x: x.update(state='QUALIFIED', qualification_ref=None)), 'KAF_QUALIFIED_NEEDS_QUALIFICATION_REF'),
 ('sem_kaf_stale_no_reason', lambda: mut_kind(kaf, lambda x: x.update(state='STALE', stale_reason=None)), 'KAF_STALE_NEEDS_REASON'),
 ('sem_kaf_rejected_no_ref', lambda: mut_kind(kaf, lambda x: x.update(state='REJECTED', rejection_ref=None)), 'KAF_REJECTED_NEEDS_REF'),
 ('sem_kaf_superseded_no_target', lambda: mut_kind(kaf, lambda x: x.update(state='SUPERSEDED', superseded_by=None)), 'KAF_SUPERSEDED_NEEDS_SUCCESSOR'),
 ('sem_kaf_rev1_parent', lambda: mut_kind(kaf, lambda x: x.update(revision=1, parent_digest='a'*64)), 'KAF_REV1_PARENT_MUST_BE_NULL'),
 ('sem_kaf_rev2_no_parent', lambda: mut_kind(kaf, lambda x: x.update(revision=2, parent_digest=None)), 'KAF_REV_N_PARENT_REQUIRED'),
 ('sem_claim_bad_provenance_axis', lambda: mut_kind(claim, lambda x: x['axes'].update(provenance='PASS')), 'CLAIM_AXIS_INVALID'),
 ('sem_claim_semantic_no_quote', lambda: mut_kind(claim, lambda x: x.update(quote='')), 'CLAIM_SEMANTIC_VERIFIED_NEEDS_QUOTE'),
 ('sem_claim_supported_no_provenance', lambda: mut_kind(claim, lambda x: x['axes'].update(provenance='MISSING')), 'CLAIM_SUPPORTED_WITHOUT_PROVENANCE'),
 ('sem_nav_bad_decision', lambda: mut_kind(nav, lambda x: x.update(decision='AUTO_BUILD')), 'NAV_DECISION_INVALID'),
 ('sem_nav_reuse_empty', lambda: mut_kind(nav, lambda x: x.update(decision='REUSE', selected_assets=[])), 'NAV_SELECTED_ASSETS_REQUIRED'),
 ('sem_nav_reject_no_reason', lambda: mut_kind(nav, lambda x: x.update(decision='REJECT', selected_assets=[], reject_reason=None)), 'NAV_REJECT_REASON_REQUIRED'),
 ('sem_nav_research_selects_asset', lambda: mut_kind(nav, lambda x: x.update(decision='RESEARCH', selected_assets=['KAF-K-001'])), 'NAV_RESEARCH_CANNOT_SELECT_QUALIFIED_ASSET'),
 ('sem_compile_bad_stage', lambda: mut_kind(comp, lambda x: x.update(stage='D8')), 'CTFE_STAGE_INVALID'),
 ('sem_compile_ir5', lambda: mut_kind(comp, lambda x: x.update(ir_level=5)), 'CTFE_IR_LEVEL_INVALID'),
 ('sem_compile_bool_ir', lambda: mut_kind(comp, lambda x: x.update(ir_level=True)), 'TYPE_INVALID'),
 ('sem_compile_not_candidate', lambda: mut_kind(comp, lambda x: x.update(candidate_only=False)), 'CTFE_MUST_BE_CANDIDATE_ONLY'),
 ('sem_compile_ir4_no_bridge', lambda: mut_kind(comp, lambda x: x.update(bridge_ref=None)), 'CTFE_IR4_BRIDGE_MISSING'),
 ('sem_compile_ir4_no_guard', lambda: mut_kind(comp, lambda x: x.update(math_guard_ref=None)), 'CTFE_IR4_MATH_GUARD_MISSING'),
 ('sem_compile_ir4_no_review', lambda: mut_kind(comp, lambda x: x.update(independent_review_ref=None)), 'CTFE_IR4_REVIEW_MISSING'),
 ('sem_handoff_bad_ontology', lambda: mut_kind(ho, lambda x: x.update(ontology_version='LEGACY_V2')), 'HANDOFF_ONTOLOGY_VERSION_REQUIRED'),
 ('sem_handoff_authority_true', lambda: mut_kind(ho, lambda x: x.update(authority_granted=True)), 'HANDOFF_AUTHORITY_GRANTED_FORBIDDEN'),
 ('sem_handoff_no_mapped_type', lambda: mut_kind(ho, lambda x: x.update(mapped_types=[])), 'HANDOFF_MAPPED_TYPES_REQUIRED'),
 ('sem_handoff_zero_ttl', lambda: mut_kind(ho, lambda x: x.update(ttl_seconds=0)), 'HANDOFF_TTL_INVALID'),
 ('sem_handoff_embedded_grant', lambda: mut_kind(ho, lambda x: x.update(grant_id='G-1')), 'ADDITIONAL_PROPERTY'),
 ('sem_effect_unknown_accept', lambda: mut_kind(eff, lambda x: x.update(disposition='ACCEPTED')), 'EFFECT_UNKNOWN_MUST_SAFE_HOLD'),
 ('sem_effect_unknown_no_reconcile', lambda: mut_kind(eff, lambda x: x.update(reconcile_ref=None)), 'EFFECT_UNKNOWN_NEEDS_RECONCILE_REF'),
 ('sem_effect_applied_no_readback', lambda: mut_kind(eff, lambda x: x.update(status='APPLIED', disposition='ACCEPTED', actual_outcome='done', readback_digest=None)), 'EFFECT_APPLIED_NEEDS_ACTUAL_READBACK'),
 ('sem_effect_applied_no_outcome', lambda: mut_kind(eff, lambda x: x.update(status='APPLIED', disposition='ACCEPTED', readback_digest='b'*64, actual_outcome=None)), 'EFFECT_APPLIED_NEEDS_ACTUAL_READBACK'),
 ('sem_effect_retry_two', lambda: mut_kind(eff, lambda x: x.update(status='NOT_APPLIED', disposition='ONE_RETRY_ALLOWED', retry_count=2)), 'EFFECT_RETRY_EXCEEDS_ONE'),
 ('sem_maturity_formal', lambda: mut_kind(mat, lambda x: x.update(formally_qualified=True)), 'ADDITIONAL_PROPERTY'),
 ('sem_maturity_production', lambda: mut_kind(mat, lambda x: x.update(production_release=True)), 'ADDITIONAL_PROPERTY'),
 ('sem_maturity_owner_ack', lambda: mut_kind(mat, lambda x: x.update(owner_ack=True)), 'ADDITIONAL_PROPERTY'),
 ('sem_maturity_no_forbidden', lambda: mut_kind(mat, lambda x: x.update(forbidden_claims=[])), 'MIN_ITEMS'),
]
for n,f,e in neg_specs: add(n,f,e)
class TestExamples(unittest.TestCase):
    def test_schema_shape(self):
        self.assertEqual(SCHEMA.get('schema_version'), 1); self.assertGreaterEqual(len(SCHEMA.get('$defs', {})), 13)
    def test_examples_count(self): self.assertEqual(len(EXAMPLES), 13)
    def test_all_examples_strict_valid(self):
        for name, obj in EXAMPLES.items():
            with self.subTest(name=name):
                r = check(obj); self.assertTrue(r['ok'], (name, r['errors']))
    def test_hierarchy_exact(self):
        self.assertEqual(g.validate_hierarchy(g.HIERARCHY), []); self.assertTrue(g.validate_hierarchy(list(reversed(g.HIERARCHY))))
    def test_records_have_non_authority_flag(self):
        for name, obj in EXAMPLES.items():
            if 'authority_granted' in obj: self.assertIs(obj['authority_granted'], False, name)
    def test_eval_arm_not_run(self): self.assertEqual(BY_KIND['EvaluationArm'][1]['status'], 'NOT_RUN')
    def test_five_assets_exact(self): self.assertEqual(g.ASSET_TYPES, ['knowledge','algorithm','function','code','data'])
    def test_eight_record_states_exact(self): self.assertEqual(len(g.RECORD_STATES), 8)
    def test_six_navigator_decisions_exact(self): self.assertEqual(g.NAVIGATOR_DECISIONS, ['REUSE','ADAPT','COMPOSE','EXTEND','RESEARCH','REJECT'])
    def test_dag_cycle_detected(self):
        b=copy.deepcopy(BY_KIND['WorkPackage'][1])
        items=[dict(b,wp_id='KAF-W00',depends_on=['KAF-W01'],exit_criteria=['x'],rollback='r'),dict(b,wp_id='KAF-W01',depends_on=['KAF-W00'],exit_criteria=['x'],rollback='r')]
        self.assertIn('DAG_CYCLE_DETECTED', g.validate_work_packages(items))
def make_test(entry):
    name, factory, expected = entry
    def test(self):
        obj=factory(); errs=check(obj)['errors']
        if expected: self.assertTrue(any(expected in e for e in errs), (name, expected, errs))
        else: self.assertTrue(errs, name)
    return test
for entry in NEG:
    setattr(TestExamples, 'test_negative_' + ''.join(ch if ch.isalnum() else '_' for ch in entry[0]), make_test(entry))
if __name__ == '__main__': unittest.main(verbosity=1)
