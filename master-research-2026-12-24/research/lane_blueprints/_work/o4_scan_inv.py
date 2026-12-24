import os
base = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research"
for p in ["source-dedup.json", "source-inventory.json"]:
    L = open(os.path.join(base, p), encoding="utf-8").read().split("\n")
    print("=====", p, len(L))
    keys = ["total_files", "total_bytes", "unique_hashes", '"file_count"', "12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md", "12-EDD × HY-LTK × SUNF-VNMCE/12-EDD", "by_top_directory", "(root)", "AI教程_1208"]
    for i, s in enumerate(L, 1):
        if any(k in s for k in keys):
            print(i, "|", s[:260])
