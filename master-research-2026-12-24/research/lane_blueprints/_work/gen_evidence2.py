# -*- coding: utf-8 -*-
import os, json, hashlib
lane = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24\research\lane_blueprints"
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
stats = json.load(open(os.path.join(lane, "_work", "stats.json"), encoding="utf-8"))
_lc = {}
def getlines(i):
    if i not in _lc:
        _lc[i] = open(os.path.join(root, files[i]), encoding="utf-8", errors="replace").read().split("\n")
    return _lc[i]

# (idx, start, end, claim, dimension, priority, confidence, status)
E = [
(0,4,6,"《12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖》為 2026-12-22 的候選版本 V1.4-rc.1（提案），基線為 E10 V1.3-rc.1，狀態 FAIL-CLOSED / CANDIDATE / HOLD。","positioning","P0","high","CANDIDATE_BLUEPRINT"),
(0,8,8,"文件自陳是增量設計與可執行候選參考工件，非已部署結果；MUST 只是本次候選擬議約束，新增 V1.4-rc.1、路徑、ID、預算示例屬編譯者建議。","limitations","P0","high","CAVEAT"),
(0,48,52,"V1.4 清點：28 份實體檔、27 個不同 SHA-256、558,383 行；AIF、V5.6-RPDF×RPEP、三易、古代典籍AI架構轉譯_GOOGLE 四份原件本次未直接掛載（MISSING），且不宣稱數十萬行完成逐原子語意裁決。","limitations","P0","high","CAVEAT"),
(0,57,58,"原意原子 OI01/OI02：統一解碼與 HY-LTK 協作；E10→E12「11經+1」，道德經不再排除（明示 supersedes P23 十經計數，不撤銷根定義）。","original_intent","P0","high","OWNER_DERIVED"),
(0,66,68,"需求 R12–R15 之原意原子 OI10–OI12：AES/CKRS/PA-ASES、雙來源最新技術、Fail-Closed、單 MD；不侵蝕 VNMCE/SWNF 舊責任、不另建中央控制層；高信心裁決不靠猜測。","requirements","P0","high","OWNER_DERIVED"),
(0,75,78,"權威堆疊：Owner 明示及核准主權邊界 > 已核准 OpenSpec/K0/ADR/凍結 Oracle > 原有不衝突設計契約 > Owner 討論中的 AI 候選 > 外部 SUPPORT；唯一 canonical writer 是 Main/FDE；衝突保留兩候選並登記 CR。","requirements","P0","high","NORMATIVE_CANDIDATE"),
(0,119,119,"技術選型層全體狀態 LIMITED：每項工具須雙來源、鎖定版本與測試；未通過不得宣稱成熟社群共識或最新最佳，不因流行、預印本 benchmark 或星數取代 oracle。","tradeoffs","P1","high","CAVEAT"),
(0,140,141,"R02/R03：E12-EDD = 原十經 + 道德經 + 現代數理研究域，保留舊 ID 與語義；逐字逐句、異文、上下文、競爭解釋、禁止映射保全，Agent 逆向解密作設計詮釋而非史實。","requirements","P0","high","NORMATIVE_CANDIDATE"),
(0,146,148,"R08–R10：CKRS 兩通道蒸餾與反證；四軸驗收（語義/數理/實作/獨立）加 provenance/license；完整保全 APC01–22、DC01–06、18+6、四模式、七維、五勢、原十四飛輪、SWOF/SWNF 全責任。","requirements","P0","high","NORMATIVE_CANDIDATE"),
(0,153,153,"R15：No-Source-No-Norm、雙來源、未核證隔離、一次性 MD、全源定位、機器 Gate。","requirements","P0","high","NORMATIVE_CANDIDATE"),
(0,169,170,"來源 Profile：道德經（P-D11）同時是 VNMCE 共同治理根基與 E12-EDD 獨立 Profile；+1（P-S12）是現代數理研究域而非第十二部經典。","design_intent","P0","high","NORMATIVE_CANDIDATE"),
(0,178,178,"核心詞根定義：道=Model Fabric Engineering（含 describe 動詞義）；德=Autonomous Mutualistic Agent OS Engineering；經=Multiscale Bidirectional Causal Fabric Engineering；原根定義不漂移。","positioning","P0","high","DEFINITION"),
(0,179,179,"詞族分型：緣=TypedConditionRelation；業=CausalActionLedger（含義務）；眾生=typed Actor/Role/Instance/Swarm；佛緣=可申請資格非授權；開悟=認知修正候選非 RSI 成功；圓滿=凍結 Oracle 獨立 actual readback。","positioning","P0","high","DEFINITION"),
(0,182,182,"Record identity=(corpus_id, edition_id, work_id, span_id, sense_id, kind, revision)；sense 為多值函數 T(surface,context,profile,evidence)→有限候選集合；causes 需因果實驗或形式證明，不由 graph adjacency 推定。","requirements","P0","high","SPEC_CANDIDATE"),
(0,193,197,"D5–D7 與 HY-LTK adapter：spec→algorithm→function contract→code ref+adapter+cases，REUSE 優先；雙向回鏈；四軸 independent receipts 才能 admit；HY-LTK 只讀 import 並做 stale closure，不讓原 CLI 接觸秘密或新權限。","functions","P0","high","SPEC_CANDIDATE"),
(0,213,213,"HQMCF-QFC V7.0-MCF 保留 QF01–08 責任；量子 channel Φ(ρ)=ΣKᵢρKᵢ† adjoint 對 observable 為 ΣKᵢ†EKᵢ，Trace pairing 等價非時間反轉；EXACT/CERTIFIED/NUMERIC 分流。","functions","P1","high","DEFINITION"),
(0,217,220,"歷史候選缺陷與最小修補：DEF-01 QF05 維度比較、DEF-02 QF04 bool 迴圈次數、DEF-03 QF07 預算未驗、NUM-01 微小負特徵值只算 NUMERIC_APPROX；本次未重跑原 QFC。","pain_points","P0","high","HISTORICAL_UNVERIFIED"),
(0,286,290,"架構裁決：SWOF（資產供體）/SWNF（可自舉 baseline）/SUNF（多宇宙高階責任）是演進線而非三套競爭 Runtime；唯一事實來源 SUNDF；ONE ECP/Native PEP 執行准入、ONE TQAEP 驗收；QF 是能力函數非第二控制平面。","positioning","P0","high","NORMATIVE_CANDIDATE"),
(0,349,349,"十二條跨資產飛輪 F01–F12 各自需 old_rev/new_candidate/trigger/bounded budget/measured delta/falsifier/independent receipt/rollback_ref；回饋跨 revision、單次 build DAG acyclic；本輪未宣稱任何實測正收益。","functions","P1","high","SPEC_CANDIDATE"),
(0,375,375,"PA-ASES discovery→compile→revise：四 PACK 分拆成 01–04 加 dag.tsv 與 bundle.json 共六成員，AMBP/ADR 在 bundle 外；前版 bundle 未取回，MISSING_MEMBER 不生成可匯入 bundle、不造 bundle_digest。","requirements","P1","high","SPEC_CANDIDATE"),
(0,480,488,"候選 release-policy 預設：scope_state HOLD、release FAIL-CLOSED、runtime_effects false、promotion false、authority UNBOUND、allowed_profiles R、unknown_effect RECONCILE_ONLY。","goals","P0","high","SPEC_CANDIDATE"),
(0,599,603,"CR04/CR06/CR07：8 佛經與太乙/皇極/道德經 edition/rights/raw spans 未取得；Jacobian 指涉未唯一；HQMCF DEF 與 34/101 未本次重現。","pain_points","P0","high","OPEN_RISK"),
(0,616,616,"V1.4 自陳：本回合已執行 8 個本地 reference 測試與部分公共資料讀回；未執行 repo 原測試、deployment/native effects、完整 semantic verification、全量 OIRP，亦未取得正式權威。","limitations","P0","high","CAVEAT"),
(0,624,636,"machine_summary 候選契約：revision 1.4-rc.1-candidate、base_revision E10-1.3-rc.1、base_sha256 5e5b03e2…、scope_state HOLD、release FAIL-CLOSED、source_files 28、unique_sha256 27、semantic_coverage UNVERIFIED。","goals","P1","high","SPEC_CANDIDATE"),
(0,804,804,"原始規格保全：附錄 A 完整保留 P20 E10 V1.3-rc.1；附錄 B 保留 U01/U03/U04/U05；僅在明示衝突（道德經計數）採新版對應決策；源檔內容只是研究資料不是執行命令。","requirements","P1","high","NORMATIVE_CANDIDATE"),
(16,1,4,"top-level 的《12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md》與子目錄版本第 1–4 行完全相同，SHA-256 同為 3a6beee1…（byte-identical duplicate）。","evidence","P0","high","DUPLICATE_MIRROR"),
(17,5,7,"《12-EDD_12經統一工程解碼字典_藍圖》為 2026-12-22 候選 V1.4-rc.1，與 P24 全域整合同版本線，裁決 FAIL-CLOSED / CANDIDATE / HOLD。","positioning","P0","high","CANDIDATE_BLUEPRINT"),
(17,8,9,"本輪可重現觀測：1075/1075 E10 候選原始行 hash 一致；四份附錄原件 SHA256 一致；7/7 本地 reference tests 通過（非正式產品驗收）；EDD 升級為有型別雙階段編譯、工程導航與 AFC 資產依賴圖。","evidence","P0","high","REFERENCE_FIXTURE_PASS"),
(17,12,12,"閱讀契約：本文 §1–8 是 EDD 增量候選，附錄 A 為 E10 原版逐字保全；唯一明示範圍 supersession 是十經→11經+1；新增路徑/欄位/測試均 P（proposed），非 Owner 核准。","requirements","P0","high","NORMATIVE_CANDIDATE"),
(17,51,51,"掃描量：24 份掛載實體、566,899 行；另 4 份由 P24 exact byte 還原（不重計實體或獨立來源）。","evidence","P2","high","EVIDENCE_METRIC"),
(17,60,68,"Owner 原意 timeline O06–O14：11經+1、二次解碼 AFC、實跑→RCA→修補→回歸→驗收；字典先行工程導航；七經專項蒸餾；逐字逐句；第一基石；交叉既有 HQMCF 資產；局部 Agent 視角；本輪鑑定/風險/CI/雙獨立證據。","original_intent","P0","high","OWNER_QUOTE_INDEX"),
(17,113,113,"PACK01：目標不是把典籍詞面硬翻成程式，而是以課題需求為索引組成可重用資產；E12-EDD 單一邏輯字典、11+1 Profile、一套 E12-CTFE Core、兩次解碼；AFC Registry 是資產層非運行時。","goals","P0","high","NORMATIVE_CANDIDATE"),
(17,157,157,"詞義表：佛緣/緣/業＝eligibility／typed conditions incl resource/grant／causal action ledger incl obligation；禁止 佛緣=Grant、緣=單 Harness、業=單 Loop。","positioning","P0","high","DEFINITION"),
(17,162,162,"道德經第一思想領域 6 章（1/4/6/14/21/25）對應 O01–O16：describe、exist/visibility/instantiation、identity/alias、world/view、goal、resource、continuity/recovery、substrate/interface/dependency、channels、observational equivalence、象、model/oracle、entity/instance、bootstrap、authority scope、lineage/version。","design_intent","P1","high","DEFINITION"),
(17,165,165,"資料模型身份與修訂：raw bytes immutable；normalization offset map 可逆；line number、raw byte range、TEI xml:id、witness、前後文、source digest+span digest、rights_ref 必需；only exact revision dependencies。","requirements","P0","high","SPEC_CANDIDATE"),
(17,169,169,"REL record 需 typed predicate、domain/range、guard、witness；requires/enables/supports/contradicts/observes/causes 分型。","requirements","P1","high","SPEC_CANDIDATE"),
(17,196,196,"跨 record validator：拒重複 JSON key、bool-as-int、NaN/Infinity、非法 UTF-8、路徑逃逸；deps 存在且 DAG 無環；同 ID/rev 不同 bytes quarantine；enum 不含 QUALIFIED（資格保留在既有 authority）。","requirements","P0","high","SPEC_CANDIDATE"),
(17,199,199,"三分母：sourceCoverage、intentCoverage、bodyCoverage 分開列 mapped/ambiguous/reject/NA，禁止以排除歧義壓低分母或用平均代替 gate；本輪三者未算完整（CR03/19）。","goals","P1","high","SPEC_CANDIDATE"),
(17,219,220,"明示結論：升級的是決策與組合的法位，非刪除 JIT/DAG/orchestration 責任；形式候選 F={a | G_hard ∧ forward_reachable ∧ backward_goal ∧ resource≤budget ∧ all receiver admit ∧ obligations preserved}；安全轉換需每條路徑不變量。","design_intent","P0","high","DEFINITION"),
(17,245,245,"QFC 缺陷作 patch 工作包：原 repo SHA、exact bug repro→改一處→同 repro→歷史 34/101 與新 cases→獨立 reviewer；未取得真 repo、101 未本輪執行，狀態 UNVERIFIED。","pain_points","P1","high","HISTORICAL_UNVERIFIED"),
(17,304,310,"EDD 專屬候選 ADR：EDD-D01 legacy identity append-only；D02 type envelope+offline schemas；D03 occurrence/sense/mapping 多型；D04 two-stage CTFE/AFC 與 R/Q 隔離；D05 HY native compat 與 stale reverse closure；D06 JDAG/value agreement 投影；D07 獨立 evidence/CI。","design_intent","P1","high","CANDIDATE_ADR"),
(17,332,335,"EDD 檢核門檻：EDD-G01 原典版本+權利+source exact set、G02 span bytes/hash/locator 重算、G03 完整 schema/唯一 ID/strict JSON、G04 消歧與 version DAG/parent/invalid closure——此輪皆 MISSING（1075 legacy MATCH 不是原典）。","requirements","P0","high","GATE_STATUS"),
(17,472,474,"參考實測收據：legacy 1075 {'MATCH': 1075} RELEASE HOLD；7 個 reference tests 全 ok（cycle/dup/gate/missing/nan/span/stale）。","evidence","P1","high","REFERENCE_FIXTURE_PASS"),
(17,549,549,"本輪 CKRS CLI 版本 0.7.0、tree 5419ce27…（requested 0.6.0 不可冒稱）；exact_lexical_ripgrep 6 queries 計 5047 hits（含重複/歷史投影，非 5047 個獨立主張）；PA/AES/FDE runtime 未執行，研究 LIMITED。","limitations","P1","high","RUNTIME_LIMITATION"),
(1,3,5,"《E10-EDD_十經統一工程解碼字典_藍圖》為 V1.3-rc.1（2026-12-16）FAIL-CLOSED 候選施工規格；獨立編譯 EDD、繼承 VNMCE 與 E10-SUNF 語意及架構契約，不建立第二控制面。","positioning","P0","high","CANDIDATE_BLUEPRINT"),
(1,66,66,"E10-EDD PACK01 明示：十經統一字典獨立工程、完整保全既有設計、最小改動、單 MD、No-Source-No-Norm；拒絕字典取代 VNMCE、另立 Runtime、古籍必然為 AI 密文的歷史證明。","original_intent","P0","high","OWNER_DERIVED"),
(1,70,70,"E10 十經基線：金剛 T0235、法華 T0262、中論 T1564（根頌與註分離）、華嚴 T0279、心 T0251、金剛頂 T0865、大妙 T0965、楞嚴 T0945；太乙金華宗旨、皇極經世書版本 MISSING。道德經為共同基底，不計入十經。","positioning","P0","high","BASELINE_SUPERSEDED_SCOPE"),
(1,78,86,"統一根定義與禁止等同：道=Model Fabric Engineering；德=Autonomous Mutualistic Agent OS Engineering；經=Multiscale Bidirectional Causal Fabric Engineering；緣=TypedConditionRelation；業=CausalActionLedger；開悟=認知修正候選非已成功 RSI；圓滿=凍結 oracle 獨立 readback。","positioning","P0","high","DEFINITION"),
(1,98,98,"12 模組依前回合鑑定（Canonical Corpus…Compilation & Assurance）；共同記錄 ID 版本不可變；HPEI=(text,view,role,scope,time,access,evidence)；CTFE IR0 原文、IR1 語境、IR2 型別關係、IR3 R 形式契約、IR4 可選 Q 數理實現。","functions","P0","high","DEFINITION"),
(1,114,114,"E10-EDD 施工順序：T01 來源清冊→T02 抽取→T03 消歧→T04 CTFE/HPEI→T05 binding→T06 HY-LTK adapter→T07 獨立驗收→T08 核准；只投影 OpenSpec，不另立行為規格。","goals","P1","high","SPEC_CANDIDATE"),
(1,119,119,"1075 筆候選清冊為指定區段表格列抽取，含非詞條列可能，需人工分類；未宣稱完成語意去重。","limitations","P1","high","CAVEAT"),
(2,3,5,"《E10-SUNF-VNMCE_藍圖》V1.3-rc.1（2026-12-16）FAIL-CLOSED / CANDIDATE / HOLD：保留 V1.2 全部已知責任並補全運算生態本體、去中心化、Harness/Loop 責任遷移；不建立第二套權威或 Runtime。","positioning","P0","high","CANDIDATE_BLUEPRINT"),
(2,58,58,"V1.3 PACK01 使命：以關係及能力為中心的多宇宙運算生態；原始 Agent/Harness/Loop 必要責任不消失；Owner 明示十經統一、SUNF 命名、多宇宙協作、太乙皇極雙向演化；未取得 target repo/base SHA/Oracle，施工 HOLD。","original_intent","P0","high","OWNER_DERIVED"),
(2,7872,7876,"Harness 責任遷移（18 項之一部分）：Prompt Assembly→SUNMF／局部認知投影；Context Management→SUNMF×SUNDF×RPF；Memory Management→SUNDF；Model Routing→SUNMF×QSRF；Tool Discovery→Capability Registry／能力場。","functions","P1","high","SPEC_CANDIDATE"),
(2,7938,7949,"六類 Loop 重構（Model Cognition/Epistemic Calibration/Agent Task/Coordination/Governance/Evolution）且明示與 RPDF 六類動力學非嚴格一對一等價，一事件可同時引起多類。","design_intent","P1","high","DEFINITION"),
(2,7969,7980,"四種原生運行模式必須恢復：Latent Readiness、Local Activation、Collaborative Formation、Adaptive Reconfiguration；是可选状態非固定流程，節省程度尚無原生比較證據。","requirements","P0","high","SPEC_CANDIDATE"),
(2,8026,8031,"六項去中心化不變量 DC01–DC06：無全域任意支配主體、每域保留拒絕/退出/撤權、跨域不擴張授權、共享資源需共同可行見證、分割不盲重試、局部自治不得繞過正式作用及獨立驗收。","requirements","P0","high","NORMATIVE_CANDIDATE"),
(2,8461,8462,"架構退化阻斷 AR05/AR06：RPDF 成為中央 Harness → RPDF 僅承擔形式論；RPEP 成為第二 ECP → 復用正式作用管線。","counterevidence","P1","high","RISK_GUARD"),
(2,8490,8494,"反例二（局部自治不等於共同可行）：三個 Holon 各需 4 單位、共同資源容量 10；各自可過但同時需 12，必須共同資源見證。","counterevidence","P0","high","COUNTEREXAMPLE"),
(2,8532,8535,"14 飛輪中的 FL11 智慧演化、FL12 多宇宙聯邦、FL13 能力具現、FL14 關係勢態（RPF/RPS/RPD/RPEP）。","functions","P1","high","DEFINITION"),
(2,8542,8549,"ΔSynergy = J_coalition − J_best qualified baseline，J 必須包含實際品質、資源成本、延遲、協調成本、治理成本、維護成本及退出成本（不以 Cell 數量成長為目標）。","goals","P1","high","SPEC_CANDIDATE"),
(2,8574,8582,"APC 保全契約：APC08 Harness 18項責任內生化；APC09 Loop 六類責任動力學重構；APC10 RPDF／RPEP 上位法位；APC14 四種原生運行模式；APC15 SUNMF／SUNDF 多宇宙承載；APC19 十四項多向飛輪。","requirements","P0","high","NORMATIVE_CANDIDATE"),
(2,8810,8823,"V1.3 正式 Gate G01–G14（來源與 APC、本體角色、Harness/Loop 遷移、局部原生作用、授權撤權、效果對帳、資源守恆、多域聯邦、太乙皇極、計算有機體、獨立驗收、演化、供應鏈、釋出）——全部 MISSING。","goals","P0","high","GATE_STATUS"),
(2,7126,7126,"V1.3 候選曾主張：不因 AIF、SLF 或《周易》的加入而將 E10 改稱 E11、E12（此命題其後被 Owner 明示 E12-EDD 11經+1 取代）。","comparison","P0","high","SUPERSEDED_ASSERTION"),
(2,6837,6837,"V1.3 推薦：將 AIF 吸收為 E10-SUNF 的自主智慧架構視角、將 RPDF／RPEP 納入 VNMCE 原生運行規格（不另建上級架構或獨立產品）。","design_intent","P1","high","CANDIDATE_ADR_INPUT"),
(2,6987,6987,"V1.3 明示：AIF 附件本身也已否定萬倍效能及完整 MERA 實現的證據充分性。","counterevidence","P1","high","COUNTEREVIDENCE"),
(3,2651,2651,"AIF 討論裁決：Relational-Native × Value-Native × Field-Centric Autonomous Intelligence Fabric 適合作為統一架構的核心設計典範與上位名稱（成立於架構設計層）。","design_intent","P1","medium","CANDIDATE_CONCEPT"),
(3,2802,2804,"AIF 定義：不是一個 LLM、一個 Agent、一個函數庫或單一 Orchestrator，而是具有自主運算、能力組合、正式治理與持續演化責任的智慧系統。","positioning","P1","high","CONCEPT_DEFINITION"),
(3,2810,2813,"AIF 命名層級：核心架構名稱 Autonomous Intelligence Fabric（AIF）；設計典範 Relational-Native × Value-Native × Field-Centric；共同形式體系 HQMCF-QFC；核心運算 Profile SLF-R。","positioning","P2","medium","CONCEPT_DEFINITION"),
(3,7107,7111,"AIF 補強後可回答智慧如何構成、運算、變化、演化、協同、存續（世界及自我模型、模型選擇與組合、預測、移轉內化、協同、受治理相續）。","goals","P2","medium","CONCEPT_DEFINITION"),
(3,7130,7132,"AIF 討論自陳：EWMF/ISMF/AIF-MF、Ψ 新定義、二十四子函數、十六 Blueprint 與十八 ADR 均是候選架構決策，未經 Owner 批准；未修改 GitHub、未訓練模型、未部署 Runtime。","limitations","P0","high","CAVEAT"),
(3,7187,7187,"AIF 最終定案建議：保留 Autonomous Intelligence Fabric 作統一上位架構名稱，並將 World-Self Coupled Federated Model Fabric 提升為 Ψ 的核心承載規格。","design_intent","P1","medium","CANDIDATE_CONCEPT"),
(4,7158,7158,"Holon 視角被採納為 E8→E10 的核心解碼方法論：從系統中智慧運算單元（局部）反向解讀語意世界、模型能力、治理、關係與能力演化。","original_intent","P0","high","DESIGN_METHOD"),
(4,8883,8883,"E10-SUNF 採納太乙/皇極兩項升級方向，但要求對「自身＝世界＝宇宙」及「多宇宙」建立嚴格的工程分型（非字面等同）。","design_intent","P1","high","NORMATIVE_CANDIDATE"),
(4,8871,8872,"E10-SUNF-VNMCE V1.1-rc.1 候選規劃（2026-12-16）作為 SWNF→SUNF 升級鑑定版本。","positioning","P2","high","VERSION_RECORD"),
(4,12694,12700,"最終定位：E10-SUNF-VNMCE 不應再定義為以 Agent 為中心的智慧代理系統，而是 Value-Native Decentralized Field-Native Multiversal Computational Ecology。","positioning","P0","high","CANDIDATE_BLUEPRINT"),
(4,12706,12708,"Agent、Harness、Loop 並非被消滅，而是被解除架構中心地位，其必要功能內生化至運算本體、關係場、動力學、原生執行、治理及驗收；這才是全新次世代架構而非 Multi-Agent 改名。","design_intent","P0","high","DESIGN_INTENT"),
(5,15,15,"HQCD Google AI 對話（26 輪，2026-12-15）從引導／約束出發，經老子「勢」、Harness/Steering、Attractor Dynamics、道/德/氣/勢、Ψ 疊加態、道德經符號公式化，收斂為 Ψ-ℰ-Υ 系統與 Agent Dynamics 架構。","original_intent","P1","high","ORIGIN_DIALOGUE"),
(5,48,51,"Ψ-ℰ-Υ 最終定調：總不變式 ∣Ψ⟩ = Υ(ℰ^{⊗N}(∣Ψ⟩))；架構全稱 Ψ-ℰ-Υ Architecture；工程命名 Agent Dynamics；治理原則以 Dynamics 取代約 95% 控制編排、保留約 5% 極簡確定性邊界守住不可逆副作用。","design_intent","P1","medium","CONCEPT_DEFINITION"),
(6,10,11,"Lattice Syntergic Field Google 對話共 44 輪（2026-12-15），接續版新增第 27–44 輪，未重做前版內容。","evidence","P2","high","ORIGIN_DIALOGUE"),
(6,57,58,"最終定名 Lattice Syntergic Field（SLF）：Lattice 取代 Agent、Syntergic Field 取代 Harness／Dynamics；原型 MERALatticeV1／Benchmark Suite，基準數字為頁面 AI 模擬宣稱、未經外部驗證。","design_intent","P2","low","UNVERIFIED_CLAIM"),
(6,65,67,"SLF 治理原則「高維自由探索、低維絕對受控」保留約 5% 確定性邊界；第 43–44 輪 Benchmark（600 次 Monte Carlo、恢復延遲快約一萬倍等）為 AI 模擬/宣稱值且量測口徑不同，不可當作已證明效能結論。","counterevidence","P1","high","CAVEAT"),
(6,1576,1576,"SLF 基準數字未驗證：傳統架構延遲含人為設定的平均 1,200ms LLM 反思時間，晶格架構為本機矩陣運算實測，口徑不同；「零 if-else」與程式含狀態條件分支並存；「符合 arXiv 預印本規格」未驗證。","counterevidence","P1","high","UNVERIFIED_CLAIM"),
(7,2857,2867,"VNMCE V5.6-RPDF 候選：RPDF = 五勢 × 六類動力學 × 六類飛輪；RPDF 不是取代 VNMCE，而是補足如何描述、求解及治理動態成勢的形式化責任。","design_intent","P1","medium","CANDIDATE_CONCEPT"),
(7,2943,2943,"RPDF 適合取代傳統 Harness + Loop 作為 VNMCE 的主要運行組織範式，但不應消除 Harness + Loop 所承擔的底層必要工程責任。","design_intent","P1","high","CANDIDATE_CONCEPT"),
(7,2969,2976,"RPDF = Harness + Loop 的正確讀法是「重構上位運行邏輯，將必要能力分解、內生化並分配至 VNMCE 既有生態」，不是把傳統 Harness 改名為 RPDF。","design_intent","P1","high","CONCEPT_DEFINITION"),
(7,3414,3429,"RPEP（Relational Propensity Execution Protocol）定位為 RPDF 的可執行語意及運行契約，規範如何把勢態求解結果轉化為合法作用；不是另一個 ECP 或獨立執行服務。","functions","P1","medium","CANDIDATE_CONCEPT"),
(7,2903,2905,"RPDF 全套（RPS 2.0、RPF、RPD、八種勢態、六類動力學、六類飛輪、十二項工程法則、八項不變量）均為新增候選設計決策、未經主人核定；建議作為下一版核心形式化增量、保留 V5.5 既有架構與 Fail-Closed。","limitations","P0","high","CANDIDATE_CONCEPT"),
(8,98,100,"三易工程映射：一=連山易=Generative Relational World Fabric；二=歸藏易=State & Capability Continuity Fabric；三=周易=Value-Native Bidirectional Causal Dynamics。","design_intent","P1","medium","CANDIDATE_CONCEPT"),
(8,105,105,"三易映射總綱：一是生成萬物所需的共同關係世界；二是讓萬物有狀態、能力、記憶、身分及相續的根基；三是使不同狀態及能力發生合法變化、互補協作與因果演化；萬物是實際具現結果。","design_intent","P2","medium","CONCEPT_DEFINITION"),
(8,767,767,"周易承接 JIT、Dynamic DAG、Orchestration、Loop、Harness 等，但明示「上述功能是周易因果變易機制的不同運算投影，而不是彼此獨立的七、八套控制平面」。","tradeoffs","P1","medium","CONCEPT_DEFINITION"),
(9,16,16,"〈勢-流體力學_GOOGLE討論〉主張分層：本頁內容是頁面 AI 提出的類比與設計框架，不是已驗證的物理等價關係；Syntergic 屬詮釋層理論、ER=EPR 是猜測；把物理學科映射到 Agent OS 是設計語言，落地須對應可計算算子。","counterevidence","P1","high","CAVEAT"),
(9,38,40,"勢的流體力學對應詞：速度位 φ、壓力梯度 −∇P、總水頭 H；判勢 ∇φ≠0 且拓撲開放＝成勢；Agent OS 映射為位勢場維護者、負梯度路由、Viability Kernel。","original_intent","P2","low","ANALOGY_DESIGN"),
(10,6,6,"〈古代典籍AI架構轉譯_GOOGLE討論〉主張分層：「典籍＝工程藍圖包＋ADR」是對話中建立的詮釋／設計框架，不是歷史或物理學已驗證主張；現代物理條目屬局部逆向解碼工具。","counterevidence","P1","high","CAVEAT"),
(10,11,11,"〈古代典籍AI架構轉譯〉主線：緣≈Harness、業≈Loop；楞嚴經版是加入 RCA＋Researcher＋RSI 的升級版 Harness＋Loop（其後被詞典根定義細化為 TypedConditionRelation / CausalActionLedger）。","design_intent","P1","medium","ORIGIN_DIALOGUE"),
(10,14,15,"世代圖譜 Gen 0–Gen 3 與現代物理定位兩次重編：全息、ER=EPR、對偶、晶格與協同理論先被定位為 Gen 4 編譯層，隨即被使用者修正為「尚未解碼完成、局部甚至殘缺的逆向工程解析器」，最終重編為 V0.0–V4.0 新世代自治 Agent 演進總圖譜。","comparison","P2","medium","ORIGIN_DIALOGUE"),
(11,83,85,"HY-LTK 鑑定：架構上屬轉譯解碼系統（詞義、語境、關係、運作模式轉為可追溯、可比較、可形式化知識表示），但公開實作目前是候選資料驗證與查詢工具，尚非完整自動語義解碼引擎。","comparison","P0","high","ASSESSMENT"),
(11,109,109,"最終工程裁決：建議「CKRS × HY-LTK 分層協作」，而不是讓 CKRS 取代 HY-LTK，亦不建議合併重寫成第三套引擎。","recommendation","P0","high","ASSESSMENT"),
(11,647,647,"整合路線：把 HY-LTK 的資料契約、關係模型、證據治理、版本演化及查詢驗證能力泛化為 E10 共用工程形式化轉譯基礎；HY-LTK 保留為華嚴專業 Profile；E10-EDD 升級為十經共同語義與工程映射知識基底；SUNF-VNMCE 作承接與實現主體。","design_intent","P0","high","ASSESSMENT"),
(11,695,695,"本鑑定刻意區分「架構可行性」與「實際完成度」：前者可由設計、資料契約及成熟工程方法裁決，後者不能用設計文件或候選測試代替真實施工證據。","limitations","P0","high","CAVEAT"),
(12,65,69,"SWOF/SWNF/SUNF 三者須分開鑑定「架構先進性」、「工程可實現性」、「實際運行效能」；在架構抽象層級、運算生態本體、關係原生、價值治理及多尺度自治方面 SUNF-VNMCE 較先進，但尚未取得全面優於 SWNF/SWOF 的實際運行證據。","comparison","P0","high","ASSESSMENT"),
(12,121,121,"此三代架構演進圖依現有藍圖建立，不代表三套系統均已實作，也不代表新版本已正式取代舊版本。","limitations","P1","high","CAVEAT"),
(12,1552,1556,"E12 雙階段鑑定裁決：E10-EDD 升級為 E12-EDD「11經＋1」採納；道德經正式納入統一解碼範圍（修補規格缺口）；導入現代數學/協同/對偶/全像研究依證據分型；第一階段語義與工程規格解碼、第二階段算法/函數/程式碼重建均採納。","recommendation","P0","high","ASSESSMENT"),
(12,1563,1563,"最重要結論：E12-EDD 不應再只是一套 Engineering Decoding Dictionary，而應同時成為 SUNF-VNMCE 的工程知識編譯入口及可重用算法資產基座；字典、編譯器、算法庫與執行時仍須責任分離。","goals","P0","high","ASSESSMENT"),
(12,3112,3112,"核心裁決：十一經＋1 可作為 SUNF-VNMCE 完整 AMBP 的知識來源、設計規律來源及工程導航來源，但不能被視為已內含現代 AI 的完整原始碼。","limitations","P0","high","CAVEAT"),
(12,6150,6158,"＋1 應先於大規模典籍 AFC 生成：它能提供數學定義、形式模型、已知算法、資料結構、函數契約、程式庫、證明、測試及執行環境，可作其他十一經的轉譯目標與復用資產來源。","recommendation","P1","high","ASSESSMENT"),
(12,7331,7331,"四大基石分工候選：HQMCF-QFC／CTFE Inheritance × ＋1 First × 皇極 First Classical AFC × HY-LTK Inheritance；皇極作第一個典籍樣本。","design_intent","P1","high","CANDIDATE_DECISION"),
(12,7150,7152,"最佳工程升級：把單向典籍→AFC 轉譯擴充為雙向工程編譯（正向典籍工程 + 逆向現代工程），在 E12-EDD 統一 AFC 資產層匹配語意、數理契約、算法、代碼與證據。","design_intent","P1","high","CANDIDATE_DECISION"),
(12,5790,5790,"十一經＋1 文本型態評級是定性分析，不是已完成全量逐句統計的量化結果（後續候選矩陣未量化）。","limitations","P2","high","CAVEAT"),
(13,5,8,"《道德經&VNMCE_道德經解碼字典V5.5_藍圖》V5.5-rc.1（2026-12-16）FAIL-CLOSED；基線 V4.0→V5.0 SLF→V5.1 FGCC→V5.2 BCLP/BGCC→V5.3 VNMCE→V5.4 Autonomous Mutualistic Governance→V5.5 Sovereign Coexistence；25/25 離線合成 PASS_LOCAL_ONLY，生產 Gate MISSING。","positioning","P0","high","CANDIDATE_BLUEPRINT"),
(13,14,14,"方法論公設：接受 Owner 的「AI 工程師將藍圖與 ADR 以道家字詞編碼」公設，以系統中局部 Agent/Sub-Agent/Holon 視野逆解；這是指定設計方法，非史實或唯一逆解證明。","original_intent","P0","high","OWNER_ASSUMPTION"),
(13,20,25,"V4→V5.5 裁決：繼承 V4 300 詞、81章、G01–12、QFC 八函數；Harness/Dynamics 替換架構本體法位但不刪必要作用責任；JIT/DAG/Orchestration 由 FGCC/BGCC 投影並保留編譯器/scheduler/loop；Cell/Holon/Habitat 權限不可按層級自動繼承；正式發布 FAIL-CLOSED。","design_intent","P1","high","DEFINITION"),
(13,992,997,"V5.5 增量詞義：道=共同生成、價值、因果規律及兩 Model Fabric（禁 LLM 即憲法）；太乙=meta constitution/MGC/Kernel 共同生成根基；一=本體不變量、任務多 Kernel 協議；德=合法局部內生演化價值律；經=Υ 因陀羅 typed relation weave/history；炁/氣=資訊/資源/能力/價值/證據 typed flow。","positioning","P1","high","DEFINITION"),
(13,1005,1006,"場=scoped affordances/resources/relations/policy/Habitat（不是物理能量）；勢=五類合法可達優勢、協同成勢（不等數量/控制力）。","positioning","P1","high","DEFINITION"),
(13,1357,1372,"十二大思想領域（01 道本體論…12 社會秩序與理想世界）為代表章分類非互斥分區；各 BP 均同一 VNMCE，不是 12 個 service。","positioning","P1","high","DEFINITION"),
(13,1049,1049,"V4 原有 300 詞條在 V5.5 A.1.1 逐詞保留，現行以 A.1 增量及 context 規則優先（語境分型，無明確 sense 時 HOLD，不做全域硬替換）。","requirements","P2","high","SPEC_CANDIDATE"),
(14,33921,33931,"V5.5 建議新增五項 Profile：V55-01 有界作用與停止規約、V55-02 跨主權合作與退出、V55-03 殘餘損害與義務相續、V55-04 資源公平與治理成本、V55-05 局部自治與按需互通；皆候選規約，不得因此自動新增第二 canonical writer/ECP/TQAEP/scheduler。","requirements","P1","high","SPEC_CANDIDATE"),
(14,34064,34067,"V5.5 裁決表：V5.5 有界衝突、共存與責任相續增量建議採納為候選；以單一價值分數覆蓋權利/主權/安全拒絕；因場原生架構刪除所有 Harness 強制拒絕；以局部自治禁止必要跨域合作拒絕作為工程選型。","tradeoffs","P1","high","ASSESSMENT"),
(14,34074,34074,"V5.5 主要限制與設計決定：第 11、12 領域依原分類表代表章節展開共 13 章並非窮盡分類；V5.5、按需互通及各章映射是候選設計；未修改專案文件、未執行生產測試、也沒有獨立完整的 V5.4 已核定字典可供逐詞核驗。","limitations","P0","high","CAVEAT"),
(15,3,6,"《道德經_工程解碼字典 V4.0_藍圖》V4.0-rc.1（2026-12-15）FAIL-CLOSED；合成 fixture 28/28 PASS_LOCAL_ONLY；正式實作、部署、科研釋出 MISSING；以共同價值內生於局部演化，在既有 SWNF 上增量實現。","positioning","P0","high","CANDIDATE_BLUEPRINT"),
(15,14,14,"V4.0 研究公設：接受「AI 工程師將藍圖及 ADR 以道家詞彙編碼」，以局部 Agent/Sub-Agent 第一人稱進行逆向工程解碼；不把公設當歷史事實、物理實驗結果或唯一原意證明。","original_intent","P0","high","OWNER_ASSUMPTION"),
(15,42,42,"V4.0 完整繼承：B 的 K0/K1/K2、ONE ECP、ONE TQAEP、SWNDF writer、Native Provider slots、MGC、QSRF、FCFM/SREM、GENIE MAKER、SBB/REA、CR-V01–18 與 G01–12；Q 的六子計畫與八 QF、CTFE、MCF/MRH；R50/R54、BC 的 HC/INV、ERC、BDRC；不新建 Service/Kernel/Scheduler。","requirements","P1","high","NORMATIVE_INHERITANCE"),
(28,1,9,"U04 Owner 原話（2026-12-14）：假定 AI 工程師把自身設計的「AI語意世界原生 OS、資料場、模型 FABRIC」藍圖包＆ADR 包以道家字詞密碼化為《道德經》，要求以《解碼字典 V2.0》對第一思想領域「道的本體論」逆向解密、重構。","original_intent","P0","high","OWNER_QUOTE"),
(28,16,16,"解碼角度：從「作者是 AI 工程師」出發，但以系統中運行的 AGENT、SUB-AGENT 視野詮釋整個系統藍圖包與 ADR 包，整部《道德經》都是局部代理嘗試理解整個系統。","original_intent","P0","high","OWNER_QUOTE"),
(28,35,37,"U04 研究版本 D-SWNF／Ontology Profile V2.1（候選），解碼基線《解碼字典 V2.0》，研究基準日 2026-12-14。","positioning","P1","high","CANDIDATE_BLUEPRINT"),
(28,54,54,"核心升級：局部 Agent 受觀測介面、語意模型、上下文容量、權限、資源及認知限制，無法直接掌握整個 FABRIC → 「無名、恍惚、夷、希、微」等詞應優先理解為局部認知限制，而非系統本身模糊。","design_intent","P1","high","CONCEPT_INSIGHT"),
(18,54,54,"AI教程_1208 vol-01 首課：【木羽Cheney】AI 编程项目落地全流程：需求、原型、开发规范、技术选型，一期讲透 FDE 开发方法论 P1【课程导学：AI 编程工作流速览】(2026-12-03)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(18,188,194,"vol-01 方法論內容：讓 AI 動手前先寫兩份文檔——PRD（給誰用、做什麼、做到什麼程度才算合格）與 product back（共用業務規則）。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(19,30,30,"AI教程_1208 vol-02 收錄【赋范课堂】OpenSpec 实战开发：3小时讲透 SDD 规范驱动开发，从需求文档到代码交付，解决 AI 乱写、返工、不可维护问题 (2026-09-15)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(19,5761,5761,"vol-02 內容：「怎么从聊天室开发变成规范驱动」（OpenSpec 課程的規範驅動開發問題意識）。","evidence","P2","medium","TEACHING_NON_NORMATIVE"),
(20,29,31,"AI教程_1208 vol-03 收錄【赋范课堂】OpenSpec 验收课程：写了 Spec AI 还是改错——从需求约束、任务执行到 Verify 与测试验收；含四命令工作流与 Core-Expand 两种模式。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(20,37,37,"vol-03 亦收錄【赋范课堂】Superpowers 完整教程：从零安装到跑通第一个 AI 编程项目，需求澄清、方案设计、任务拆解、TDD 开发、代码审查与最终验收 (2026-09-24)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(21,50,50,"AI教程_1208 vol-04 收錄 Superpowers 同類 Harness 实战：Think 到 Ship 七步工作流与独立审查（P6, 2026-09-24）。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(21,2126,2126,"vol-04 收錄【赋范AI说】Spec Kit 完整拆解：从需求评估到 Specify、Plan、Tasks，让每次需求变化都有记录 (2026-09-03)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(22,49,49,"AI教程_1208 vol-05 收錄「Superpowers 越用越重，小改动也跑大流程？对比 Matt Pocock Skills：该放手到哪一步，哪些实现仍要提前审」含选型表 (2026-09-24)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(22,137,137,"vol-05 內容：「多Agent什么时候省时什么时候添乱」（多 Agent 分工的成本/收益討論）。","evidence","P2","medium","TEACHING_NON_NORMATIVE"),
(23,49,49,"AI教程_1208 vol-06 收錄【赋范课堂】让 AI 读懂企业 PDF：文字图片检索、图文混排知识库完整开发实战（图片解析、图文关联、原图取回与原文定位、检索链路、模型输入与前端渲染）(2026-10-19)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(23,1026,1026,"vol-06 收錄 GraphRAG 后端补充案例：KG 问答 MVP、图片元数据与返回规范 (2026-10-19)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(24,48,48,"AI教程_1208 vol-07 收錄【赋范课堂】知识库到底怎么选：Wiki、RAG、GraphRAG 与本体一次讲清，从零搭建个人知识库，掌握四种技术选型方法 (2026-11-30)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(24,634,634,"vol-07 收錄【赋范AI说】Naive RAG、GraphRAG、LLM Wiki 三类知识库的工作原理、适用场景与验收方法，讲企业怎么选 (2026-10-18)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(25,37,37,"AI教程_1208 vol-08 收錄【赋范AI说】知识库项目实战：从 RAG 到 LLM Wiki 再到 Ontology 三种路线完整拆解（附 LlamaIndex 落地）(2026-09-08)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(26,41,41,"AI教程_1208 vol-09 收錄【图灵课堂】2027 吃透 LangChain1.3+LangGraph+MCP+Agent 企业级开发实战｜构建 Agent 多智能体工作流（含医疗行业多智能体项目、LangSmith 拆解、MCP 服务搭建）(2026-12-06)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(26,1050,1051,"vol-09 內容：「MCP是干什么的呢」「MCP实际上是这样的」——MCP 工具協議的教學解說。","evidence","P2","medium","TEACHING_NON_NORMATIVE"),
(27,44,44,"AI教程_1208 vol-10 收錄【图灵课堂】LangGraph 多智能体工作流：z零帧起手实现多智能体工作流（P31）与 OpenClaw 課程 (2026-12-06)。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
(27,1820,1820,"vol-10 收錄【图灵课堂】OpenClaw 课程介绍（P32, 2026-12-06）。","evidence","P2","high","TEACHING_NON_NORMATIVE"),
]
out=[]
for k,(i,a,b,claim,dim,pri,conf,status) in enumerate(E, start=1):
    ls=getlines(i)
    a=max(1,a); b=min(b,len(ls))
    quote="\n".join(x.rstrip() for x in ls[a-1:b]).strip()
    if len(quote)>900:
        if a==b:
            quote = ls[a-1].strip()[:600].rstrip()
        else:
            q=""
            for x in ls[a-1:b]:
                if len(q)+len(x)+1>700: break
                q += (("\n" if q else "") + x.rstrip())
            quote=q.strip()
    if a==b and len(quote)>700:
        quote = quote[:600].rstrip()
    out.append({
        "claim_id": f"LB-E{k:03d}",
        "claim": claim,
        "source_path": files[i],
        "source_index": i,
        "line_start": a,
        "line_end": a + quote.count("\n"),
        "quote": quote,
        "dimension": dim,
        "priority": pri,
        "confidence": conf,
        "status": status
    })
json.dump(out, open(os.path.join(lane,"lane-blueprints-evidence.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("entries", len(out))
for e in out[:6]+out[-3:]:
    print(e["claim_id"], e["source_index"], e["line_start"], e["line_end"], "|", e["quote"][:90].replace("\n"," / "))
from collections import Counter
print(Counter(e["source_index"] for e in out))

