import os, json, hashlib
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
tb=tl=tc=0
rows=[]
for i,f in enumerate(files):
    p=os.path.join(root,f); b=open(p,"rb").read(); t=b.decode("utf-8",errors="replace"); ls=t.split("\n")
    n=len(ls); nb=len(b); nc=len(t)
    tb+=nb; tl+=n; tc+=nc
    rows.append({"idx":i,"path":f,"bytes":nb,"lines":n,"chars":nc,"sha256":hashlib.sha256(b).hexdigest(),"crlf":t.count("\r\n"),"h1":sum(1 for l in ls if l.startswith("# "))})
    print(i, nb, n, nc, hashlib.sha256(b).hexdigest()[:12], "h1", rows[-1]["h1"])
print("TOTAL bytes",tb,"lines",tl,"chars",tc)
json.dump(rows, open(os.path.join(lane,"_work","stats.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
