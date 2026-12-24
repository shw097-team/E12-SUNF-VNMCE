import os, re, json
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
terms = ["SUNF","SWNF","VNMCE","HQMCF","E12","E10","道德經","道德经","ChEn","OpenSpec","Spec-Kit","Spec Kit","Superpowers","Harness","TDD","LangGraph","MCP","GraphRAG","Ontology","本体","SKILL","Skill","Subagent","子代理","多智能体","多Agent","评测","Evals","Langfuse"]
print("file\t"+"\t".join(terms))
for idx in range(18, 28):
    t = open(os.path.join(root, files[idx]), encoding="utf-8", errors="replace").read()
    print(f"vol{idx-17}\t"+"\t".join(str(t.count(x)) for x in terms))
