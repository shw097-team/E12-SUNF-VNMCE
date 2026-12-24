import os
base = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research"
L = open(os.path.join(base, "source-dedup.json"), encoding="utf-8").read().split("\n")
for i in range(1, 40):
    print(i, "|", L[i-1][:200])
print("======")
L2 = open(os.path.join(base, "source-inventory.json"), encoding="utf-8").read().split("\n")
for i in list(range(1, 14)) + list(range(119, 128)):
    print(i, "|", L2[i-1][:220])
