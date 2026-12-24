import json
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
d=json.load(open(lane+r"\lane-blueprints-evidence.json",encoding="utf-8"))
for e in d:
    q=e["quote"].replace("\n"," / ")
    print(e["claim_id"], "f%d"%e["source_index"], e["line_start"], e["line_end"], "len",len(e["quote"]), "|", q[:110])
