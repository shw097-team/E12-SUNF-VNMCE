import os, json, re
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
# strip BOM from md if present
p = os.path.join(lane, "lane-blueprints-report.md")
raw = open(p, "rb").read()
print("md starts", raw[:6])
if raw.startswith(b"\xef\xbb\xbf"):
    open(p, "wb").write(raw[3:])
    print("BOM stripped")
s = open(p, encoding="utf-8").read()
print("report chars", len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)), "lines", s.count("\n")+1)
for fn in ["lane-blueprints-evidence.json","lane-blueprints-coverage.json","lane-blueprints-questions.json"]:
    p2=os.path.join(lane, fn); b=open(p2,"rb").read()
    print(fn, "bytes", len(b), "BOM", b[:3]==b"\xef\xbb\xbf", "JSON ok", bool(json.loads(b.decode("utf-8-sig"))))
ev=json.load(open(os.path.join(lane,"lane-blueprints-evidence.json"),encoding="utf-8"))
print("evidence", len(ev), "distinct files", len(set(e["source_index"] for e in ev)), "required keys ok", all(all(k in e for k in ["claim_id","claim","source_path","line_start","line_end","quote","dimension","priority","confidence","status"]) for e in ev))
from collections import Counter
print("by dim", Counter(e["dimension"] for e in ev))
print("by confidence", Counter(e["confidence"] for e in ev))
print("by status top", Counter(e["status"] for e in ev).most_common(8))
cov=json.load(open(os.path.join(lane,"lane-blueprints-coverage.json"),encoding="utf-8"))
print("coverage files", len(cov["files"]), "totals", cov["totals"], "unique", cov["unique_sha256"])
q=json.load(open(os.path.join(lane,"lane-blueprints-questions.json"),encoding="utf-8"))
print("questions", q["count"], Counter(i["type"] for i in q["items"]), Counter(i["severity"] for i in q["items"]))
print("---dir---")
for f in sorted(os.listdir(lane)):
    fp=os.path.join(lane,f)
    if os.path.isfile(fp): print(f, os.path.getsize(fp))
