import re
p = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints\lane-blueprints-report.md"
s = open(p, encoding="utf-8").read()
fix = [("L6987、L7599?","L6987、L7599"),("「65 章 overlay」仍是候選","各章 overlay 仍是候選"),("（合計約 7,400 個 `#` 標題；本報告檔 `lane-blueprints-report.md` 產出前）","（# 標題抽取）")]
for a,b in fix:
    assert a in s, a
    s = s.replace(a,b)
open(p,"w",encoding="utf-8").write(s)
print("total chars", len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
