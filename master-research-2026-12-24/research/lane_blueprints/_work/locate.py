import os, json
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
def lines(i): return open(os.path.join(root, files[i]), encoding="utf-8", errors="replace").read().split("\n")
def find(child, container, search_from=0):
    cl, ol = lines(child), lines(container)
    anchors = [l.strip() for l in cl[:80] if len(l.strip())>40][:5]
    a = anchors[0]
    start = None
    for i in range(search_from, len(ol)):
        if ol[i].strip() == a: start = i; break
    if start is None: return None
    # verify next 20 lines match
    ok = sum(1 for k in range(20) if start+k < len(ol) and k < len(cl) and ol[start+k]==cl[k])
    # find end by matching last non-empty lines
    tail = [l for l in cl if l.strip()][-1]
    end = None
    for i in range(len(ol)-1, start-1, -1):
        if ol[i].strip() == tail.strip(): end = i; break
    return (start+1, end+1 if end else None, "match20", ok, "child_lines", len(cl), "container_lines", len(ol))
for ch,co in [(2,0),(11,0),(12,0),(28,0),(1,17),(15,13),(28,14),(14,13)]:
    print(ch,"in",co, find(ch,co) or find(ch,co,13500) or find(ch,co,22000))
