import json, os, re
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
queries = {
 19: [r"规范驱动", r"OpenSpec"],
 20: [r"Superpowers", r"OpenSpec"],
 21: [r"Spec Kit", r"规格驱动", r"superpowers"],
 22: [r"多\s*Agent|多agent|多 ?Agent", r"Skills"],
 23: [r"GraphRAG", r"RAG"],
 24: [r"LLM Wiki|LLM\s*Wiki", r"GraphRAG"],
 25: [r"Ontology|本体"],
 26: [r"LangGraph", r"MCP"],
 27: [r"LangGraph|Langchain|LangChain", r"OpenClaw", r"Langfuse"],
}
for idx, pats in queries.items():
    lines = open(os.path.join(root, files[idx]), encoding="utf-8", errors="replace").read().split("\n")
    print("==== vol", idx-17, "====")
    for p in pats:
        rx = re.compile(p)
        shown = 0
        for n in range(120, len(lines)):
            s = lines[n].strip()
            if rx.search(s) and 6 <= len(s) <= 90 and not s.startswith(("#","-","<!--","<a ","|","```")):
                print(f"{n+1}: {s}")
                shown += 1
                if shown >= 6: break
