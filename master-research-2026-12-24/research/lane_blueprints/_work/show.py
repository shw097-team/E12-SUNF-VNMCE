import json, os, sys
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
for spec in sys.argv[1:]:
    i,a,z = map(int, spec.split(":"))
    lines = open(os.path.join(root, files[i]), encoding="utf-8", errors="replace").read().split("\n")
    print(f"--- f{i} {a}-{z} ---")
    for n in range(a, min(z, len(lines))+1):
        s = lines[n-1]
        print(f"{n}| {s[:260]}")
