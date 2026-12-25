# TOOL_REGISTER｜具名工具、技術、工作流與開源項目全量承接表

> 共 167 項；來源為 `research/lanes/toolchain/tool_selection_matrix.json`（E12 討論＋SUNF/canonical＋下位來源實際具名者，未添加 Polars）。
> 本表全部列入 SUNF v4 與 E12 v2 的 normative remediation annex；狀態只為治理處置，非已安裝／已 qualification。

| # | 名稱 | 類別 | 治理狀態 | 防降級判定 | 原 SUNF v3 具名 | 原 E12 v1 具名 | 來源定位 |
|---:|---|---|---|---|---|---|---|
| 1 | `AES 1.0.0 / AMBP 2026.12.23-r14` | control_plane | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:927,1041-1069,1088-1152 |
| 2 | `AES DOP（Purpose Governance）` | control_plane | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1125-1127,1590 |
| 3 | `AES RCC（Requirement Closure Contract）` | control_plane | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1128,1590,1610 |
| 4 | `AES TRC（Tool Realization Contract）` | control_plane | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1129,1591,1718-1724 |
| 5 | `AES JIT Capability Routing（14 能力路由）` | control_plane | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1130,1416-1439,1592 |
| 6 | `AES EDL（Evidence-driven Development Loop）` | control_plane | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1131,1336-1348,1593 |
| 7 | `AES Loop Audit（DOP/RCC/TRC/JIT/EDL 整合稽核）` | control_plane | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1597,1707 |
| 8 | `AES-CKRS research skill` | research_workflow | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1049-1053,1423 |
| 9 | `AES-CKRS knowledge-search skill` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1422,2364 |
| 10 | `AES-CKRS technical-investigation skill` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1425,1290 |
| 11 | `AES-CKRS evidence-verification skill` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1426,1317 |
| 12 | `AES-CKRS RCA research skill` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1427 |
| 13 | `AES-CKRS AIKD（含 aikd-preview/evaluate/replacement-check）` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2124-2189,2872 |
| 14 | `PA-ASES Blueprint Compiler / OIRP` | research_workflow | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1118,1249,1428 |
| 15 | `AMBP / four PACK` | research_workflow | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1128,1216-1243,1475,2657-2664 |
| 16 | `OpenSpec` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | True | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1510,1663,317; source/12-EDD_12經統一工程解碼字典_藍圖.md:311 |
| 17 | `PA-SBB（Solution/Blueprint selection）` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1429,1263,1270 |
| 18 | `PA CEE / aes_cee` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1435-1437,1827 |
| 19 | `FDE Execute` | research_workflow | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1119,1432 |
| 20 | `FDE Assure` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | True | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1433 |
| 21 | `FDE Deliver / LKG delivery` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | True | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1434 |
| 22 | `Codex Native Host` | host_runtime | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1943-1962,2050-2062 |
| 23 | `Codex Goals` | host_runtime | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2050-2062 |
| 24 | `Codex CLI / SDK / app-server` | host_runtime | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2054 |
| 25 | `MCP（Model Context Protocol）` | standard_protocol | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1949,3319,3348,3557 |
| 26 | `Agent Skills / Plugins / Stack / Profile` | workflow_standard | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3338-3353; source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:3490-3533 |
| 27 | `ARIS / ARIS selected methods` | research_method | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1979-2021,2140-2155 |
| 28 | `SuperARIS` | research_method | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2034-2048 |
| 29 | `ResearchClawBench` | evaluation_benchmark | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2312-2316 |
| 30 | `Scientific Agent Skills / claude-scientific-skills` | research_method | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2320-2326 |
| 31 | `Lab-Games（外部 benchmark 研究）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1990,2098-2110 |
| 32 | `PhysClosureBench（外部研究）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2112-2122 |
| 33 | `OpenAI human oversight of agent-mediated AI research（2026-12-18）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2068-2096 |
| 34 | `ReproBoundary（外部研究）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1671-1677 |
| 35 | `Coding Agents (Don't) Adhere to Process Requirements` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1665-1669 |
| 36 | `Specifications for Agentic Software Engineering（IEEE CS）` | external_research | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1657-1663 |
| 37 | `A0–A4 equal-budget evaluation arms` | evaluation_workflow | `NOT_RUN` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2726-2794; AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:356-368; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:619-641 |
| 38 | `Research Decision Ledger` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2092-2096 |
| 39 | `CKRS A/B 雙通道研究` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1301-1319; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:261-262 |
| 40 | `三種蒸餾：知識／工程／模型` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2191-2201 |
| 41 | `三向轉譯（典籍→科學假說→工程→研究回饋）` | research_workflow | `ADAPT_CANDIDATE` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2487-2536 |
| 42 | `四種科研閉環` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2511-2515 |
| 43 | `T / R / QI / Q 四層科學法位` | standard_method | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2261-2276 |
| 44 | `Engineering Methods Collection（十卷教程方法蒸餾）` | research_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3302-3365 |
| 45 | `LangChain` | tutorial_method | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3318,3322,3344 |
| 46 | `LangGraph` | tutorial_method | `REJECT_AS_CORE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3318,3338-3350 |
| 47 | `LangSmith` | tutorial_method | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3318 |
| 48 | `Langfuse` | tutorial_method | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3326,3330,3349 |
| 49 | `OpenClaw` | host_runtime | `REJECT_AS_CORE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3338,3351,3557 |
| 50 | `Jupyter` | experiment_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2377 |
| 51 | `Papermill` | experiment_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2378 |
| 52 | `Snakemake` | experiment_tool | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2381-2384 |
| 53 | `GitHub Actions` | ci_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2382,2603 |
| 54 | `DVC` | experiment_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2379,3292 |
| 55 | `MLflow` | experiment_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2380,3293 |
| 56 | `mise` | tool_runtime | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:1718,2376 |
| 57 | `uv` | tool_runtime | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2376; source/HQMCF-QFC V7.0-MCF_藍圖.md:87-99 |
| 58 | `pytest` | test_tool | `CONDITIONAL_CANDIDATE` | `DOWNGRADED_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2375; source/HQMCF-QFC V7.0-MCF_藍圖.md:99 |
| 59 | `Python stdlib（含 unittest）` | runtime_language | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:384; HQMCF:99; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:133 |
| 60 | `SymPy` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2334,2437,2807 |
| 61 | `NumPy` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:127; source/HQMCF-QFC V7.0-MCF_藍圖.md:99; source/E12-CRE V2.0 x E12-KAF_討論.md:2335 |
| 62 | `SciPy` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2335,2438; source/HQMCF-QFC V7.0-MCF_藍圖.md:99 |
| 63 | `QuTiP` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2336,2438,3148; source/HQMCF-QFC V7.0-MCF_藍圖.md:99 |
| 64 | `Qiskit` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2337; source/HQMCF-QFC V7.0-MCF_藍圖.md:99 |
| 65 | `PennyLane` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2338 |
| 66 | `Lean 4` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2339,2345-2349,2437 |
| 67 | `mathlib4` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2339 |
| 68 | `Z3` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2340,2437 |
| 69 | `NetworkX` | math_formal | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2341,2450,2529; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:127 |
| 70 | `Hypothesis` | test_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2342; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:132 source/12-EDD_12經統一工程解碼字典_藍圖.md:103 |
| 71 | `JAX` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2343; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:127 |
| 72 | `Dafny` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:129 |
| 73 | `TLA+` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:129 |
| 74 | `Quimb` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:130 |
| 75 | `CVXPY` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:130; source/HQMCF-QFC V7.0-MCF_藍圖.md:92 |
| 76 | `SageMath` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:92 |
| 77 | `Python graphlib` | math_formal | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:98,2529; source/12-EDD_12經統一工程解碼字典_藍圖.md:98 |
| 78 | `Google OR-Tools CP-SAT` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:128; source/12-EDD_12經統一工程解碼字典_藍圖.md:100 |
| 79 | `SciPy MILP` | math_formal | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD_12經統一工程解碼字典_藍圖.md:100 |
| 80 | `CBETA` | corpus_source | `EXPERIMENTAL_HOLD` | `NAME_ONLY_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2355,3057-3080; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:460 |
| 81 | `cbeta-org/xml-p5` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2356,3076 |
| 82 | `SuttaCentral` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2357,3077 |
| 83 | `ctext（中國哲學書電子化計劃）` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2358,3078,3071 |
| 84 | `Kanripo` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:181 |
| 85 | `DSBC` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:179 |
| 86 | `GRETIL` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:179 |
| 87 | `Dharmamitra` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:179,186 |
| 88 | `BDRC` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:180 |
| 89 | `84000` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:180 |
| 90 | `MITRA` | corpus_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:180 |
| 91 | `arXiv` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2359,3103 |
| 92 | `OpenAlex` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2360,3103 |
| 93 | `Crossref` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2361,3103 |
| 94 | `Unpaywall` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3103 |
| 95 | `Zotero` | research_source | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:2362,3103 |
| 96 | `Docling` | document_tool | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2363,3244 |
| 97 | `GROBID` | document_tool | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3245 |
| 98 | `TEI P5 / Crit Apparatus` | standard_protocol | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2356; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:110; source/12-EDD_12經統一工程解碼字典_藍圖.md:96 |
| 99 | `JSON Schema 2020-12` | standard_protocol | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | False | True | source/12-EDD_12經統一工程解碼字典_藍圖.md:97-98; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:126 |
| 100 | `python-jsonschema` | library | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD_12經統一工程解碼字典_藍圖.md:97 |
| 101 | `Pydantic` | library | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:126 |
| 102 | `RDFLib` | graph_standard | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3258; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:126 |
| 103 | `SHACL` | graph_standard | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:126; source/HQMCF-QFC V7.0-MCF_藍圖.md:93 |
| 104 | `PROV-O` | standard_protocol | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:93 |
| 105 | `RFC 8785 JCS` | standard_protocol | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD_12經統一工程解碼字典_藍圖.md:106 |
| 106 | `W3C Trace Context` | standard_protocol | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:53 |
| 107 | `Obsidian` | knowledge_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3242,3248 |
| 108 | `MkDocs` | knowledge_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3243 |
| 109 | `QMD` | retrieval_tool | `CONDITIONAL_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2364,3241,3384,3549 |
| 110 | `GraphRAG` | retrieval_tool | `EXPERIMENTAL_HOLD` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3118,3254,3373-3388 |
| 111 | `LightRAG` | retrieval_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3255 |
| 112 | `Graphiti` | retrieval_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3256 |
| 113 | `Neo4j` | database_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3257 |
| 114 | `Tree-sitter` | code_index | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3269,3281 |
| 115 | `SCIP` | code_index | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3270 |
| 116 | `LSP` | code_standard | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3271 |
| 117 | `ctags` | code_index | `CONDITIONAL_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3272 |
| 118 | `Semgrep` | code_analysis | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3273 |
| 119 | `CodeQL` | code_analysis | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3274 |
| 120 | `ripgrep` | retrieval_tool | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3275; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:128 |
| 121 | `SQLite` | database_tool | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3287,3296 |
| 122 | `SQLite FTS5` | database_tool | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3288; source/12-EDD_12經統一工程解碼字典_藍圖.md:99 |
| 123 | `DuckDB` | database_tool | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3289 |
| 124 | `Parquet` | data_format | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3290 |
| 125 | `Git` | version_control | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3291; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:126 |
| 126 | `LanceDB` | vector_database | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3294 |
| 127 | `Qdrant` | vector_database | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3294 |
| 128 | `SLSA` | supply_chain_standard | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:115-116 |
| 129 | `GitHub artifact attestations` | supply_chain_tool | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:116 |
| 130 | `OpenSSF Scorecard` | security_tool | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD_12經統一工程解碼字典_藍圖.md:104; source/HQMCF-QFC V7.0-MCF_藍圖.md:85 |
| 131 | `OWASP Actions Security / DevSecOps` | security_standard | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:51; source/HQMCF-QFC V7.0-MCF_藍圖.md:85 |
| 132 | `Hermes Agent` | host_runtime | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:3408,4755 |
| 133 | `DSH` | host_runtime | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:131; source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:3408 |
| 134 | `Claude Code` | host_runtime | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:131; source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:3408 |
| 135 | `Temporal` | infra_candidate | `REJECT_AS_CORE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 136 | `NATS` | infra_candidate | `REJECT_AS_CORE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 137 | `PostgreSQL` | infra_candidate | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 138 | `OPA` | infra_candidate | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 139 | `OpenTelemetry` | infra_candidate | `CONDITIONAL_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md:54 |
| 140 | `E12-CRE 科研引擎` | system_role | `ADAPT_CANDIDATE` | `PRESERVED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1913-1973,2412-2460 |
| 141 | `E12-KAF 單一 Registry` | system_role | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2977-2985,3030-3032,3180-3206 |
| 142 | `E12-CTFE D0–D7` | ir_workflow | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:372-418; source/12-EDD_12經統一工程解碼字典_藍圖.md:197-199 |
| 143 | `IR0–IR4 typed IR` | ir_workflow | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:1288-1293; source/12-EDD_12經統一工程解碼字典_藍圖.md:172,198; source/HQMCF-QFC V7.0-MCF_藍圖.md:209 |
| 144 | `Engineering Navigator（六決策）` | decision_workflow | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:434-447; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:142,199 |
| 145 | `Per-span disposition（MAPPED/AMBIGUOUS/NOT_APPLICABLE/REJECTED/UNREVIEWED）` | decision_workflow | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:418; source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md:553; source/12-EDD_12經統一工程解碼字典_藍圖.md:198 |
| 146 | `AFC 三元組（Algorithm/Function/Code）` | asset_model | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:420-432,3180-3229 |
| 147 | `五類 logical facets（Knowledge/Algorithm/Function/Code/Data）` | asset_model | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:2981-2997,3188-3206 |
| 148 | `Single append-only Registry × typed lineage × stale propagation` | asset_model | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3188-3206,3157-3176; AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:357,389-393 |
| 149 | `KafRecordEnvelope` | asset_model | `ADAPT_CANDIDATE` | `DOWNGRADED_REPAIRED` | True | True | AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md:359-372; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:685-691 |
| 150 | `Living Wiki（知識持續編纂）` | knowledge_workflow | `CONDITIONAL_CANDIDATE` | `DOWNGRADED_REPAIRED` | False | True | source/E12-CRE V2.0 x E12-KAF_討論.md:3109-3176 |
| 151 | `RAG（檢索增強生成）` | knowledge_workflow | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3113-3127 |
| 152 | `Code Graph / symbol-call-dependency index` | knowledge_workflow | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/E12-CRE V2.0 x E12-KAF_討論.md:3123,3265-3281 |
| 153 | `HY-LTK（華嚴 Reference Profile）` | profile | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:214-242,314,131-145; source/HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md:136,24881-24992 |
| 154 | `HY-LTK L01–L08 八類資產` | asset_model | `ADAPT_CANDIDATE` | `OMITTED_REPAIRED` | False | False | source/HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md:24881-24992; AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:282 |
| 155 | `HQMCF-QFC（可選數理 Profile）` | profile | `EXPERIMENTAL_HOLD` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:6706-6751,1322-1336; source/HQMCF-QFC V7.0-MCF_藍圖.md:1-7,171 |
| 156 | `QF01–QF08 功能契約族` | math_contract | `EXPERIMENTAL_HOLD` | `NAME_ONLY_REPAIRED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:6706-6751,2233; source/HQMCF-QFC V7.0-MCF_藍圖.md:171,224 |
| 157 | `QFC / QRF` | math_contract | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | True | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:103-171,188-209 |
| 158 | `MCF-L0–L5（profile namespace）` | math_contract | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | True | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:122-131; AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:144-145 |
| 159 | `CT01–CT16（QFC→QRF adapter 管線）` | math_contract | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | True | False | source/HQMCF-QFC V7.0-MCF_藍圖.md:188-207; AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:35,283 |
| 160 | `hqmcf-qfc-mcf（canonical Profile namespace）` | namespace | `EXPERIMENTAL_HOLD` | `OMITTED_REPAIRED` | True | False | AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md:36,271; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:43,118,271 |
| 161 | `MHC / Cell / Holon` | architecture_construct | `SUPPORT_ONLY` | `NAME_ONLY_REPAIRED` | True | True | source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md:44971-44993; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:206,749 |
| 162 | `RPDF×RPEP / RPS / RPD / RPF` | architecture_construct | `SUPPORT_ONLY` | `DOWNGRADED_REPAIRED` | True | True | source/12-EDD × HY-LTK × SUNF-VNMCE/E12_SWOF升級／算法函數代碼_蒸餾_討論.md:450-472,746-748; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:198,747-752 |
| 163 | `VAGF / MGC / QSRF（共同可行與價值治理）` | architecture_construct | `SUPPORT_ONLY` | `NAME_ONLY_REPAIRED` | True | True | source/12-EDD × HY-LTK × SUNF-VNMCE/道德經_工程解碼字典/道德經&VNMCE_道德經解碼字典V5.5_藍圖.md:41-42,77-92,44952-44993; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:198,748 |
| 164 | `FGCC / BGCC` | architecture_construct | `SUPPORT_ONLY` | `OMITTED_REPAIRED` | True | False | source/E12-CRE V2.0 x E12-KAF_討論.md:507,554; source/12-EDD_12經統一工程解碼字典_藍圖.md:220; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:837 |
| 165 | `Semantic Topology JIT / Dynamic Holarchy` | architecture_construct | `SUPPORT_ONLY` | `NAME_ONLY_REPAIRED` | True | True | source/SUNF-VNMCE V2.0-HMGF_討論.md:13575-13590; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:748,839 |
| 166 | `ONE ECP / Native PEP / ONE TQAEP（legacy functional aliases）` | legacy_alias | `ADAPT_CANDIDATE` | `PRESERVED` | True | True | source/E12-CRE V2.0 x E12-KAF_討論.md:555-559,1368-1374; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:1055-1058 |
| 167 | `IR4 guard：approved bridge + CP/TP/TNI + independent review` | math_contract | `EXPERIMENTAL_HOLD` | `DOWNGRADED_REPAIRED` | True | True | source/HQMCF-QFC V7.0-MCF_藍圖.md:77,209,235; AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md:45,285,724 |
