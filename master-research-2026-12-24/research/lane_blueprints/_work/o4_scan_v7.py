import re, os
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
L = open(os.path.join(root, "HQMCF-QFC V7.0-MCF_藍圖.md"), encoding="utf-8").read().split("\n")
pats = [r"34\s*(?:檔|個|files| archive| paths)", r"28\s*\+\s*6", r"active.{0,20}34", r"34\s*個檔案", r"total.{0,12}34", r"34\s*份", r"34 檔"]
for p in pats:
    print("###", p)
    c=0
    for i,s in enumerate(L,1):
        if re.search(p, s, flags=re.I):
            print(i, s[:400]); c+=1
            if c>=10: break
for ln in [412,445,794,795,3168,3175,3896,3912,6199,6204,1114,407]:
    print(ln, "|", L[ln-1][:600])
