# 05｜全量來源覆蓋、去重、Lineage 與處置

## 1. 盤點摘要

- `source/` 共 **65 個實體檔案／36,542,820 bytes**；唯一 SHA-256 **64** 個。
- 唯一重複組為 `12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` 的頂層檔與子目錄鏡像（同 SHA，不當第二獨立來源）。
- 分派：lane-primary 2 檔、lane-blueprints 29 檔、lane-legacy 34 檔；三 lane 證據共 327 條，65/65 檔案均有至少一條對應證據；這不宣稱逐字逐句人工裁決全部 36MB，深度與未讀限制見各 lane coverage JSON。
- 字面來源大量互相內嵌（全域藍圖、字典、V5.5、E10 等）；本表保持每個實體檔的處置，但引用時去重，不把附錄／鏡像計為獨立證據。

## 2. 65 檔案覆蓋與處置

| 相對路徑（source/） | Bytes | Lines | SHA-256 前綴 | 研究 lane | 證據數 | 處置 |
|---|---:|---:|---|---|---:|---|
| `12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` | 1,413,974 | 28,856 | `3a6beee1fe3c…` | lane-blueprints | 25 | ADAPT_CANDIDATE_DUPLICATE_OF_TOP_LEVEL |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-EDD_十經統一工程解碼字典_藍圖.md` | 625,482 | 3,797 | `6724a64104e8…` | lane-blueprints | 7 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md` | 391,335 | 9,457 | `5e5b03e28a72…` | lane-blueprints | 15 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/原意&討論/Autonomous Intelligence Fabric（AIF）_討論.md` | 303,889 | 7,194 | `4273d2bfb235…` | lane-blueprints | 6 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/原意&討論/E10-SUNF-VNMCE_討論.md` | 484,449 | 12,713 | `d731c8c2230c…` | lane-blueprints | 5 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/原意&討論/HQCD(Holographic Quantum Causal Dynamics)_GOOGLE討論.md` | 61,427 | 916 | `3ccdc3c1f906…` | lane-blueprints | 2 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/原意&討論/Lattice Syntergic Field_GOOGLE討論.md` | 110,015 | 1,578 | `35f498fd0580…` | lane-blueprints | 4 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/原意&討論/VNMCE V5.6-RPDF × RPEP_討論.md` | 151,427 | 4,137 | `2ced910efaae…` | lane-blueprints | 5 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/原意&討論/三易逆向重構_討論.md` | 122,590 | 3,185 | `7c6b700e087f…` | lane-blueprints | 3 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/原意&討論/勢-流體力學_GOOGLE討論.md` | 27,271 | 246 | `476b1aed9d6a…` | lane-blueprints | 2 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/原意&討論/古代典籍AI架構轉譯_GOOGLE討論.md` | 73,026 | 574 | `2d739e4cef2d…` | lane-blueprints | 3 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E12-EDD × HY-LTK × SUNF-VNMCE_討論.md` | 123,110 | 3,203 | `093d9ab25ffd…` | lane-blueprints | 4 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md` | 355,646 | 9,105 | `8ea34129ef27…` | lane-blueprints | 9 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md` | 2,469,144 | 47,966 | `e272d35c9b75…` | lane-blueprints | 7 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_討論.md` | 1,462,329 | 34,088 | `bb580b87bed0…` | lane-blueprints | 3 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經_工程解碼字典V4.0_藍圖.md` | 385,287 | 5,435 | `403cb704eb8e…` | lane-blueprints | 3 | ADAPT_OR_SUPPORTING_LINEAGE |
| `12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` | 1,413,974 | 28,856 | `3a6beee1fe3c…` | lane-blueprints | 1 | ADAPT_CANDIDATE |
| `12-EDD_12經統一工程解碼字典_藍圖.md` | 894,827 | 7,434 | `dad9b72b5b78…` | lane-blueprints | 18 | ADAPT_CANDIDATE |
| `AI教程_1208/AI教程_1208_vol-01.md` | 459,098 | 12,445 | `4ab954d3759c…` | lane-blueprints | 2 | SUPPORT_ONLY_METHOD_DONOR |
| `AI教程_1208/AI教程_1208_vol-02.md` | 451,211 | 12,840 | `c2dfc80c50d1…` | lane-blueprints | 2 | SUPPORT_ONLY_METHOD_DONOR |
| `AI教程_1208/AI教程_1208_vol-03.md` | 473,710 | 13,825 | `465f8ccb1e8f…` | lane-blueprints | 2 | SUPPORT_ONLY_METHOD_DONOR |
| `AI教程_1208/AI教程_1208_vol-04.md` | 460,232 | 13,673 | `b5c07cf9a56e…` | lane-blueprints | 2 | SUPPORT_ONLY_METHOD_DONOR |
| `AI教程_1208/AI教程_1208_vol-05.md` | 464,392 | 13,112 | `87e805cd53c1…` | lane-blueprints | 2 | SUPPORT_ONLY_METHOD_DONOR |
| `AI教程_1208/AI教程_1208_vol-06.md` | 475,379 | 13,478 | `5d477ddd31bd…` | lane-blueprints | 2 | SUPPORT_ONLY_METHOD_DONOR |
| `AI教程_1208/AI教程_1208_vol-07.md` | 466,279 | 13,479 | `6b225a07a329…` | lane-blueprints | 2 | SUPPORT_ONLY_METHOD_DONOR |
| `AI教程_1208/AI教程_1208_vol-08.md` | 476,161 | 14,581 | `71349d39436b…` | lane-blueprints | 1 | SUPPORT_ONLY_METHOD_DONOR |
| `AI教程_1208/AI教程_1208_vol-09.md` | 470,869 | 14,622 | `d91963c67b47…` | lane-blueprints | 2 | SUPPORT_ONLY_METHOD_DONOR |
| `AI教程_1208/AI教程_1208_vol-10.md` | 486,508 | 15,061 | `2dfd1e2894b5…` | lane-blueprints | 2 | SUPPORT_ONLY_METHOD_DONOR |
| `E12-CRE V2.0 x E12-KAF_討論.md` | 176,826 | 3,692 | `662811742d28…` | lane-primary | 19 | ADOPT_AS_PRIMARY_DISCOURSE_CANDIDATE |
| `HQMCF/報告_CLOESOUT_HANDOFF/current_handoff_v1.1.1.json` | 1,657 | 45 | `ca5498e015e1…` | lane-legacy | 2 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/HY-LTK_CLOSEOUT_2026-12-14.md` | 6,464 | 142 | `e7e688f9202c…` | lane-legacy | 4 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/HY-LTK_FINAL_CLOSEOUT_2026-12-14_v1.1.1.md` | 1,905 | 52 | `a1201f59157a…` | lane-legacy | 3 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/HY-LTK_FINAL_HANDOFF_2026-12-14_v1.1.1.md` | 2,388 | 62 | `42e00c00fb33…` | lane-legacy | 2 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/HY-LTK_FINAL_REPORT_2026-12-14_v1.1.1.md` | 4,456 | 89 | `dcf69882dca9…` | lane-legacy | 3 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/HY-LTK_HANDOFF_2026-12-14.md` | 7,845 | 182 | `b6ba76f07908…` | lane-legacy | 3 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/HY-LTK_SESSION_REPORT_2026-12-14.md` | 9,327 | 154 | `f2a913c69eef…` | lane-legacy | 3 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/hygiene_report_v1.1.1.json` | 2,612 | 103 | `a02082587171…` | lane-legacy | 2 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/INPUTS_MANIFEST_v1.1.1.json` | 50,258 | 1,296 | `89daa75ddbe4…` | lane-legacy | 3 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/PROMOTION_AUDIT_v1.1.1.md` | 1,461 | 35 | `787dda2aca6d…` | lane-legacy | 2 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/README.md` | 642 | 13 | `d416a99ac7bc…` | lane-legacy | 1 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/README_FINAL_v1.1.1.md` | 623 | 12 | `b391ae1a77b9…` | lane-legacy | 1 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/SHA256SUMS.txt` | 373 | 5 | `52eb36edf76e…` | lane-legacy | 1 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/SHA256SUMS_FINAL_v1.1.1.txt` | 417 | 5 | `e158bfcf97d7…` | lane-legacy | 1 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/報告_CLOESOUT_HANDOFF/TASK_GRAPH_v1.1.1.json` | 1,643 | 91 | `fe5d9662ff3b…` | lane-legacy | 2 | HISTORICAL_LOCAL_RECEIPT_SUPPORT_ONLY |
| `HQMCF/歷史藍圖/HQMCF-QFC_藍圖.md` | 6,383,957 | 108,766 | `f3290fb03695…` | lane-legacy | 8 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/歷史藍圖/全像量子關係態研究架構V5.0_藍圖.md` | 140,813 | 1,738 | `897aa5bcb8d5…` | lane-legacy | 5 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/歷史藍圖/全像量子關係態研究架構V5.4_藍圖.md` | 935,880 | 18,654 | `3b8e251dc058…` | lane-legacy | 8 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/歷史藍圖/成佛意識延續與分散式智慧生命_藍圖.md` | 579,053 | 10,154 | `3f2131c5f80b…` | lane-legacy | 6 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/歷史藍圖/跨體系高維狀態轉移、確定性混沌與 AI Agent OS 架構白皮書/Google-Search_既然「無為」（什麼都_20261213-1600.md` | 6,113 | 54 | `9bfeea839786…` | lane-legacy | 2 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/歷史藍圖/跨體系高維狀態轉移、確定性混沌與 AI Agent OS 架構白皮書/V1.0 終極閉環規格書總表.md` | 15,550 | 89 | `d38d44b546d9…` | lane-legacy | 1 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/歷史藍圖/跨體系高維狀態轉移、確定性混沌與 AI Agent OS 架構白皮書/跨體系高維狀態轉移、確定性混沌與 AI Agent OS 架構白皮書（V1.2 終極閉環版）.md` | 18,278 | 132 | `574a024e1902…` | lane-legacy | 1 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/歷史藍圖/跨體系高維狀態轉移、確定性混沌與 AI Agent OS 架構白皮書/附錄實作規範：《Gate 稽核與 $O_{core}$⁠ 校準協議》.md` | 23,405 | 101 | `18d683c34f38…` | lane-legacy | 2 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/討論/HQMCF V6.4：全像量子多元宇宙運算織構之非循環關係模型.md` | 31,349 | 928 | `5fbcbc9db496…` | lane-legacy | 4 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/討論/HQMCF V6.7-QRF_討論.md` | 438,450 | 11,764 | `68de97cc520e…` | lane-legacy | 4 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/討論/HQMCF-QFC V7.0-MCF_討論.md` | 216,445 | 4,704 | `6fae582a0e9a…` | lane-legacy | 4 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/討論/全像量子關係態 × HQMCF × QFC：量子函數 Formalism／Theory 深度鑑定報告.md` | 48,522 | 612 | `2ec6e74f89fe…` | lane-legacy | 4 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/討論/全像量子關係態研究架構V5.0_討論.md` | 302,020 | 6,604 | `ee3acde72fcc…` | lane-legacy | 2 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/討論/全像量子關係態研究架構V5.4_討論.md` | 332,647 | 8,054 | `7376fc43179b…` | lane-legacy | 4 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF/討論/成佛意識延續與分散式智慧生命_討論.md` | 635,930 | 14,906 | `835a15dfb6bb…` | lane-legacy | 4 | SUPPORT_ONLY_OR_HISTORICAL |
| `HQMCF-QFC V7.0-MCF_藍圖.md` | 6,905,746 | 117,319 | `533c3e625352…` | lane-legacy | 11 | FAIL_CLOSED_OPTIONAL_PROFILE |
| `HY-LTK/HY-LTK_華嚴_討論.md` | 650,819 | 15,840 | `07c0ce939981…` | lane-legacy | 7 | CANDIDATE_PROFILE_OR_HISTORY |
| `HY-LTK/HY-LTK_藍圖_2026-12-14_rc1.md` | 676,903 | 15,217 | `4e6f261d5595…` | lane-legacy | 4 | CANDIDATE_PROFILE_OR_HISTORY |
| `HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md` | 1,643,451 | 39,969 | `6d21a0a08c12…` | lane-legacy | 6 | CANDIDATE_PROFILE_OR_HISTORY |
| `SUNF-VNMCE V2.0-HMGF_討論.md` | 649,485 | 15,118 | `bc726a01830c…` | lane-primary | 24 | ADOPT_AS_PRIMARY_DISCOURSE_CANDIDATE |
| `《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md` | 86,066 | 1,794 | `85ee05723590…` | lane-blueprints | 4 | ADAPT_CANDIDATE |

## 3. 版本與 lineage 重點

- **R1/R2 上位討論**：最新收斂，覆寫早期命名與範圍；但其內容仍是候選、非 Owner 簽核。
- **R3/R4 全域藍圖與字典**：V1.4-rc.1（2026-12-22）保留 E10 V1.3 基線為附錄；E12-EDD 是 11+1、不是 12 經；兩份藍圖均 FAIL-CLOSED/HOLD。
- **R5 道德經本體論**：V2.1 候選把全域本體與局部 Agent 認知（Observation/Belief）分型；研究公設不等於歷史事實。
- **R6 HQMCF V7.0-MCF**：可選數理 Profile；多個歷代藍圖／討論互為封存與前身；release 仍 FAIL-CLOSED。
- **HY-LTK**：rc1 被 rc2 BASE 保留，rc2 為華嚴候選參考；歷史 closeout 只證明本地候選事件，不證明 L3–L5 或 production。
- **AI教程_1208 十卷**：從 FDE 全流程、OpenSpec/SDD、Superpowers/TDD、PDF/LLM Wiki、RAG/GraphRAG/Ontology 到 LangGraph/MCP 都有方法參考價值，但屬 NON-NORMATIVE TEACHING；不得當本專案規範或工具資格收據。

## 4. 去重與限制

- 所有 bytes／lines／SHA 可由 `research/source-inventory.json` 與 `harness/verify_delivery.py` 重算。
- 來源多為對話匯出與候選藍圖，可能有同源段落被多檔內嵌；本表不重複計分。
- 未有完整原典版次/權利資料、無 production runtime 驗收、無 A0–A4 實測。
