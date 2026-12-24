import re
p = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints\_work\gen_evidence2.py"
s = open(p, encoding="utf-8").read()
old = """    if len(quote)>900:
        # handle long single-line entries as verbatim substring
        q=""
        for x in ls[a-1:b]:
            if len(q)+len(x)+1>700: break
            q += (("\\n" if q else "") + x.rstrip())
        quote=q.strip()
"""
new = """    if len(quote)>900:
        if a==b:
            quote = ls[a-1].strip()[:600].rstrip()
        else:
            q=""
            for x in ls[a-1:b]:
                if len(q)+len(x)+1>700: break
                q += (("\\n" if q else "") + x.rstrip())
            quote=q.strip()
    if a==b and len(quote)>700:
        quote = quote[:600].rstrip()
"""
assert old in s
s = s.replace(old,new)
open(p,"w",encoding="utf-8").write(s)
