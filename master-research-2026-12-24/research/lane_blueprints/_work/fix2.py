import re, json
p = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints\lane-blueprints-report.md"
s = open(p, encoding="utf-8").read()
for pat in ["65 章", "7,400", "L7599?", "合計約"]:
    print(pat, s.count(pat))
old = "(2) 全檔抽取所有 Markdown 標題（# 標題抽取）"
new = "(2) 全檔抽取所有 Markdown 標題（# 標題共 14,152 個，含各層級與附錄鏡像）"
if old in s:
    s = s.replace(old, new)
else:
    # print surrounding text
    i = s.find("全檔抽取所有")
    print(repr(s[i-20:i+80]))
open(p,"w",encoding="utf-8").write(s)
print("chars", len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
