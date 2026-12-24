import os, json, hashlib
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
def lines(i): return open(os.path.join(root, files[i]), encoding="utf-8", errors="replace").read().split("\n")
texts = {i: "\n".join(lines(i)) for i in range(29)}
def probe(child, container):
    cl = lines(child)
    # choose several marker lines: longest non-empty lines among first 40 and last 40
    cands = sorted([l for l in cl[:60] if len(l.strip())>25], key=len, reverse=True)[:3] + sorted([l for l in cl[-60:] if len(l.strip())>25], key=len, reverse=True)[:3]
    hits = sum(1 for c in cands if c.strip() in texts[container])
    return hits, len(cands)
for ch, co in [(2,0),(11,0),(12,0),(28,0),(1,17),(15,13),(15,14),(28,14),(17,0),(4,0),(3,0),(7,0),(8,0),(10,0),(5,0),(6,0),(9,0),(14,13),(12,17),(12,0)]:
    print(f"child {ch} in container {co}: markers {probe(ch,co)}")
