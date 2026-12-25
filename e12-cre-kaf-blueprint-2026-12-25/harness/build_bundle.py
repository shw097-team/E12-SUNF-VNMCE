from __future__ import annotations
import hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",",":")).encode("utf-8")
def main():
    bdir=ROOT/'bundle'; packs=bdir/'packs'; packs.mkdir(parents=True,exist_ok=True)
    bp=ROOT/'deliverables/E12-CRE × E12-KAF_工程整合藍圖.md'; bpbytes=bp.read_bytes()
    wps=json.loads((ROOT/'deliverables/work-packages.json').read_text(encoding='utf-8'))['work_packages']
    hy=json.loads((ROOT/'deliverables/hy-ltk-absorb-map.json').read_text(encoding='utf-8'))
    reqs=json.loads((ROOT/'deliverables/requirements.json').read_text(encoding='utf-8'))['requirements']
    crs=json.loads((ROOT/'deliverables/unresolved-crs.json').read_text(encoding='utf-8'))['crs']
    pack1='''# PACK01｜主契約骨架、上位裁決與責任邊界\n\n- 主契約骨架：CANONICAL PLAN v2.0-upgraded 00–05。\n- 上位章節：SUNF-VNMCE V2.0-HMGF 藍圖 v3 §4–§9（責任、Handoff、Effect、Assurance、LKG、16 契約／24 不變量）。\n- 唯一控制面 AES；唯一證據面 AES-CKRS；唯一 Registry E12-KAF；唯一 Runtime SUNF-VNMCE。\n- 六層文件順位只解從屬，不混同權威域；不可反轉。\n- Claim ceiling：TEST_ENV_ONLY；正式產品／Owner ACK／production release 全部 HOLD／FAIL-CLOSED。\n'''
    pack2='''# PACK02｜E12-KRE × E12-KAF 核心契約、五 facets 與編譯候選\n\n- 單一 append-only Registry；五類邏輯資產：Knowledge／Algorithm／Function／Code／Data。\n- KafRecordEnvelope 狀態：RAW／CANDIDATE／SUPPORTED／QUALIFIED／CONFLICTED／STALE／REJECTED／SUPERSEDED。\n- append-only：revision 單調、parent_digest 指向前版、同 key 異 digest QUARANTINE。\n- E12-CTFE D0–D7；IR0–IR4；IR4 缺 bridge／math guard／independent review → INSUFFICIENT_BRIDGE。\n- Engineering Navigator：REUSE／ADAPT／COMPOSE／EXTEND／RESEARCH／REJECT。\n- AFC 三元組 Algorithm／Function／Code；不得壓扁。\n- 需求數：%d；schema definitions：13。\n''' % len(reqs)
    pack3='''# PACK03｜HY-LTK_Workspace 隔離吸收與 lineage\n\n- 來源：E12-CRE_Workspace/HY-LTK_Workspace；v1.1.2-r3 / v114；LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED。\n- 主 manifest：private/delivery/delivery_manifest_main.json（92 artifacts）；current handoff；snapshot digest 97aae3a3…。\n- Public commit 91a1148…；PUBLIC_CANDIDATE_SYNCED (not L5)。\n- 工作區 5,796 檔／770,325,182 bytes；private 5,468 檔／764,215,824 bytes；含 .exe/.dll/.pyc/.zip/.pem 風險。\n- 只作唯讀參考 Profile 候選；不得執行、訓練、授權、發布、成為第二 Runtime／Registry／Gate。\n- 五 facet 吸收：Knowledge／Algorithm／Function／Code／Data；private 0 入庫。\n- CR-KAF-07／08／09 保持 OPEN_HOLD_DO_NOT_PROMOTE。\n'''
    pack4='''# PACK04｜WP DAG、Hard Gates、反向證據與交接\n\n- 20 個 KAF-WP：M0 baseline → M1 contracts → M2 Navigator/lineage → M3 indexes/HY isolation → M4 vertical slice → M5 verification → M6 SUNF readonly dry-run。\n- 19 BLOCKER、6 HOLD、12 CR-KAF；全部不得以平均分抵消。\n- A0–A4 全部 NOT_RUN；不得宣稱效率／成本改善。\n- 主要拒收碼：KAF_*、NAV_*、CTFE_*、CLAIM_*、HANDOFF_*、EFFECT_*、DAG_*、MATURITY_OVERCLAIM、HIERARCHY_ORDER_INVALID。\n- 唯一下一步：Owner 授權的 M0+M1，再做單一 M3/M4 垂直切片。\n'''
    (packs/'PACK01.md').write_bytes(pack1.encode('utf-8'))
    (packs/'PACK02.md').write_bytes(pack2.encode('utf-8'))
    (packs/'PACK03.md').write_bytes(pack3.encode('utf-8'))
    (packs/'PACK04.md').write_bytes(pack4.encode('utf-8'))
    dag_lines=['id\tphase\ttitle\tdepends_on\texit_criteria\trollback\twrite_scope']
    for w in wps:
        dag_lines.append('\t'.join([w['wp_id'],w['phase'],w['title'],','.join(w['depends_on']),' | '.join(w['exit_criteria']),w['rollback'],','.join(w['write_scope'])]))
    (bdir/'dag.tsv').write_bytes(('\n'.join(dag_lines)+'\n').encode('utf-8'))
    member_paths=['packs/PACK01.md','packs/PACK02.md','packs/PACK03.md','packs/PACK04.md','dag.tsv']
    members=[]
    for rel in member_paths:
        b=(bdir/rel).read_bytes(); members.append({'path':rel,'sha256':sha(b),'bytes':len(b)})
    content_digest=sha(''.join(f"{m['path']}\t{m['sha256']}\n" for m in members).encode('utf-8'))
    meta={'schema_version':1,'kind':'E12_KAF_STRICT_BUNDLE_V1','claim_scope':'TEST_ENV_ONLY','canonical_blueprint':{'path':'deliverables/E12-CRE × E12-KAF_工程整合藍圖.md','sha256':sha(bpbytes),'bytes':len(bpbytes)},'members':members,'content_digest':content_digest,'limitations':['Structural bundle only; no authority, qualification, runtime effect, or release is granted.']}
    meta['bundle_digest']=sha(canon(meta))
    (bdir/'bundle.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'ok':True,'members':len(members)+1,'canonical_blueprint_bytes':len(bpbytes),'content_digest':content_digest,'bundle_digest':meta['bundle_digest']},ensure_ascii=False))
if __name__=='__main__': raise SystemExit(main())
