import os, re, json, collections, sys
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
for idx in range(18, 28):
    t = open(os.path.join(root, files[idx]), encoding="utf-8", errors="replace").read()
    lines = t.split("\n")
    srcs = [l for l in lines if l.startswith("- [SRC-")]
    courses = collections.Counter()
    for s in srcs:
        m = re.search(r'"([^"]+?)\s*-\s*P\d+', s)
        name = m.group(1) if m else s[:120]
        m2 = re.search(r'—(【[^】]+】—[^/—]+?)\s*-', name)
        if m2: name = m2.group(1)
        courses[name.strip()[:110]] += 1
    meta = [l for l in lines[:16] if l.startswith("- ")]
    print("=== vol", idx-17, "sources", len(srcs), "===")
    for k,v in courses.items(): print("  ", v, k)
    # requested dates
    dates = collections.Counter(re.findall(r'—【(\d{4}-\d{2}-\d{2})】', t))
    print("   dates:", dict(dates))
