import json, os
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
d = json.load(open(os.path.join(lane, "lane-blueprints-evidence.json"), encoding="utf-8"))
bad = 0
for e in d:
    ls = open(os.path.join(root, files[e["source_index"]]), encoding="utf-8", errors="replace").read().split("\n")
    seg = "\n".join(x.rstrip() for x in ls[e["line_start"]-1:e["line_end"]])
    if not e["quote"] or e["quote"] not in seg:
        bad += 1
        print("BAD", e["claim_id"], e["source_index"], e["line_start"], e["line_end"], repr(e["quote"][:80]))
print("total", len(d), "bad", bad)
