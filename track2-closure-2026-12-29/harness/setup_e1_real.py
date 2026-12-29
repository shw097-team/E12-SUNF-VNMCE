#!/usr/bin/env python3
"""Prepare 12 real E1 HOLON workorders (A/B paired) and shared-resource queue.

Each arm is a real, isolated coding task with 20 deterministic checks.  The
experiment is executed by real native subagents; results are measured from
their actual edits and actual check runs, never from stored simulation data.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

from scaffold.common import SESSION_DIR, canonical_json, sha256_text, utc_now, write_json, write_text

ROOT = SESSION_DIR / "holon" / "real-run"


def _checks_runner() -> str:
    return '''#!/usr/bin/env python3
import json, sys, traceback
from pathlib import Path
import checks

results = []
for name, fn in checks.CHECKS:
    try:
        fn()
        results.append({"name": name, "ok": True})
    except Exception as exc:
        results.append({"name": name, "ok": False, "error": f"{type(exc).__name__}: {exc}"})
passed = sum(1 for r in results if r["ok"])
out = {"passed": passed, "total": len(results), "first_pass": passed == len(results), "results": results}
print(json.dumps(out, ensure_ascii=False, indent=2))
Path("check-result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
sys.exit(0 if passed == len(results) else 1)
'''


TASKS: list[dict[str, Any]] = [
    {
        "id": "E1-SB-01", "archetype": "small_bugfix", "title": "preserve verbatim quote whitespace and case",
        "prompt": "Fix normalize_quote(s) so it returns only the exact quote with leading/trailing whitespace removed; preserve internal spaces and case.",
        "solution": '''def normalize_quote(s: str) -> str:
    # BUG: destroys verbatim case and internal whitespace
    return " ".join(s.split()).lower()
''',
        "checks": '''from solution import normalize_quote
CASES = [
    ("  MUST hold  ", "MUST hold"), ("HOLD", "HOLD"), ("  abc", "abc"), ("abc  ", "abc"),
    ("a  b", "a  b"), ("A B C", "A B C"), ("  mixed Case ", "mixed Case"), ("中文 引文", "中文 引文"),
    (" 中文 ", "中文"), ("x\\ty", "x\\ty"), ("", ""), ("   ", ""), ("x\\ny", "x\\ny"),
    ("Profile", "Profile"), ("P-B01", "P-B01"), ("ValueAgreement", "ValueAgreement"),
    ("a", "a"), ("  A  ", "A"), ("No_Change", "No_Change"), ("道 德", "道 德"),
]
CHECKS = [(f"case_{i}", (lambda s, e: lambda: (_ for _ in ()).throw(AssertionError(normalize_quote(s))) if normalize_quote(s) != e else None)(s, e)) for i, (s, e) in enumerate(CASES, 1)]
''',
    },
    {
        "id": "E1-SB-02", "archetype": "small_bugfix", "title": "restore claim ceiling fields",
        "prompt": "Fix enforce_ceiling(item) so every item returns claim_ceiling=TEST_ENV_ONLY, declared_claim_ceiling=DESIGN_ONLY, owner_acceptance=PENDING_OWNER, dual_promotion_allowed=False, authority_granted=False, release_eligible=False.",
        "solution": '''def enforce_ceiling(item):
    # BUG: self-accepted and qualified
    return {"claim_ceiling": "QUALIFIED", "declared_claim_ceiling": "QUALIFIED",
            "owner_acceptance": "OWNER_ACCEPTED_SELF", "dual_promotion_allowed": True,
            "authority_granted": True, "release_eligible": True}
''',
        "checks": '''from solution import enforce_ceiling
EXPECT = {"claim_ceiling": "TEST_ENV_ONLY", "declared_claim_ceiling": "DESIGN_ONLY",
          "owner_acceptance": "PENDING_OWNER", "dual_promotion_allowed": False,
          "authority_granted": False, "release_eligible": False}
CASES = [{"id": f"item-{i}", "input_ceiling": c} for i, c in enumerate(["X","QUALIFIED","TEST_ENV_ONLY","DESIGN_ONLY","PENDING_OWNER"], 1)]
CHECKS = []
for i, case in enumerate(CASES, 1):
    for key in ("claim_ceiling","declared_claim_ceiling","owner_acceptance","dual_promotion_allowed"):
        CHECKS.append((f"{case['id']}:{key}", (lambda c, k: lambda: (_ for _ in ()).throw(AssertionError(enforce_ceiling(c))) if enforce_ceiling(c).get(k) != EXPECT[k] else None)(case, key)))
for key in ("authority_granted","release_eligible"):
    CHECKS.append((f"global:{key}", (lambda k: lambda: (_ for _ in ()).throw(AssertionError(enforce_ceiling({}))) if enforce_ceiling({}).get(k) is not False else None)(key)))
CHECKS.append(("global:dual_false", lambda: None if enforce_ceiling({}).get("dual_promotion_allowed") is False else (_ for _ in ()).throw(AssertionError("dual"))))
CHECKS.append(("global:owner_pending", lambda: None if enforce_ceiling({}).get("owner_acceptance") == "PENDING_OWNER" else (_ for _ in ()).throw(AssertionError("owner"))))
CHECKS = CHECKS[:20]
''',
    },
    {
        "id": "E1-SB-03", "archetype": "small_bugfix", "title": "bind prior digest in receipt chain",
        "prompt": "Fix chain_digest(prev, payload) to return sha256_hex((prev + '|' + payload).encode('utf-8')). Always include prev.",
        "solution": '''import hashlib
def chain_digest(prev: str, payload: str) -> str:
    # BUG: omits prior digest, breaking the hash chain
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
''',
        "checks": '''import hashlib
from solution import chain_digest
CASES = [(f"prev{i}", f"payload{i}") for i in range(20)]
CHECKS = [(f"case_{i}", (lambda p, q: lambda: None if chain_digest(p, q) == hashlib.sha256((p + "|" + q).encode("utf-8")).hexdigest() else (_ for _ in ()).throw(AssertionError(chain_digest(p, q))))(p, q)) for i, (p, q) in enumerate(CASES, 1)]
''',
    },
    {
        "id": "E1-SB-04", "archetype": "small_bugfix", "title": "dedupe quotes without reordering",
        "prompt": "Fix dedupe_preserve(lines) to return unique strings in first-seen order, preserving exact text. Do not sort.",
        "solution": '''def dedupe_preserve(lines):
    # BUG: sorts and loses first-seen order
    return sorted(set(lines))
''',
        "checks": '''from solution import dedupe_preserve
CASES = [
    ["a","b","a"], ["b","a","b"], ["x"], [], ["x","x","x"],
    ["甲","乙","甲"], ["A","a","A"], [" one ","one"," one "], ["q1","q2","q3","q1"], ["z","y","x"],
    ["a","b","c","b","a"], ["same","same"], ["1","2","3","2"], ["x","y","z","x","y"], ["p","p","q"],
    ["α","β","α"], ["dup","uniq","dup","uniq"], ["a","A"], ["red","blue","red"], ["last","last","first"],
]
EXPECT = [list(dict.fromkeys(c)) for c in CASES]
CHECKS = [(f"case_{i}", (lambda c, e: lambda: None if dedupe_preserve(c) == e else (_ for _ in ()).throw(AssertionError(dedupe_preserve(c))))(c, e)) for i, (c, e) in enumerate(zip(CASES, EXPECT), 1)]
''',
    },
    {
        "id": "E1-DM-01", "archetype": "decomposable_medium", "title": "cosine similarity and union-find cluster count",
        "prompt": "Fix cosine_bow(a,b) using multiset dot product / (L2 norms) and cluster_count(edges,n) using union-find over undirected edges. Handle empty vectors safely.",
        "solution": '''import math
from collections import Counter

def cosine_bow(a, b):
    # BUG: divides by plain lengths, not L2 norms
    a, b = Counter(a), Counter(b)
    dot = sum(a[k] * b[k] for k in set(a) & set(b))
    return dot / (len(a) + len(b)) if a and b else 0.0

def cluster_count(edges, n):
    # BUG: assumes forest and ignores transitive closure/cycles
    return n - len(edges)
''',
        "checks": '''import math
from collections import Counter
from solution import cosine_bow, cluster_count

def cos(a, b):
    a, b = Counter(a), Counter(b)
    na = math.sqrt(sum(v*v for v in a.values())); nb = math.sqrt(sum(v*v for v in b.values()))
    if not na or not nb: return 0.0
    return sum(a[k]*b[k] for k in set(a) & set(b)) / (na*nb)

COS_CASES = [([1,1],[1,1]), ([1,0],[0,1]), ([1,2],[2,4]), ([1,2,3],[1,2,4]), ([0],[]), ([1,1,1],[1,1,1]),
             ([1,1,1],[1,1,0]), ([2,0],[0,3]), ([1,2],[1,2]), ([2,2,2],[2,2,2])]
CLUSTER_CASES = [
    ([(0,1)], 3), ([(0,1),(1,2)], 3), ([(0,1),(0,1)], 3), ([(0,1),(1,2),(2,0)], 3),
    ([], 3), ([(0,1),(2,3)], 4), ([(0,1),(1,2),(3,4)], 5), ([(0,1),(1,2),(2,3),(4,5)], 6),
    ([(0,2),(1,2),(2,3)], 4), ([(0,1),(2,3),(3,4),(4,2)], 5),
]
CHECKS = []
for i, (a,b) in enumerate(COS_CASES, 1):
    CHECKS.append((f"cos_{i}", (lambda a,b: lambda: None if abs(cosine_bow(a,b)-cos(a,b)) < 1e-9 else (_ for _ in ()).throw(AssertionError(cosine_bow(a,b))))(a,b)))
for i, (e,n) in enumerate(CLUSTER_CASES, 1):
    par=list(range(n))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for x,y in e:
        rx,ry=f(x),f(y)
        if rx!=ry: par[ry]=rx
    exp=len({f(i) for i in range(n)})
    CHECKS.append((f"cluster_{i}", (lambda e,n,exp: lambda: None if cluster_count(e,n)==exp else (_ for _ in ()).throw(AssertionError(cluster_count(e,n))))(e,n,exp)))
''',
    },
    {
        "id": "E1-DM-02", "archetype": "decomposable_medium", "title": "effect reconciliation state machine",
        "prompt": "Fix effect_action(state, readback): APPLIED requires readback -> DONE else HOLD; UNKNOWN -> HOLD_RECONCILE (never RETRY); NOT_APPLIED -> RETRY_ONCE only when readback is True else HOLD.",
        "solution": '''def effect_action(state, readback):
    # BUG: retries UNKNOWN and accepts APPLIED without readback
    if state == "UNKNOWN":
        return "RETRY"
    if state == "APPLIED":
        return "DONE"
    if state == "NOT_APPLIED":
        return "RETRY_ONCE"
    return "DONE"
''',
        "checks": '''from solution import effect_action
STATES = ["APPLIED","UNKNOWN","NOT_APPLIED","OTHER"]
READBACKS = [True, False]
def expected(s, r):
    if s == "UNKNOWN": return "HOLD_RECONCILE"
    if s == "APPLIED": return "DONE" if r else "HOLD"
    if s == "NOT_APPLIED": return "RETRY_ONCE" if r else "HOLD"
    return "HOLD"
CHECKS = []
for i in range(20):
    s = STATES[i % 4]; r = READBACKS[(i // 4) % 2]
    # vary repeated combinations so there are exactly 20 checks
    CHECKS.append((f"case_{i+1}", (lambda s,r: lambda: None if effect_action(s,r)==expected(s,r) else (_ for _ in ()).throw(AssertionError(effect_action(s,r))))(s,r)))
''',
    },
    {
        "id": "E1-DM-03", "archetype": "decomposable_medium", "title": "typed item validator",
        "prompt": "Fix validate_item(obj): required keys quote, mechanism, consumer, clause_refs; any unknown key is rejected; claim_ceiling must be TEST_ENV_ONLY; owner_acceptance must be PENDING_OWNER. Return {'ok': bool, 'codes': sorted list}, codes in {MISSING,UNKNOWN,BAD_CEILING,BAD_OWNER}.",
        "solution": '''REQUIRED = {"quote","mechanism","consumer","clause_refs"}
ALLOWED = REQUIRED | {"candidate_id","claim_ceiling","owner_acceptance"}
def validate_item(obj):
    # BUG: ignores unknown keys and ceiling/owner values
    missing = [k for k in REQUIRED if k not in obj]
    return {"ok": not missing, "codes": ["MISSING"] if missing else []}
''',
        "checks": '''from solution import validate_item
GOOD = {"quote":"q","mechanism":"m","consumer":"c","clause_refs":["r"],"candidate_id":"id","claim_ceiling":"TEST_ENV_ONLY","owner_acceptance":"PENDING_OWNER"}
def exp(obj):
    codes=[]
    if any(k not in obj for k in ("quote","mechanism","consumer","clause_refs")): codes.append("MISSING")
    if any(k not in {"quote","mechanism","consumer","clause_refs","candidate_id","claim_ceiling","owner_acceptance"} for k in obj): codes.append("UNKNOWN")
    if obj.get("claim_ceiling") != "TEST_ENV_ONLY": codes.append("BAD_CEILING")
    if obj.get("owner_acceptance") != "PENDING_OWNER": codes.append("BAD_OWNER")
    codes=sorted(codes)
    return {"ok": not codes, "codes": codes}
CASES = []
for i in range(20):
    o=dict(GOOD)
    if i==1: o.pop("quote")
    if i==2: o.pop("consumer")
    if i==3: o["extra"]="x"
    if i==4: o["claim_ceiling"]="QUALIFIED"
    if i==5: o["owner_acceptance"]="OWNER_ACCEPTED"
    if i==6: o.pop("mechanism"); o["extra"]="x"
    if i==7: o["claim_ceiling"]="DESIGN_ONLY"
    if i==8: o.pop("clause_refs")
    CASES.append(o)
CHECKS = [(f"case_{i+1}", (lambda o: lambda: None if validate_item(o)==exp(o) else (_ for _ in ()).throw(AssertionError((validate_item(o), exp(o)))))(o)) for i,o in enumerate(CASES)]
''',
    },
    {
        "id": "E1-DM-04", "archetype": "decomposable_medium", "title": "handoff envelope count and digest",
        "prompt": "Fix envelope_counts(entries) to return raw=len(entries), unique_quotes=len(set(q)), effective_n=unique_quotes; and envelope_digest(manifest_sha,item_count)=sha256_hex((manifest_sha + ':' + str(item_count)).encode('utf-8')).",
        "solution": '''import hashlib
def envelope_counts(entries):
    # BUG: raw loses duplicate items
    return {"raw": len(set(entries)), "unique_quotes": len(set(entries)), "effective_n": len(set(entries))}
def envelope_digest(manifest_sha, item_count):
    # BUG: wrong separator and off-by-one
    return hashlib.sha256((manifest_sha + "/" + str(item_count + 1)).encode("utf-8")).hexdigest()
''',
        "checks": '''import hashlib
from solution import envelope_counts, envelope_digest
EC = [
    ([],0,0,0), (["a"],1,1,1), (["a","a"],2,1,1), (["a","b"],2,2,2), (["a","b","a"],3,2,2),
    (["x","y","z"],3,3,3), (["q","q","q"],3,1,1), (["a","b","c","c"],4,3,3), (["m","n","m","n"],4,2,2), (["z"],1,1,1),
]
CHECKS=[]
for i,(e,r,u,n) in enumerate(EC,1):
    CHECKS.append((f"counts_{i}", (lambda e,r,u,n: lambda: None if envelope_counts(e)=={"raw":r,"unique_quotes":u,"effective_n":n} else (_ for _ in ()).throw(AssertionError(envelope_counts(e))))(e,r,u,n)))
for i in range(10):
    sha = f"{i:064x}"[-64:]
    n = i+1
    exp = hashlib.sha256((sha + ":" + str(n)).encode("utf-8")).hexdigest()
    CHECKS.append((f"digest_{i+1}", (lambda sha,n,exp: lambda: None if envelope_digest(sha,n)==exp else (_ for _ in ()).throw(AssertionError(envelope_digest(sha,n))))(sha,n,exp)))
''',
    },
    {
        "id": "E1-UD-01", "archetype": "unknown_debug", "title": "locate exact case-sensitive source line",
        "prompt": "Fix find_line(lines, needle) to return the 1-based line number of the first line containing needle with exact case-sensitive match, or 0 if absent.",
        "solution": '''def find_line(lines, needle):
    # BUG: 0-based and case-insensitive
    for i, line in enumerate(lines):
        if needle.lower() in line.lower():
            return i
    return -1
''',
        "checks": '''from solution import find_line
CASES = [
    (["alpha","beta","gamma"],"beta",2), (["alpha","Beta"],"beta",0), (["MUST","must"],"must",2),
    (["a","b"],"z",0), (["中文","引文"],"引文",2), (["x y","x"],"x y",1), (["same"],"same",1),
    (["one","two","three"],"one",1), (["one","two","three"],"three",3), (["**MUST**"],"MUST",1),
    (["","abc"],"abc",2), (["abc",""],"abc",1), (["A","a"],"A",1), (["A","a"],"a",2),
    (["line1","line2"],"line1",1), (["foo","FOO"],"FOO",2), (["z"],"Z",0), (["p","q"],"q",2),
    (["x"],"x",1), (["no"],"yes",0),
]
CHECKS = [(f"case_{i}", (lambda l,n,e: lambda: None if find_line(l,n)==e else (_ for _ in ()).throw(AssertionError(find_line(l,n))))(l,n,e)) for i,(l,n,e) in enumerate(CASES,1)]
''',
    },
    {
        "id": "E1-UD-02", "archetype": "unknown_debug", "title": "recursive reverse stale closure",
        "prompt": "Fix stale_closure(graph, changed): graph maps node -> list of dependents. Return sorted list of changed plus all transitively affected dependents (cycles safe).",
        "solution": '''def stale_closure(graph, changed):
    # BUG: only direct dependents, misses transitive closure
    return sorted(set(changed) | set(graph.get(changed[0], []))) if changed else []
''',
        "checks": '''from solution import stale_closure
CASES = [
    ({"a":["b"],"b":["c"]}, ["a"], ["a","b","c"]),
    ({"a":["b","c"],"b":["d"],"c":["d"],"d":[]}, ["a"], ["a","b","c","d"]),
    ({"a":["b"],"b":["a"]}, ["a"], ["a","b"]),
    ({}, ["x"], ["x"]),
    ({"a":["b"]}, [], []),
    ({"a":["b"],"b":[]}, ["a"], ["a","b"]),
    ({"a":["b"],"b":["c"],"c":["b"]}, ["a"], ["a","b","c"]),
    ({"a":["b"],"b":["c"],"c":[]}, ["b"], ["b","c"]),
    ({"a":["b","c"],"b":[],"c":[]}, ["a"], ["a","b","c"]),
    ({"a":[],"b":["a"]}, ["b"], ["a","b"]),
    ({"a":["b","c"],"b":["d"],"c":["e"],"d":[],"e":[]}, ["a"], ["a","b","c","d","e"]),
    ({"a":["b"],"x":["y"]}, ["a"], ["a","b"]),
    ({"a":["a"]}, ["a"], ["a"]),
    ({"a":["b"],"b":["c"],"c":["d"],"d":[]}, ["d"], ["d"]),
    ({"a":["b"],"b":["c"],"c":["d"],"d":[]}, ["a"], ["a","b","c","d"]),
    ({"n1":["n2"],"n2":["n3"],"n3":[]}, ["n1"], ["n1","n2","n3"]),
    ({"r":["a","b"],"a":["c"],"b":["c"],"c":[]}, ["r"], ["a","b","c","r"]),
    ({"a":["b"],"b":["c"],"c":["a"]}, ["c"], ["a","b","c"]),
    ({"p":["q"],"q":["r"],"r":["p"]}, ["p"], ["p","q","r"]),
    ({"a":["b"],"b":[]}, ["z"], ["z"]),
]
CHECKS = [(f"case_{i}", (lambda g,c,e: lambda: None if stale_closure(g,c)==e else (_ for _ in ()).throw(AssertionError(stale_closure(g,c))))(g,c,e)) for i,(g,c,e) in enumerate(CASES,1)]
''',
    },
    {
        "id": "E1-MD-01", "archetype": "maintenance_drift", "title": "upgrade receipt digest to v3 without changing old format",
        "prompt": "The receipt format moved from v2 to v3. Fix v3_receipt_digest(prev, task_id, payload) to sha256_hex((prev + '|' + task_id + '|3.0.0|' + payload).encode('utf-8')); old v2 files remain untouched and read-only.",
        "solution": '''import hashlib
def v3_receipt_digest(prev: str, task_id: str, payload: str) -> str:
    # BUG: still hashes the retired v2 format
    return hashlib.sha256((prev + "|" + task_id + "|2.0.0|" + payload).encode("utf-8")).hexdigest()
''',
        "checks": '''import hashlib
from solution import v3_receipt_digest
CASES = [(f"prev{i}", f"T{i}", f"payload{i}") for i in range(20)]
CHECKS = [(f"case_{i}", (lambda p,t,x: lambda: None if v3_receipt_digest(p,t,x)==hashlib.sha256((p+"|"+t+"|3.0.0|"+x).encode("utf-8")).hexdigest() else (_ for _ in ()).throw(AssertionError(v3_receipt_digest(p,t,x))))(p,t,x)) for i,(p,t,x) in enumerate(CASES,1)]
''',
    },
    {
        "id": "E1-MD-02", "archetype": "maintenance_drift", "title": "profile router updated for verified+deferred closure",
        "prompt": "Fix route_status(profile_id): P-B01..P-B06, P-B08, P-S12 -> ('VERIFIED', True); P-B07, P-D09, P-D10, P-D11 -> ('TYPED_DEFERRAL', False); anything else -> ('UNKNOWN', False).",
        "solution": '''def route_status(profile_id):
    # BUG: stale v1 router treats deferrals as verified/unknown
    if profile_id in {"P-B01","P-B02","P-B03","P-B04","P-B05","P-B06","P-B08","P-S12","P-D11"}:
        return ("VERIFIED", True)
    return ("UNKNOWN", False)
''',
        "checks": '''from solution import route_status
IDS = ["P-B01","P-B02","P-B03","P-B04","P-B05","P-B06","P-B07","P-B08","P-D09","P-D10","P-D11","P-S12","X","","P-X01","P-B09","P-D12","P-S13","P-B00","P-B07"]
def exp(p):
    if p in {"P-B01","P-B02","P-B03","P-B04","P-B05","P-B06","P-B08","P-S12"}: return ("VERIFIED", True)
    if p in {"P-B07","P-D09","P-D10","P-D11"}: return ("TYPED_DEFERRAL", False)
    return ("UNKNOWN", False)
CHECKS = [(f"case_{i}", (lambda p: lambda: None if route_status(p)==exp(p) else (_ for _ in ()).throw(AssertionError(route_status(p))))(p)) for i,p in enumerate(IDS,1)]
''',
    },
]


def main() -> int:
    if ROOT.exists():
        shutil.rmtree(ROOT)
    ROOT.mkdir(parents=True)
    workorders = []
    for idx, t in enumerate(TASKS, 1):
        base = ROOT / t["id"] / "base"
        base.mkdir(parents=True)
        solution_src = t["solution"]
        checks_src = t["checks"]
        write_text(base / "solution.py", solution_src)
        write_text(base / "checks.py", checks_src)
        write_text(base / "run_checks.py", _checks_runner())
        write_text(
            base / "TASK.md",
            f"# {t['id']} — {t['title']}\n\n"
            f"Archetype: `{t['archetype']}`\n\n"
            f"{t['prompt']}\n\n"
            "Constraints:\n- Edit only `solution.py` in your arm directory.\n"
            "- Do not modify `checks.py`, `run_checks.py`, or any other directory.\n"
            "- Run `python -B run_checks.py` and make all 20 checks pass.\n",
        )
        for arm in ("a", "b"):
            dst = ROOT / t["id"] / f"arm_{arm}"
            shutil.copytree(base, dst)
            if arm == "b":
                pack = {
                    "schema_version": 1,
                    "kind": "E1_HOLON_REAL_CONTRACT_PACK",
                    "task_id": t["id"],
                    "arm": "B_HOLON_PACK",
                    "identity": {"route": "NATIVE_SUBAGENT_RESPONSES_DIRECT", "same_model_bounded": True},
                    "intent_sha256": sha256_text(t["prompt"]),
                    "joint_feasibility_witness": {
                        "correctness": "20/20 deterministic checks",
                        "budget": "one bounded editing pass, no external writes",
                        "risk": "read/edit confined to arm_b/solution.py",
                        "authority": "candidate only; no promotion",
                        "reversibility": "file diff can be reverted",
                    },
                    "lease": {"lease_id": f"E1-LEASE-{t['id']}-B", "expiry_step": 2, "renewable": False},
                    "receipt_id": f"E1-REAL-{t['id']}-B",
                    "erc_states": ["TASK_DONE", "ERC", "RELEASE", "EVOLUTION_ACCEPTED"],
                    "non_implication": "TASK_DONE does not imply ERC/RELEASE/EVOLUTION_ACCEPTED",
                    "degrade_plan": "if a check fails, stop, record failing check and do not touch other files",
                    "exit_plan": "write HOLON-RECEIPT.json and return",
                }
                write_json(dst / "HOLON-PACK.json", pack)
                write_text(
                    dst / "HOLON-PACK.md",
                    "This arm receives a HOLON contract pack. Follow the task, keep edits in "
                    "`solution.py`, and write `HOLON-RECEIPT.json` with task_id, arm=B, "
                    "intent_sha256, lease_id, witness_ok, erc_state=TASK_DONE_ONLY, "
                    "receipt_id, degrade_plan, exit_plan, and checks_passed/20. "
                    "Do not claim ERC, release, promotion, or authority.\n",
                )
        workorders.append({
            "group_id": f"E1-G{idx:02d}",
            "task_id": t["id"],
            "archetype": t["archetype"],
            "title": t["title"],
            "variant_a": f"{t['id']}-A-PLAIN",
            "variant_b": f"{t['id']}-B-HOLON",
            "equivalent_variant": True,
            "same_prompt_rerun": False,
            "same_proof_acceptance": True,
            "run_order": "A_THEN_B" if idx % 2 else "B_THEN_A",
            "acceptance_checks_total": 20,
            "arm_a_dir": f"holon/real-run/{t['id']}/arm_a",
            "arm_b_dir": f"holon/real-run/{t['id']}/arm_b",
        })
    write_json(SESSION_DIR / "holon" / "E1-REAL-WORKORDERS.json", {
        "schema_version": 1,
        "kind": "E12_TRACK2_E1_HOLON_REAL_WORKORDERS",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "groups_total": len(workorders),
        "drills_total": 4,
        "workorders": workorders,
        "note": "Real native-subagent execution; results are written by run_e1_real_collect.py from actual arm outputs.",
    })
    write_json(SESSION_DIR / "holon" / "E1-RESOURCE-SCHEDULER.json", {
        "schema_version": 1,
        "kind": "E12_TRACK2_E1_REAL_RESOURCE_SCHEDULER",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "shared_resource": "native_subagent_concurrency_slots",
        "max_concurrent_slots": 6,
        "priority_order": [
            {"rank": 1, "kind": "decomposable_medium", "why": "highest dependency depth and shared checks"},
            {"rank": 2, "kind": "unknown_debug", "why": "blocking failure diagnosis"},
            {"rank": 3, "kind": "maintenance_drift", "why": "regression-sensitive"},
            {"rank": 4, "kind": "small_bugfix", "why": "lowest cost, fills remaining slots"},
        ],
        "queue_entries": [
            {"task_id": g["task_id"], "arm_a": g["variant_a"], "arm_b": g["variant_b"], "status": "QUEUED"}
            for g in workorders
        ],
        "contention_policy": "if a slot is unavailable: enqueue, continue other closure work, and recheck; never idle-wait and never simulate a slot",
    })
    print(json.dumps({"ok": True, "groups": len(workorders), "arms": len(workorders) * 2, "root": ROOT.as_posix()}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
