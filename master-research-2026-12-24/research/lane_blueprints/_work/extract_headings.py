import sys, re, json, os
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
for idx, f in enumerate(files):
    p = os.path.join(root, f)
    lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
    out = []
    for i, ln in enumerate(lines):
        s = ln.strip()
        if re.match(r"^#{1,4}\s+", s):
            out.append(f"{i+1}\t{len(s)}\t{s[:140]}")
    open(os.path.join(lane, "_work", f"headings_{idx:02d}.txt"), "w", encoding="utf-8").write("\n".join(out))
    print(idx, len(lines), len(out), os.path.basename(f)[:60])
