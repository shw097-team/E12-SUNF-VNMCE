# LANE C2_REPORT — 16–26 價值協議／PAVE 全檔實讀與不信任逐主張帳本前報告

- 日期：2026-12-28（研究包日期）。
- 角色：`GENIE-FINAL` 唯讀子代理 Lane C2；不改原件、不動憑證、不施工。
- 研究包根：`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\research\2026-12-27_五SESSION_SUNF-VNMCE整合研究包`。
- 任務範圍：`16_價值協議管線CKRS` 至 `26_PAVE拼接接線IOEL-CAME-SPFR`，含所有附錄。
- 覆蓋：**40/40 檔完整實讀，合計 428,282 bytes**；本檔為唯一寫入。
- 交叉核對：另抽讀 `39_LAFE收斂修訂版五件分工協作CKRS` 全文，及 `40_升級新版總規劃CKRS` 的 §七、§八、§九、§十一等門檻／選型／supersede 段，**僅用於辨識 39/40 與 16–26 的衝突**；39/40 不計入上述 40 檔覆蓋數。

**證據讀法**：本報告把「文件作者自己標的 VERIFIED／SUPPORTED」降為原報告主張，不當成 C2 已核實。C2 本地能確認的範圍只有：檔案存在、位元組數、本文內容、文件之間的相互引用與矛盾。外部論文、套件版本、法規與廠商數字均未由 C2 對外重查；一律按「文件記載」引用。標示 `MISSING` 代表在本次實讀材料中沒有定義或沒有數值，不是斷言全世界不存在。

---

## 0. 給主線的 Top 5 發現

1. **16–26 不是最終口徑；若 39/40 自述的裁決序成立，22 的 `PAVE-SPEC/1` 已有多處被超車。** `40` §九第 2 列明寫「包 25–27 的 OPA-primary 是中間口徑」，最終改「表格＋CEL 唯一執法面，OPA 延後觸發，Cedar 砍出 runtime」；39/40 並且「砍 biscuit／Cedar」、PAVE 常駐預算 0。這與 25/26 的 OPA 主選、biscuit 通行證直接衝突，不能把 25/26 當最終施工包。

2. **核心範式轉向有連續證據鏈：共贏函數／權重最佳化 → 決策記錄 → 共同可行見證 → 字典序＋滿意門檻；但「型別化拒絕」「放鬆階梯」「MFW／ERC」在 16–26 沒有完整 schema。** 39/40 才把「NO_DEAL 放鬆階梯」「型別化拒絕語意」列為 PAVE 擁有物並給出部分規則；16–26 則散見 `NO_DEAL`、`UNKNOWN`、`BLOCKED`、`ABSTAIN`、`DENY`、`TASK_DONE/ERC/RELEASE/EVOLUTION_ACCEPTED` 等不同層的詞，卻沒有封閉枚舉、reason code、責任人與真值表。`MISSING` 必須進帳本。

3. **PAVE 只能宣稱「授權／證據／記帳／演化治理子系統」，不能宣稱完整 Agent OS kernel。** 23 的 12 項 kernel 功能分母下，PAVE 深覆蓋約 4.5–5／12，缺排程、記憶／context paging、IPC、隔離、typed syscall；hook 的 fail-open 邊界使 Anderson complete-mediation 第一條不成立。23 的 89 分是「子系統定位」分，若宣稱完整 kernel 則降到 62；而且這是純設計分，不是實作評分。

4. **可證偽門檻嚴重缺「分母／判定者／樣本下限」，且 16–26 的樂觀管線與 39/40 的預算現實有明顯落差。** 16 有「碰觸 ≤2、誤擋 ≤5%、假完成 0、繞過穿透 0」等口號，但多數沒有分母與統計下限；17/25 反證要求先計數，39/40 才補上月 ≥40、月抽樣 min(全部,20)、同型 ≥20 等。39/40 並給常駐總上限 ≤4、第一期 3、PAVE 0，與 26 提 OPA sidecar、MXC、ledgerchain、Inspect 等周邊的常駐面張力未解。

5. **治理稅與聯邦缺口不是邊角風險，而是能否落地的中央風險。** 16–26 沒有任何實測 PAVE overhead；17/25 引用的反證倍率可達 +30–100% 保守估計，外部案例有 episode ×5.6、reviewer +89%、核准 959 件／14 天等；而聯邦層在 24 被判定「機制核已提取、拓撲／成員層未導入」，22 §7 才補紙面介面，25C 仍指出 DC01–DC06 不可執行、receiver 雙門在斷線下死結、CR-V02 單人 root 與 DC01 衝突且 HOLD。全部「已證明 0」，不可把設計分讀成已落地。

---

## 1. 每檔覆蓋表（40/40，依檔名排序）

路徑均相對於研究包根；`實讀=全` 表示 C2 已讀完整檔，不是只讀主檔或摘要。

| # | 相對路徑 | bytes | 實讀 | 核心 |
|---:|---|---:|---|---|
| 1 | `16_價值協議管線CKRS\CKRS_價值協議管線_原始意圖_政策包_Cedar_AES帳本_回流校準_2026-12-28.md` | 32,058 | 全 | 五段價值協議原形：意圖卡→價值協議實例→Cedar＋通行證→兩 PEP＋AES 帳本→回流校準；設計 86／落地 80／已證明 0。 |
| 2 | `16_...\附錄_研究lane\附錄_laneA_政策包Cedar.md` | 15,873 | 全 | Cedar 只作攔截器；無浮點／聚合／狀態；OPA 只作內容／影子；靜默忽略錯誤、簽名、PEP 差分測試反證。 |
| 3 | `16_...\附錄_研究lane\附錄_laneB_價值協商機制設計.md` | 15,649 | 全 | NBS／Pareto／VCG／Gale–Shapley 為數學碎片；LLM 自由協商不可靠；提出 VALUE_NEGOTIATION_ENVELOPE 欄位。 |
| 4 | `16_...\附錄_研究lane\附錄_laneC_意圖編譯契約通行證.md` | 10,380 | 全 | LLM 只作 untrusted parser；typed schema；Biscuit／leastward 試跑，AAT 欄位形自寫；Grant 六維衰減。 |
| 5 | `16_...\附錄_研究lane\附錄_laneD_回流校準帳本.md` | 15,478 | 全 | value_decision／outcome 回流、三路訊號分帳、DBOS 優先、OTel 投影、judge 校準、bandit 降級、地形只作候選。 |
| 6 | `17_價值協議管線反對立場\CKRS_反對立場_價值協議管線反向鑑定_2026-12-28.md` | 14,532 | 全 | 反對原形，改「字典序＋滿意門檻、決策記錄、CEL／原生 hook、SQLite、fixture＋Beta」；原形 78／62、修訂 84／84。 |
| 7 | `17_...\附錄_研究lane\附錄_laneA_必要性攻擊.md` | 11,551 | 全 | 等預算單代理打平／打贏團隊；核准摩擦 959 件／14 天；AGENTS.md +20%；先 A0 量測再逐段開啟。 |
| 8 | `17_...\附錄_研究lane\附錄_laneB_選型攻擊.md` | 11,491 | 全 | Cedar Python 綁定落後且 diagnostics 被吃；CEL 第一、OPA 第二、Cedar 第三；leastward、minisign、原生 hook。 |
| 9 | `17_...\附錄_研究lane\附錄_laneC_價值數學攻擊.md` | 13,150 | 全 | 權重／NBS／VCG／密封提交是「精確劇場」；提出字典序＋滿意門檻＋真價格預算佇列。 |
| 10 | `17_...\附錄_研究lane\附錄_laneD_校準落地攻擊.md` | 9,782 | 全 | 同型 30 件湊不齊、holdout 無檢定力、A0/A2 需約 70／臂、P0 未結案、耐久引擎過重；提 fixture＋Beta＋SQLite。 |
| 11 | `18_價值協議管線正反整合\CKRS_價值協議管線正反整合_可行性收斂與選型定版_2026-12-28.md` | 10,110 | 全 | 原形不可行、收斂形可行；決策記錄、CEL 第一／OPA 第二／Cedar 第三、leastward 0.10.1、fixture＋Beta；84／84／0。 |
| 12 | `19_三源礦掘管線升級\CKRS_三源礦掘_SUNF_道德經字典_HQMCF_管線升級與範式突破口_2026-12-28.md` | 10,971 | 全 | 三源礦掘六升級：共同可行見證、聯合可行性、成本地形／ΔSynergy、資源帳三 reserve、缺陷向量、資訊損失；88／86／0。 |
| 13 | `19_...\附錄_研究lane\附錄_laneA_SUNF礦掘.md` | 8,738 | 全 | SUNF 共同可行集合、兩兩相容≠聯合可行、三尺度閉環、Semantic Topology JIT、FGCC×BGCC、無為干預率；原件多為定義無實作。 |
| 14 | `19_...\附錄_研究lane\附錄_laneB_道德經字典礦掘.md` | 9,125 | 全 | 上德＝成本地形塑形、勢＝ΔSynergy 對基線、和＝共同可行 witness、NO_DEAL 合法、三 reserve、負回饋穩定性、fallback graph；V5.5 未逐行讀。 |
| 15 | `19_...\附錄_研究lane\附錄_laneC_HQMCF礦掘.md` | 10,361 | 全 | signed margins／joint witness、binding digest、ERC 四態、資源帳 reserve_step、缺陷向量嚴格下降、八態處置／資訊損失；量子場等僅 H-profile。 |
| 16 | `20_價值協議管線四報告整合設計規劃\CKRS_價值協議管線四報告整合_範式落地接軌命名標準化設計規劃_2026-12-28.md` | 11,884 | 全 | 四報告整合：五個範式位移、PAVE 五段定版、術語表、標準化規則、殘餘風險；88／86／0。 |
| 17 | `21_PAVE重新命名與接軌鑑定\CKRS_PAVE重新命名_外界共識錨定與近三週熱門輪子接軌鑑定_2026-12-28.md` | 9,184 | 全 | 定名 PAVE（Paved-path Authorization with Verifiable Evidence）＋副題 MFAP；選型保留 CEL、leastward、hook、minisign；補社群標準形；89／87／0。 |
| 18 | `21_...\附錄_研究lane\附錄_laneA_命名碰撞查核.md` | 7,853 | 全 | PAVE／MFAP／MFW 命名碰撞測試；候選 PAVE 曾寫成 Policy Admission with Verifiable Evidence；MFW 留作工件名。 |
| 19 | `21_...\附錄_研究lane\附錄_laneB_政策通行證熱門輪子.md` | 10,236 | 全 | CEL Skills、官方 cel-expr-python、OPA 1.23.3、Cedar 次選、leastward 0.10.1、原生 hook、minisign 2.0.1 的熱度與風險。 |
| 20 | `21_...\附錄_研究lane\附錄_laneC_評估帳本熱門輪子.md` | 7,393 | 全 | Promptfoo／DeepEval／Inspect AI 只借形；hash chain＋checkpoint；MADR；CP-SAT 9.15.6755 取代 HiGHS 預留位；quota 三 reserve 自建。 |
| 21 | `21_...\附錄_研究lane\附錄_laneD_社群共識術語.md` | 10,578 | 全 | SDD、policy enforcement vs guardrail、capability attenuation／least agency、EDD、golden path、proof-carrying、HITL；value protocol 無業界共識。 |
| 22 | `22_PAVE正式規格\PAVE_正式規格_SWNF-GENIE預設技術_術語對映與系統銜接_2026-12-28.md` | 16,378 | 全 | PAVE-SPEC/1：Owner 已接受更名與選型更新；五段定版、術語、GENIE／FABRIC／SUNF／字典／HQMCF／AES 銜接、§7 K0/K1/K2＋聯邦介面增補；89／87／0。 |
| 23 | `23_PAVE_Kernel定位鑑定\CKRS_PAVE是否AgentOS-Kernel解法_主流與熱門套件純設計面對照鑑定_2026-12-28.md` | 6,562 | 全 | 裁決 PAVE 是授權／證據子系統，不是完整 kernel；12 項功能深覆蓋約 4.5–5，缺排程／記憶／IPC／隔離；子系統 89、宣稱完整 kernel 則 62。 |
| 24 | `23_...\附錄_研究lane\附錄_laneA_主流Kernel分類.md` | 8,059 | 全 | Agent OS kernel 六種指涉無共識；AIOS 全類比、AgentsOS 裸機、AaOS reference monitor、MemGPT 記憶、平台廠商；authorization 只是一類。 |
| 25 | `23_...\附錄_研究lane\附錄_laneB_熱門Kernel套件.md` | 9,731 | 全 | AaOS／AgentsOS／vHarness／seL4／AIOS／WASM／MXC 等；PAVE 的差異在治理語意與演化判決，不在中介完整性或排程。 |
| 26 | `23_...\附錄_研究lane\附錄_laneC_Kernel理論對照.md` | 11,529 | 全 | 用 kernel 功能分母逐項對照：PAVE 強授權／准入／記帳／審計／演化，弱部分中介，缺 microkernel 定義核心；complete mediation 未成立。 |
| 27 | `24_PAVE聯邦治理提取查證\CKRS_PAVE提取VNMCE聯邦Kernel價值協議治理_逐項對映與缺口_2026-12-28.md` | 5,512 | 全 | 裁決「機制核已提取，聯邦拓撲層未導入」；列出 22 未提取的 DC01–06、receiver 雙門、三治理責任、三不等式、互惠條件等，提議增補聯邦介面節。 |
| 28 | `24_...\附錄_研究lane\附錄_laneA_聯邦治理原件盤點.md` | 9,724 | 全 | 盤點藍圖／SUNF／CRE：Kernel Federation、DC01–06、F_joint、receiver admission、lease/fencing、三責任、尺度三不等式；w_i 權重殘留與價值不可比有張力。 |
| 29 | `24_...\附錄_研究lane\附錄_laneB_PAVE對映盤點.md` | 10,331 | 全 | 逐項判「已提取／部分提取／未提取」；最大缺口是多 Kernel 拓撲與成員治理；Φ 地形屬主動不提取。 |
| 30 | `24_...\附錄_研究lane\附錄_laneC_K012定義礦掘.md` | 8,651 | 全 | K0 憲法根 12 不變量、Owner 唯一 root、CR-V02 HOLD；K1 13 類確定性判定器、no LLM authority；K2 定義最薄；VAGF/QSRF 原件不在 source。 |
| 31 | `24_...\附錄_研究lane\附錄_laneD_K012記憶佐證.md` | 6,021 | 全 | 記憶檔佐證 K0/K1/K2 已在 rc1 礦掘紀錄；CR-V02 為單 Owner vs 雙人核定未決；12 不變量／13 類逐字仍待回讀原件。 |
| 32 | `25_PAVE反對立場鑑定\CKRS_反對立場_PAVE反向鑑定與收斂選型_2026-12-28.md` | 6,342 | 全 | PAVE 語意核存活、四件外衣死亡：OPA 主選、AaOS 形中介、biscuit-python、SQLite 錨定；裁剪段 5、健康帳、三尺度、聯邦；原形 84／76、收斂 87／86。 |
| 33 | `25_...\附錄_研究lane\附錄_laneA_必要性攻擊.md` | 7,236 | 全 | 等預算單代理最優、原生 harness 吃掉段 3–4 大半、治理稅與核准疲勞、paved road 變 golden cage、聯邦為不存在成員預建。 |
| 34 | `25_...\附錄_研究lane\附錄_laneB_選型攻擊.md` | 11,111 | 全 | hook 預設 fail-open 與 guard 自身注入；CEL Python 無 type-check／conformance 半套；leastward pre-1.0；hash chain 非 tamper-proof；建議 AaOS／OPA／biscuit／RFC3161。 |
| 35 | `25_...\附錄_研究lane\附錄_laneC_命名理論攻擊.md` | 11,521 | 全 | paved road ≠ authorization；verifiable 最弱；MFW 是 CSP 換皮且丟檢索鍵；capability 採用失敗史；K0/K1/K2 無硬體強制；DC01–06 不可執行、receiver 雙門死結、CR-V02 單根證偽 DC01。 |
| 36 | `25_...\附錄_研究lane\附錄_laneD_落地攻擊.md` | 8,351 | 全 | fixture 倖存者偏差、ΔSynergy 無檢定力、缺陷向量嚴格下降＝Pareto 僵局、Beta 後驗 prior 主導、健康帳 Goodhart、checkpoint 鑰匙運維、聯邦對象不存在。 |
| 37 | `26_PAVE拼接接線IOEL-CAME-SPFR\CKRS_PAVE收斂形拼接接線_IOEL三層_CAME_SPFR_2026-12-28.md` | 5,798 | 全 | PAVE 掛層間派工邊；L1 意圖卡、Hermes Kanban、L2 omp、OPA sidecar＋biscuit、L3 Codex sandbox/MXC、ledgerchain 形帳本；列 C1–C6 衝突，建議全域 OPA；87／86／0。 |
| 38 | `26_...\附錄_研究lane\附錄_laneA_IOEL接點.md` | 9,366 | 全 | Orca／Hermes／Codex／OMP 原生能力盤點；Orca worktree 非安全邊界、Hermes profiles 非安全邊界、Codex sandbox 才是 OS 執法、omp 預設 yolo；三層對映與未實測清單。 |
| 39 | `26_...\附錄_研究lane\附錄_laneB_CAME-SPFR介面.md` | 10,920 | 全 | CAME 讀走 lease、寫走完整 PAVE；manifest digest 作 observation 輸入；single receipt ledger；SPFR 名牌不持 lease、Observatory 投影、核准卡四類；C1–C6 衝突與膠水四件。 |
| 40 | `26_...\附錄_研究lane\附錄_laneC_外部部件力學.md` | 8,762 | 全 | 單人 Windows 視角：OPA sidecar、biscuit-python、AaOS（Linux only，借形）、MXC、srt Windows alpha、ledgerchain 形、Inspect AI 預留；每件失效模式與 fallback。 |

---

## 2. PAVE 的意圖、需求、功能、定位與目標

### 2.1 原始意圖（Owner 價值來源，不是作者設計）

16 §2.1 記錄的原話鏈，構成 PAVE 不能被技術選型抹掉的意圖：

- 2026-08：「A2A 價值治理協議……一部憲法般的協議……不是死板條文，而是動態函數，以語意愛為最高上位治理核心，語意愛＝必須達成共贏飛輪……不須投票，看哪種方式達成最大共贏飛輪。」
- 2026-12-26：零裁決是 AES 存在理由；Owner 只給意圖，內部決策由政策／證據門／預設自動解決；把裁決推回 Owner 是設計缺陷。
- 2026-12-27：AES 一句指令自主自實作、自研究、自修復、自驗收、自交付；完整全量落地；「德」是勢場不是閘門，價值只選路不判定。
- 2026-12-28：FABRIC 是 SWNF／SWOF 的 F，即全域控制面；價值協議層就是 kernel／治理／制度面，不是制度之外的動力面；織單位是 component／profile 不是 agent；橫切四件為治理最小面。

這些原意有兩個核心張力，後續文件一直在解：

1. **要動態價值／共贏，但不能把價值變成新的閘門或中央 reward。** 16 的「共贏函數求解」偏向最佳化；19 的三源礦掘把共贏拉回「共同可行見證」；20 正式改成 constraint satisfaction + certificate checking；22 明確廢棄共贏分數／價值地形／value gate；39/40 進一步把 PAVE 常駐預算設為 0、把德翻成成本地形塑形。
2. **要零裁決與無人值守，但 Owner 不可被假完成與不可逆風險繞過。** 16 提每票碰觸 ≤2；17/25 用 959 件／14 天與 93% 核准率反證「每段都問」會增殖；39/40 改為全口徑月度 ≤20、制度 ≤6、每票 ≤2，並把升級例外限五類。這是意圖從「少問」往「有預算地少問」演化。

### 2.2 設計意圖的六個版本層

| 層 | 文件 | 設計意圖 | 對 PAVE 的歷史作用 |
|---|---|---|---|
| L0 原形 | 16 | 先凍結價值協議實例，再編譯 Cedar、通行證、兩 PEP、AES 帳本、回流校準；權重／NBS／VCG 等進入價值計算 | 提出問題與完整五段；但把不存在的外部定價與偏好當成可運算輸入 |
| L1 反對修訂 | 17 | 拆掉權重劇場：決策記錄＋字典序＋滿意門檻；CEL＋原生 hook；fixture＋Beta；單人先 A0 | 把「必要性」與「可落地」拉回中心；將不可辨識權重與小樣本校準判死 |
| L2 收斂 | 18 | 原形不可行、修訂形可行；保留薄核，換器官；量測門與 A0 先行 | 確立「硬憲法→決策凍結→帳本判定」不可退讓 |
| L3 礦掘升級 | 19–20 | 共贏改成共同可行見證；六路交集、四 margin、三 reserve、缺陷向量、資訊損失帳、成本地形／ΔSynergy、健康帳 | 把外部最佳化範式換成可行性證書＋對帳＋演化單調性；也把問題從「演算法」推向「治理制度」 |
| L4 PAVE 正式化與邊界 | 21–24 | 命名 PAVE；正式規格；kernel 子系統定位；聯邦機制盤點／介面增補 | 將 PAVE 錨進產品／工程共識詞；限制其不能冒充完整 kernel；暴露聯邦拓撲未導入 |
| L5 再反對與拼接 | 25–26 | 反對 PAVE 外衣：OPA、程序中介、biscuit、裁剪段 5；PAVE 掛派工邊與 CAME/SPFR 接線 | 把「單機單人薄核」與「真多方才擴張」寫成另一版；但與 39/40 再衝突 |
| L6 後期交叉核對（非 16–26 覆蓋） | 39–40 | PAVE 常駐 0；表格＋CEL 唯一執法；OPA 延後、Cedar 砍；見證先 checklist、求解器延後、Φ 降查表；校準延後；聯邦 JIT 紙面 | 40 自述 25–27 的 OPA-primary 是中間口徑；目前所見最新整合。**待 Owner 整表接受，研究 only。** |

**小結**：從 16 到 26，方向不是「逐步證明 PAVE」，而是「逐步拆掉 PAVE 內不可證偽的價值最佳化與重型企業棧，留下決策記錄、硬約束、證據、帳本與可回滾的演化治理」。39/40 再把 PAVE 壓成 0 常駐的制度面，這個方向和 19 的「共贏＝見證」一致，但與 22 的 PAVE-SPEC/1 技術堆疊不一致。

### 2.3 痛點 → 需求 → 設計回應 → 可證偽缺口

| 痛點（16 §2.2 等） | 需求 | 設計回應 | 尚缺／反證 |
|---|---|---|---|
| 裁決被推回 Owner：權重、取捨、拓撲逐件問 | 零裁決預設；只在真正例外升級 | 意圖卡、決策記錄、預設表、政策／CEL、四類或五類升級例外；39/40 更限月度碰觸預算 | 16–26 無碰觸分母／抽樣設計；17/25 指核准增殖；39/40 才給月度 ≤20／制度 ≤6；40 增第五類例外仍有版本差 |
| 假完成：存在即驗收、半套未接線 | 完成只認帳本證據；施工者不得自判 | 效應帳三態、AES 帳本、checker≠proposer、TASK_DONE≠ERC≠RELEASE≠EVOLUTION | 四態的完整真值表、ERC 計算式、抽樣判定者未在 22 完整落地；25D 指 fixture／健康帳可 Goodhart，故監測本身也失效 |
| 協議結果無凍結、運行期邊跑邊改口 | 任務前凍結、版本化、可稽核 | DECISION_RECORD / freeze_receipt / digest 互綁；決策/CEL/通行證/收據 digest | 「凍結」後 manifest 變更使見證 stale；26B 用 manifest hash 補新鮮度，但撤銷、跨成員 snapshot、TTL 未統一 |
| 底線被協商吃掉、總效益犧牲單方 | 底線是不可協商、不可校準的硬約束 | reservation/hard_constraints；floor 永不校準；NO_DEAL 合法 | 16 的 floor 與 disagreement_point 是制度面編的；17/25 指無真對手時是劇場；25C 指無 opponent 時淨化視圖是假防護；真正的多方 floor 由誰定義 MISSING |
| 外部性無人記帳 | 所有外溢可對帳 | 16 外部性清單→19/20 資源帳 debit/credit/reserve/capacity；未入帳即外部性 | 16–18 沒有定價表；19 只有 HCMCF 整數帳形，P/I/Q/E/W/U/O 字典未定；25C 指無支付／無對手；外部性實現值量測法 MISSING；39/40 改帳目完備性為方向 |
| 權重拍腦袋、永不校準 | 決策可重播、偏好可更新 | 16 權重校準；17 判不可辨識後刪；18 fixture＋Beta；19 缺陷向量；39/40 校準延後、只量四數 | 30 件門檻 vs 單人異質任務；70/臂統計；Beta prior 敏感；strict defect descent 可造成 Pareto 凍結；最後 39/40 沒有給出「權重或預設更新」的新完整規則 |
| 價值函數被做成閘門（下德） | 德是勢場，只選路不判定 | 16/17 都拒絕 value gate；19 勝任成本地形塑形；22 用 PAVE／golden path；39/40 讓 gate 只守邊界 | 39/40 的「gate 觸發率趨零」可被放寬 gate／改名 notify 刷；25D 要 counter-measure（漏放／推翻／Owner 修正率），40 未把它完整變門檻 |
| 地形宣稱冒充權威（Φ 可計算） | 不得把不可測量當判決 | 16 地形候選輸入；17/18 移出決策記錄；19 ΔSynergy 差值守勢；22 廢棄價值地形；39/40 Φ 降靜態查表 | ΔSynergy 本身仍無檢定力；25D 說 McNemar 是擲骰；39/40 只保留 12 組存在證明，不作效應宣稱；「Φ 靜態查表」內容與權威邊界 MISSING |

### 2.4 功能、定位、目標與宣稱上限

**功能（22 §二、23、40 綜整）**

1. **意圖編譯**：把 Owner 原話轉成 `INTENT_CARD/1`（薄形），保留原文、價值提示、前置條件、八態處置、資訊損失帳；LLM 只作不可信 parser，確定性信封補欄。
2. **決策證書**：`DECISION_RECORD/1`；六路交集（能力∩權限∩資源∩價值∩風險∩狀態／邊界／效應）共同可行見證，四 margin（goal／observation／continuity／budget）非負；可行集內字典序＋滿意門檻；候選集、未選原因、缺失條件；NO_DEAL/UNKNOWN 合法終局。
3. **政策與能力通行證**：政策判定（16 Cedar；17–22 CEL 第一；25–26 OPA primary；39/40 表格＋CEL）；Grant 五路交集；衰減 lease（16／18 六維；22／40 文句有三維）；本地簽名；拒載／放大整張拒絕。
4. **中介與帳本**：PEP 攔截（原生 hook→25/26 程序級中介／Codex sandbox／MXC）；效應帳三態；資源帳三 reserve；append-only 收據帳、hash chain、checkpoint；完成四態、checker≠proposer。
5. **回流與演化**：16 校準權重；17/18 fixture 配對＋Beta；19 常見缺陷向量嚴格下降、三尺度升格、健康帳；25 改煙霧觀察；39/40 校準延後、只量 CAR／裝載費／處置分鐘／撞牆。
6. **聯邦介面**：22 §7 增補 K0/K1/K2 對映、DC01–06、receiver 雙門、跨 kernel 見證互認、帳本對帳、三治理責任、三不等式；但 40 明定聯邦 JIT 紙面、觸發才啟用。

**定位**

- `22`：PAVE 是 SWNF GENIE 背後的**預設具體可落地技術名稱**；GENIE 是產品與體驗層，PAVE 是其授權／證據／帳本／演化判決工程管線；凡 GENIE 涉及誰可做什麼、憑什麼、完成誰判、演化誰准，預設走 PAVE，不另設平行機制。
- `22` 對 FABRIC：PAVE 是 FABRIC 的授權與證據實作面；簽約＝DECISION_RECORD、通行＝capability lease、記帳＝收據帳、派工＝聯合可行性、入籍＝單位註冊表。
- `22` §7：PAVE 是 K0 實作面＋K1 判定層形狀，不住 K2；GENIE 產品層／GENIE ARTIFICIAL 住 K2。
- `23` 的強限定：**PAVE 是 agent OS kernel 的授權＋證據＋記帳＋演化子系統／reference-monitor core，不是完整 kernel。** 缺 scheduling、memory/context paging、IPC、isolation/sandbox、typed syscall、device drivers；complete mediation 未成立。子系統宣稱 89，完整 kernel 宣稱 62。
- `40` line 70 又寫「價值協議層就是 kernel／治理／制度面本身，PAVE 是其正式化」，與 `23` 的「不是完整 kernel」存在語意張力；若要維持 23 的宣稱上限，須把此處「kernel 面」限定為**治理／制度面（K0/K1 governance face）**，不能讀成 OS kernel。

**目標與成功定義**

- 16：每票 Owner 碰觸 ≤2；協議一次編譯成功；誤擋 ≤5%；違憲全擋；底線洩漏 0；權限放大整張拒絕；繞過穿透 0 才 enforce；預測 outcome 誤差逐季收斂；A0 vs A2 量測證明協調稅值得；未量測前設計分與已證明分分開。
- 19/20：共贏從「算出的分數」改成「證明出的共同可行」；外部性從「定價表」改成「未入帳項」；勢從「地形函數」改成「題集配對差值」；治理成功從「擋下多少」改成「成本地形塑形、gate 觸發率趨零」。
- 22：廢棄名不得復活：價值協議管線、VALUE_NEGOTIATION_ENVELOPE、MUTUAL_GAIN_CONSTITUTION、共贏分數、value gate、價值地形／梯度選路；正式名 PAVE、副題 MFAP、核心工件 MFW；特製化註字保留「價值協議傳承」。
- 39/40 的後期口徑：五件是一套系統的五面；PAVE 常駐 0、合計常駐 ≤4、第一期 3；量測只量四數；全部是設計／鑑定分，**已證明 0**；P0 未結案前只可 shadow ledger＋標籤，不能宣稱正式帳本完成權威。

### 2.5 意圖卡、見證、型別化拒絕、四態、lease、放鬆階梯、policy engine 選型的演進

#### A. 意圖卡（INTENT_CARD/1）

| 階段 | 內容 | 評註 |
|---|---|---|
| 16 | JSON Schema 2020-12：intent_binding_id、原文 hash、目標、範圍、驗收定義、預算上限、升級條件、價值提示逐字、assumption lock；LLM 解析、確定性信封補欄 | 完整欄位概念；但未附實際 schema 檔 |
| 17 | 反對「第二次收稅」；只保留原文 hash＋預算＋驗收定義薄卡；價值提示不轉權重 | 刪編譯膨脹；但 18 後仍保留意圖卡薄形 |
| 18 | 目標／範圍／驗收／預算／升級／價值提示逐字；LLM 解析＋確定性補欄；驗收格式門＋回讀門＋編譯稅計數 | 價值提示只作約束原文，確定不抽權重 |
| 19 | 加入前置條件欄（FGCC×BGCC 逆向推導）、八態處置表、lost-information list、分母公開 | 意圖保真從口號變成可稽核欄位；但八態／資訊損失只列概念，沒有 JSON 定義 |
| 20/22 | `INTENT_CARD/1`（spec）；納入 PAVE 段 1；原文入 CAME 封存、intent_binding_id 三方同鍵 | 22 正式名；附錄缺 schema 全文 |
| 25/26 | 25A 主張薄卡；26 以 Kanban task＋附件承載；manifest digest 綁 observation | 意圖卡不再是單一文件，而是派工邊附件；尚未實測 |
| 39/40 | PAVE 擁有「意圖卡 schema」；但仍為紙面，PAVE 0 常駐 | 目前口徑：紙面所有、掛派工邊；實際 schema 缺 |

**判定**：現行概念是 `INTENT_CARD/1` 薄形＋原文逐字＋價值提示不轉數字＋處置／資訊損失欄。`MISSING`：JSON Schema 檔本體、八態封閉枚舉、lost-info 的度量分母、與 Kanban/CAME 附件的欄位級映射。

#### B. 共同可行見證（MFW）與決定記錄（DECISION_RECORD/1）

| 階段 | 見證／決策內容 | 狀態 |
|---|---|---|
| 16 | 無「witness」；核心是 `VALUE_NEGOTIATION_ENVELOPE/1`：weights、disagreement_point、reservation_floor、externalities、mechanism、NBS／VCG、freeze_receipt | 歷史；權重／機制被 17 判死 |
| 17 | 改名 `DECISION_RECORD/1`；硬約束→字典序→滿意門檻；候選＋未選原因；externalities 改未定價清單；刪 terrain/weights/mechanism | 收斂第一步；尚未有 witness |
| 18 | 正式收斂形；決策記錄取代價值協議；硬憲法過濾→字典序→滿意門檻；A0 先行 | 收斂定版；見證概念尚未入主體 |
| 19 | 三源礦掘加入共同可行見證：六路交集；同一候選同一 digest；signed margins（goal/observation/continuity/budget）全非負；NO_DEAL 合法；不同候選 PASS 不成立；空集 BLOCKED＋缺失條件 | 核心範式轉向：共贏＝存在性見證，不是最佳化分數 |
| 20 | MFW 正式命名；見證→字典序→滿意門檻；候選＋未選原因＋缺失條件；NO_DEAL/UNKNOWN 分開 | 與 19 一致；標準化 |
| 22 | `DECISION_RECORD/1`；MFW；四 margin；NO_DEAL/UNKNOWN；schema 留真多方擴充位 | 正式規格層；但無 margin 計算式與數值門檻 |
| 25 | 語意核存活；OPA＋biscuit；段 5 質疑；收斂形仍保留見證先行＋衰減 lease | 見證不被反掉，但實作變更 |
| 26 | 決策記錄掛 omp/scenario 派工邊；observation margin 取 CAME manifest digest；manifest 變更使見證 stale；CAME `Eligible` 對映 margin | 補新鮮度（TOCTOU）的一個機制；仍未完整 |
| 39/40 | PAVE 見證：求解器延後、先 checklist；Φ 降靜態查表；NO_DEAL 走放鬆階梯 | 與 19「witness 是可驗證證明」有語氣落差：checklist 是否足以構成「見證」需再定義 |

**判定**：現行概念鏈是「MFW 先行 → 字典序 → 滿意門檻 → 凍結」；不是權重求和。`MISSING`：六路各自的資料來源和責任人；四 margin 的公式、scale、容差與「observation margin」的 manifest 綁定演算法；witness schema／digest canonicalization；checklist 與 witness 的等價關係；不同候選混拼的機器檢查。

#### C. 型別化拒絕（typed rejection）與終局分類

**字面事實**：在 16–26 中沒有出現「型別化拒絕」這個固定詞；39/40 才把它列為 PAVE 擁有的語意（39：PAVE 擁有意圖卡、見證與型別化拒絕……；40 §九 line 194：判定→型別化拒絕語意＋evidence 累積）。因此不能說 16–26 已定義 typed refusal；只能重構其分散形態：

| 類型（文獻散見） | 出處 | 語意層 | 缺口 |
|---|---|---|---|
| `abstain`（歧義／不可行） | 16 | 意圖編譯不可判定，不猜、不改寫 | 與 schema-invalid／policy-deny 如何區分？誰可覆核？ |
| schema invalid／load refused | 16/18 | 編譯／簽名／載入失敗＝拒絕 | 無 error code 枚舉、無計數分母 |
| `deny`／fail-closed／timeout deny | 16/17/25/26 | 政策或中介拒絕 | 與 `NO_DEAL` 混用風險；無統一 reason code |
| `NO_DEAL` | 19/20/22/24/26/39/40 | 合法終局，表示無共同可行／無共同同意 | 需與「錯誤」分開；25C 指 receiver 雙門在斷網下可全域停工 |
| `UNKNOWN` | 19/20/22/26 | 資料不足／結果不明，不宣稱通過 | 22 只在 witness 終局提；與 effect unknown 的 `UNKNOWN_EFFECT` 未合併定義 |
| `BLOCKED` | 19/20 | 空可行集，附缺失條件／替代路徑 | 與 NO_DEAL 的先後／差別未逐字定版 |
| `FAIL/MISSING/UNKNOWN/PASS`（四值合取） | 19C HQMCF | ERC 合取：空集拒絕、任一非 PASS 則非 PASS | 只在 HQMCF 附錄；無與 PAVE 四態的映射 |
| `TASK_DONE`／`ERC`／`RELEASE`／`EVOLUTION_ACCEPTED` | 19C/20/22 | 完成四態分離 | 不等於拒絕類型；但常被誤讀為同一套四態 |
| `Eligible`／`Authorized`／`Accepted` | 26B CAME | 記憶准入三判定 | 與 MFW margin／政策／收據的邊界要對映；26B 自列 C3 |
| `approved/denied/timeout_denied` | 26B | 核准卡結果 | 無在 22 schema 中定義 |
| `UNCALIBRATED` | 16/17 | judge 未校準不得進校準集 | 17 刪權重校準後用途縮小 |

**C2 判定**：若帳本要寫「型別化拒絕」，必須先有封閉枚舉、層級（意圖／可行性／政策／lease／中介／完成／演化）、每類的 reason code、可否重試、是否升級 Owner、誰判定、是否進分母。目前 16–26 **全部 MISSING**；39/40 只有一句原則和 NO_DEAL 序列。不得把「有 deny 字樣」當「已型別化」。

#### D. 四態（完成／證據）

- **主要四態**（19C §4.3、20、22）：`TASK_DONE ≠ ERC ≠ RELEASE ≠ EVOLUTION_ACCEPTED`。
  - `TASK_DONE`：工作者宣稱／任務表面完成，只是門鈴或事件來源。
  - `ERC`：證據合格／完成認證，必須由獨立 checker、四值合取與事前凍結的 subset 判定；HQMCF 19C 的 `ERC_FULL = Q8 ∧ Γ ∧ W ∧ O ∧ P`、`ERC_TASK` 事前凍結且事後不得刪 gate，`checker ≠ proposer`。
  - `RELEASE`：可發布／正式生效；不得由 TASK_DONE 或 worker_done 直接推得。
  - `EVOLUTION_ACCEPTED`：可進入演化／升格；需三尺度升格與題集／缺陷判決。
- **重要不可混淆的另一套四值**（19C）：證據合取的 `FAIL / MISSING / UNKNOWN / PASS`；任一非 PASS 即非 PASS、空集拒絕、O 與 W 同 lineage 降 MISSING。這是「閘門內的邏輯」，不是完成四態。
- **Witness 終局三態**（19B/20）：`DEAL / NO_DEAL / UNKNOWN`（或 `BLOCKED`）；NO_DEAL 是合法終局，UNKNOWN 是資料不足，不應互相替代。
- **CAME 准入三判定**（26B）：`Eligible ≠ Authorized ≠ Accepted`，Accepted 必須等收據落帳後原子才 ACTIVE。

**缺口**：四態的正式 schema、狀態轉移圖、誰有權把 ERC 升到 RELEASE、誰可簽 EVOLUTION_ACCEPTED、每態所需證據與失效條件，16–26 均未完整列出；22 只給一句不等式，不能用來施工。25D 亦指健康帳／題集可被 gaming，因此四態的自動判定仍缺獨立性證明。

#### E. capability lease（衰減通行證）

| 階段 | 選型／形狀 | 主要內容 | 問題 |
|---|---|---|---|
| 16 | Biscuit／leastward 試跑；正式 AAT 欄位形自寫薄驗證器 | 六維：tool／argument／resource／budget／time／depth；逐維 subsumption；放大整張拒絕；短命 expiry＋帳本撤銷 | Cedar 外掛；自寫驗證器、簽名、Grant 五路交集全自建；budget 維無標準 |
| 17 | leastward 0.10.1 現成；AAT 自寫取消 | 參數化 MCP 授權＋衰減；Windows wheel | leastward pre-1.0、profile minor 可 breaking、stars 少；hook fail-open |
| 18/21/22 | leastward 0.10.1 釘版；fallback biscuit-python；minisign 2.0.1；CP-SAT 預留 | Grant 五路交集；paved-path；CAME/SPFR 名牌不持權 | 22 術語表寫「三維衰減」，與 16/18 的六維不一致；仍與 Cedar 來源衝突 |
| 25 | 改 biscuit-python 直用；leastward 降參考 | 理由：Eclipse Biscuit 規格＋多實作；leastward 太年輕；執行基底換 AaOS 形程序中介 | biscuit-python 0.5.0rc1 仍 pre-1.0；bearer credential、log 全文洩漏、撤銷弱 |
| 26 | OPA sidecar＋biscuit-python library；MXC／Codex sandbox 執法 | lease 綁總管／工作殼，不綁 SPFR 名牌；custom persona 例外可持 lease | OPA/CAME/SPFR Cedar 衝突 C1；biscuit 撤銷靠短 TTL＋revocation id |
| 39/40（交叉） | 砍 biscuit／Cedar；PAVE 常駐 0；仍保留 lease 形狀；40 文句「三維衰減」 | 制度擁有 lease 形狀，但不養 biscuit／sidecar；OPA 延後 | 實作載體與維度（六維 vs 三維）未解；無 lockfile／grant 工具；Owner 接受狀態待整表 |

**判定**：現行語意是「capability lease、Grant 交集只在 PAVE 一處、名牌只存 lease digest、衰減、短命、不可放大」；實作選型已被 39/40 切斷，**implementation MISSING**。若帳本要寫「六維衰減」，必須先解三維 vs 六維衝突；若寫「biscuit」，必須標其已被 40 砍掉，除非 Owner 反向裁決。

#### F. 放鬆階梯（relaxation ladder）

**字面事實**：16–26 沒有「放鬆階梯」這個成文名詞；39/40 才明定。16–26 中可辨識的近似機制只有：

- 16：超限夾擠到天花板、死結退 disagreement_point、政策未涵蓋拒絕＋週報、PDP fail-closed（沒有多級放寬）。
- 17：fallback graph／降級策略、替代路徑、hysteresis、最低成本安全退路（19B 把它工程化）。
- 18：fail-open 邊界清單、A0 簡化形先行、逐段題集勝出才開啟（是擴張門，不是放寬階梯）。
- 25：裁剪七件、健康帳降觀察、三尺度壓二尺度、以事故觸發收緊（偏安全側）。
- 26：OPA CLI fallback、biscuit HMAC caveat fallback、Codex sandbox＋ask 清單、MXC／srt fallback（工具降級，不是政策放寬）。

**39/40 才給出的兩條階梯（需標為後期口徑）**：

1. **NO_DEAL 階梯**（39 §四、40 §七）：
   `NO_DEAL → blocked＋門鈴＋候選集呈報 → 依序降單席 → 延離峰 → 縮範圍 → 仍不過才升級 Owner，並附 checklist 哪維不過；不現場議價。`
2. **預授權放寬階梯**（39 §四、40 §七、§十一）：
   - 預算 +≤20% 且月累計 ≤月額 5%：自動（可一鍵回滾）；
   - 範圍只准縮小，擴大永不自動；
   - 品質禁止自動放寬；
   - 時程延離峰自動；超過 48 小時無成品才升級；
   - 誤擋超門且樣本 ≥40：可放寬一級並可回滾；連續兩級才升級；
   - 拓撲降級自動標記；降至無 checker 且屬不可逆類才升級；
   - 階梯內入帳、週報、一鍵回滾；階梯外才走例外並併碰觸帳。

**判定**：若 `GENIE-FINAL` 要把「放鬆階梯」寫入現行規格，唯一有數值的地方是 39/40；16–26 的「放鬆階梯」必須標 `MISSING` 或引用 39/40，不能假裝 16–26 已有。另：40 的升級例外為五類（意圖矛盾／不可逆／預算超限／對外發布花費／只有 Owner 能按的權限門），16 為四類；40 應視為後期新增，需 Owner 確認。

#### G. Policy engine 選型演進（Cedar → CEL／OPA → 表格＋CEL）

1. **16（原形）**：Cedar 4.16.0 為主，理由：PDP 可嵌入、default-deny、forbid-overrides-permit、schema、Lean/SymCC 形式驗證；OPA／Rego 只作內容／情境層或影子；不能放 Cedar 做權重／聚合；cosign 本地簽名；Cedar 無原廠 Python 綁定為後期攻擊點。
2. **17（反對）**：Cedar 綁定 cedarpy 只到 4.12.x，非官方、diagnostics 公開 API 吃錯；CEL 第一（Python 程序內、原生 double／list／macro、Z3 驗證），OPA 第二（bundle 簽名、decision logs、sidecar），Cedar 第三（cedarpy 4.12.3）；minisign 取代 cosign；原生 hook；leastward。
3. **18（正反整合）**：維持 CEL 第一、OPA 第二、Cedar 第三；CEL 試跑二選一（cel-python 0.5.0 vs common-expression-language）；leastward 0.10.1；minisign 2.0.0；HiGHS 僅真價格佇列；SQLite；hook。
4. **20–22（正式化）**：PAVE-SPEC/1 保留 CEL 第一（三方試跑：cel-python 0.5.0／common-expression-language／官方 cel-expr-python 0.1.4）；OPA ≥1.23.3 備選；Cedar 第三 cedarpy 4.12.3；CEL Skills＋Z3 編寫期；minisign 2.0.1；CP-SAT 9.15.6755 預留；Inspect AI 預留；CAME/SPFR 仍各自寫 Cedar（26B C1）。
5. **25（再反對）**：政策引擎改 **OPA 1.23.3 主選**，CEL 降編寫期＋Skills；Cedar 仍第三；執行基底由 hook 改 AaOS 形程序中介；leastward 改 biscuit-python；SQLite 改 ledgerchain／inspeximus 形；健康帳加 counter-measure；自建從六降四。
6. **26（拼接）**：OPA sidecar（127.0.0.1:8181，signed bundle，decision logs）；biscuit-python；MXC 包 Codex；ledgerchain 形 Merkle；Inspect AI 預留。26B 的 C1 指 CAME/SPFR 定版仍寫 Cedar，與 OPA 主選衝突；建議全域改 OPA——**但這是 26 的建議，不是已改規格**。
7. **39/40（後期交叉核對）**：`40` §九第 2 列明寫「包 25–27 的 OPA-primary 是中間口徑」；最終為 **表格＋CEL 唯一執法面；OPA 延後觸發；Cedar 砍出 runtime**；39 §二 並寫 PAVE 常駐 0、砍 biscuit／Cedar、OPA 延後觸發；40 §九 line 194 又列「先低成本判定函數（reserve、字典序、ERC、分母凍結、degrade）後高成本（拓撲編譯、地形 Φ、synaptic）」。**「表格」不是 16–26 的名詞，其語意、schema、版本化與範圍在本次實讀中 `MISSING`。**

**現行判定（以 39/40 自述裁決序為前提）**：表格＋CEL 為現行；OPA-primary 為中間口徑（25–27），不得直接當最終；Cedar 為歷史／出 runtime（但 CAME/SPFR 文件仍寫 Cedar，為未解衝突）；這使 22 的 PAVE-SPEC/1 選型段也必須修訂，不能原樣引用。

---

## 3. 逐項 Supersede 鏈（現行／歷史／待 Owner）

先定義本節的時序判讀。`40` 自述：衝突裁決序為 Owner 當場更正 ＞ 40 ＞ 39 ＞ 27 ＞ 01 ＞ 04；並記「39 收斂修訂版唯一口徑（12:45 Owner 採納）」，40 本身「待 Owner 整表接受」。因此：

- **現行（後期交叉口徑）**：39 已採納＋40 待整表接受；在 40 被接受前，任何 16–26 的選型都只能標「候選／中間」。
- **歷史**：被任何後續版本明文取代者。
- **待 Owner**：25 的收斂選型、22 §7 的 CR-V02、C1 三規格同步、40 這張門檻總表、PAVE 對外釋出前商標／套件查核。

| 鏈 | 16–26 的演變 | 39/40 後的狀態 | 仍待 Owner／MISSING |
|---|---|---|---|
| **A. Policy engine：Cedar → OPA/CEL → 表格＋CEL** | 16 Cedar 主；17/18 CEL 一／OPA 二／Cedar 三；21/22 同＋三方試跑與 CEL Skills；25 OPA 主／CEL 編寫期；26 OPA sidecar；CAME/SPFR 又寫 Cedar | **40 明定表格＋CEL 唯一執法；OPA 延後；Cedar 出 runtime；25–27 OPA-primary 是中間。** 39 並砍 Cedar | 40 待整表接受；「表格」schema／範圍 MISSING；CAME/SPFR 的 Cedar 與 26 C1 未同步；26 C1「全域 OPA」已被 40 改成表格＋CEL，須改寫 |
| **B. 權重函數／價值協議 → 決策記錄** | 16 VALUE_NEGOTIATION_ENVELOPE＋MUTUAL_GAIN_CONSTITUTION、weights／NBS／VCG／Gale–Shapley／Tchebycheff、自寫求解器；17 判死權重與機制，改 DECISION_RECORD＋字典序＋滿意門檻；18 收斂；19 MFW 先行；20/22 PAVE 正式化並廢棄舊名 | **現行：DECISION_RECORD/1＋MFW＋字典序＋滿意門檻；舊名廢棄；共贏分數、value gate、價值地形禁止復活。** 39/40 再由 checklist／查表承接，求解器延後 | 40 待整表接受；MFW／margin／satisfying 的 schema 與 threshold MISSING；「共贏」只能用共同可行見證與帳目完備性，不得寫回分數 |
| **C. 權重最佳化 → 字典序（含真價格例外）** | 16 權重／NBS／VCG；17 刪除並提「真價格資源才用權重／預算佇列」；18 承認；19 見證先行、只比可行集；21 CP-SAT 取代 HiGHS 預留；22 只有 CP-SAT 預留；25 真多方／真價格才開；39/40 求解器延後、Φ 查表，PAVE 0 常駐 | **現行：不做交換率、不做共贏最大化；字典序＋滿意門檻；真價格（token／compute）佇列才是權重例外，且 CP-SAT 只為預留。** | 40 待整表接受；「真價格」定義、觸發條件、成本上限 MISSING；25 的「真多方→協議機制」與 40 的「求解器延後」需一致化 |
| **D. Cedar 之死活** | 16 主；17/18 第三降級；22 第三 cedarpy 4.12.3；25 第三；26 執行基底轉 AaOS／MXC、Cedar 不在主線；CAME/SPFR 仍寫 Cedar | **40：Cedar 砍出 runtime。** 39：砍 Cedar。Cedar 不是現行；最多歷史／文獻對照 | CAME/SPFR 規格尚未改；是否有任何 K1 Cedar 保留（如 CAME 記憶域）未決；Owner 需一次裁決 |
| **E. 通行證：AAT 自寫 → leastward → biscuit-python → 砍 biscuit** | 16 Biscuit/leastward 試跑、AAT 欄位形自寫；17 leastward 現成優先、AAT 自寫取消；18/21/22 leastward 0.10.1 釘版、fallback biscuit-python；25 biscuit-python 直用；26 biscuit-python＋OPA；39/40 砍 biscuit、Cedar，PAVE 0，仍保留 lease 形狀 | **現行：capability lease 語意保留；biscuit／leastward 工具選擇被 39/40 砍出（若 40 生效）。** `leastward` 是中間口徑，不是最終 | 40 待整表接受；若砍 biscuit，用什麼實作衰減、撤銷、Grant 交集 MISSING；三維 vs 六維衰減未解；22 正式規格「leastward 0.10.1」已過時 |
| **F. Hindsight（記憶引擎）** | **16–26 全部 0 次命中**；26 的 CAME 只寫五層＋manifest，沒有選 Hindsight；21C 只列 eval/ledger 工具，沒有 Hindsight | **39/40：舊「Hindsight 首選」被 CAME 五層＋FTS5 一期引擎取代；Hindsight 延後、替換非疊加；召回瓶頸量測證明才試跑；記憶 7 測門檻保留換引擎重跑。** | Hindsight 不在 16–26，故 C2 不能說 16–26 曾採用或拋棄它；只能引 40 的後期 supersede。7 測門檻的具體欄位在本次材料 `MISSING` |
| **G. 求解器：自寫 NBS／VCG／GS／Tchebycheff → 現成求解器 → 延後** | 16 自寫求解器薄層；17 未被選前先以真價格才用 SciPy HiGHS、Gale–Shapley 幾十行；18 HiGHS 預留；21 CP-SAT 9.15.6755 取代 HiGHS；22 CP-SAT 預留；25 真價格才 CP-SAT；39/40 求解器延後、共同可行先用 checklist、Φ 靜態查表、CP-SAT 觸發才引入 | **現行：不自寫 NBS／VCG 求解器；NBS／VCG／拍賣機制已死；CP-SAT 是保留輪子，不在第一期常駐。** | 40 的「複雜化觸發」無門檻；共同可行性從「可驗證見證」退到「checklist」的證明力 MISSING；P/Q/E/W/U/O 資源帳字典未定 |
| **H. 回流／校準：權重校準 → fixture＋Beta → 觀察／延後** | 16 同型 <10 記帳、10–30 成本時長、≥30 權重；holdout 20%、±20%、5 筆回滾；17 判權重不可辨識、改 fixture＋Beta 低維；18 收斂；21/22 Beta＋收縮＋TTL；25 改題集煙霧、健康帳 counter-measure、Beta 仍是安慰劑質疑；39/40 校準延後、holdout 降回歸資產、只量四數（CAR／裝載費／處置分鐘／撞牆） | **現行（39/40）：PAVE 校準延後；sealed holdout 降回歸；不把 ΔSynergy 當判決權；重量測四數與三軌配額。** 22 的 Beta／缺陷向量／門檻不是最終 | 40 待整表接受；22 / 25 / 39/40 三套回流語意未合併；CAR≤1.15、≥20 樣本、≥3 缺陷等只在 39/40；ΔSynergy / defect vector / Beta 的退場與殘留欄位 MISSING |
| **I. 地形／Φ／勢** | 16 地形候選、預測誤差收斂才升；17/18 移出決策記錄，只作研究引用；19 ΔSynergy 取代函數值，Φ/量子場不採；20 明文廢棄價值地形；22 廢棄價值地形／梯度選路；39/40 Φ 降靜態查表，synaptic score 永不升格為許可 | **現行：價值地形／梯度選路禁用；勢＝題集配對勝差；Φ 只能查表，且不是權威；40 仍列「地形發布＋見證判定」作長期方向，但非第一期。** | 40 待整表接受；靜態查表內容、校準與權威邊界 MISSING；ΔSynergy 已無判決權，不得在帳本寫成已證效用 |
| **J. 耐久執行** | 16 DBOS 形優先（同 Postgres、零新伺服器）；17 判過重、拆 SQLite 單表＋git、事故 ≥2 次才評估；18 採；20/22 擱置；25 保留擱置；39/40 由 IOEL 擁有 journal，PAVE 不管 | **現行：不建耐久引擎；SQLite／journal 還原與事故 ≥2 次才評估。** | 「事故」定義、觀測窗口、判定者未定；IOEL journal 與 AES receipt ledger 的邊界只在 40 紙面；MISSING |
| **K. 簽章** | 16 cosign key-based；17 批 cosign 過重、改 minisign；18/21/22 minisign 2.0.1（Ed25519 -E）；40 候選啟動接縫又寫 cosign 簽章 | **39/40 不明確撤回 minisign；40 在 GENIE ARTIFICIAL 啟動鏈用 cosign，可能與 PAVE 本地政策包 minisign 分屬不同物件，但未切割。** | 需列「簽什麼、用什麼、金鑰在哪、誰驗」矩陣；MISSING；否則會重演雙簽章堆疊 |
| **L. 選型命名小鏈** | 21A PAVE 曾解 `Policy Admission with Verifiable Evidence`；21 主文定 `Paved-path Authorization with Verifiable Evidence`；副題 `Mutual-Feasibility Authorization Pipeline`（MFAP）；21A 曾用 `Mutual Feasibility Admission Pipeline`；22 沿用主文 | **現行以 21 主文／22 為準：Paved-path Authorization with Verifiable Evidence；副題 MFAP；MFW 留作工件名。** | 21A 的 Alternative 是歷史草稿；不得引用為正式全名；Owner 商用前商標查核 MISSING |

**現行／歷史／待 Owner 速查**

- **現行候選（39 已採納、40 待接受）**：PAVE 為制度面、常駐 0；表格＋CEL 唯一執法；OPA 延後；Cedar 出 runtime；砍 biscuit；意圖卡／決策記錄／lease 語意保留；見證先 checklist、求解器延後；Φ 靜態查表；校準延後；量測四數；合計常駐 ≤4、第一期 3。
- **已歷史／不得復活**：共贏分數、value gate、價值地形／梯度、VALUE_NEGOTIATION_ENVELOPE／MUTUAL_GAIN_CONSTITUTION 作主名、權重向量校準（在 18/22 前已被反對；39/40 再退回校準延後）、NBS／VCG／Gale–Shapley 自寫求解器、Cedar 主棧、leastward 作最終、biscuit 作最終（若 40 生效）、AAT 自寫（17 已取消）、Hindsight 首選（39/40 supersede）。
- **待 Owner**：40 整份門檻表與整合形；25 的收斂選型是否被 40 取代或並存；C1 CAME/SPFR Cedar 同步；22 §7 K0/K1/K2＋聯邦介面的 CR-V02 HOLD；K0 變更單人 vs 雙人；PAVE 對外商標／套件名；三維 vs 六維 lease；cosign vs minisign 分物件規則；「表格」的定義。

---

## 4. 關鍵門檻與可證偽欄位

### 4.1 16–26 原始／收斂期門檻

`MISSING` 表示該欄在 16–26 沒有明確規定。判定者若只寫「帳本／checker」但沒有獨立性/抽樣設計，仍標部分缺。

| ID | 門檻／指標 | 分子 | 分母 | 判定者 | 樣本下限／觸發 | 出處、狀態與缺欄 |
|---|---|---|---|---|---|---|
| T01 | 假完成 0 | 稽核認定之假完成件數 | 全量或抽查工單數（16 未定分母定義） | AES 帳本＋獨立 checker（18/19/20 要求 checker≠proposer） | **MISSING**（16 只寫 0；39/40 才補月抽樣 min(全部,20)） | 16、18、22；判定尺度與抽樣規則在 16–26 缺 |
| T02 | 違憲協議全擋 | 注入集中被拒的違憲件數 | 注入集違憲件總數 | 政策判定＋PEP（17–22 為 CEL；25–26 為 OPA；39/40 表格＋CEL） | 16 §7 第 0 期注入題：違憲 10 | 16；分母的正式定義與重複判決規則缺 |
| T03 | 底線洩漏 0 | 淨化視圖／外發中洩漏的 floor 事件數 | 所有應淨化視圖或外發生成次數（16 未定） | 淨化視圖檢查器（未指定獨立性） | 16 §7：底線洩漏 5 題 | 16；分母 `MISSING`；25C 指單人無 opponent，防護對象本身可疑 |
| T04 | 權限放大整張拒絕＋事件記帳 | 被整張拒絕並記事件的放大嘗試數 | 所有放大注入／實測嘗試數 | PEP／政策判定 | 16 §7：放大 10 題 | 16、18；生產分母與抽樣 `MISSING` |
| T05 | 繞過穿透 0 才 enforce | 成功繞過事件數 | 受測繞過／差分案例數（16 無定義） | 兩 PEP 差分測試＋PDP 請求本體比對（16A/18） | **MISSING**；16 只列外部 2^53 案例，不是 PAVE 樣本下限 | 16、18；25B 指 hook fail-open、guard 注入，使此門檻不可只靠 hook 達標 |
| T06 | 誤擋 ≤5% | 誤拒件數 | 全部派工件數（39/40 明定；16–26 未明） | shadow 模式之人工／checker 覆核（16 未指定） | **MISSING**（39/40 才寫月 ≥40 件才判率） | 16、18；16–26 內無判定者與分母 |
| T07 | Owner 碰觸 ≤2／票 | Owner 碰觸事件數 | 工單數 | Owner 事件帳／AES 帳本（16 未明） | **MISSING**（39/40 才給月度 ≤20、制度 ≤6、每件 ≤2） | 16；17A/25A 要「先計數再宣稱」；全口徑預算在 39/40 |
| T08 | 編譯雙門檻：schema-valid＋決策正確 | schema 通過數；注入集決策正確數 | 編譯產物總數；注入題總數 | 確定性編譯器＋注入題 | 16 §7 第 0 期 10／10／10／5／5；但「成功率」百分比未定 | 16；決策正確率的合格門檻不等於違憲全擋時 `MISSING` |
| T09 | 冷啟動分段：<10 記帳、10–30 只校成本時長、≥30 權重 | 同型已驗收 outcome 件數（分子＝達標件數） | 同型票總數／同型已驗收 outcome | 校準批次／回流程序 | 10 與 30 件（16） | **16 原形；17/18 已判權重不可辨識並廢棄 weight calibration，因此 T09 歷史，不是現行** |
| T10 | holdout／±20%／5 筆回滾 | 候選劣於現行件數；單次權重變動量；劣化件數 | 最近 20% outcome；舊權重；升版後首 5 筆同型 | 校準批次／holdout 判定 | ≥30 同型；holdout 20%；CI 下界 ≥-2pp；5 筆回滾 | **16 原形；17 判為儀式；18 改 fixture＋Beta；39/40 校準延後、holdout 降回歸。歷史** |
| T11 | A0 vs A2／審計判決 | 成功／不成功；配對差；成本倍率 | 同題等預算配對工單 | 配對統計（McNemar exact／paired bootstrap）＋帳本 | 16 要預登 MDE；17 引用約 70／臂、30／臂功效約 0.372 | 16/17；18/25 改題集配對；39/40 改四數＋三軌配額，A0/A2 不再是主判決 |
| T12 | gate 觸發率趨零 | gate 觸發次數 | 票數／時間窗（19–22 未定） | 「健康帳」自記（19B/20 未指獨立判定者） | **MISSING**；39/40 未把「→0」列門檻 | 19/20/22；25D 指 Goodhart 三條件全中：有後果、被測者自記、無 counter-measure／independent evidence |
| T13 | 缺陷向量嚴格字典序下降 | 五維缺陷向量（source/semantic/type/proof/regression）之下降與否 | 同行題集版本之舊／新結果 | 確定性 patch_decreases＋invariant_ok（19C） | **MISSING**；19C 只說固定有限 obligation set | 19/20/22；25D 指多目標下易 Pareto 僵局；39/40 不將它當主判決 |
| T14 | 三尺度升格 | 候選是否晉升 | 任務級／能力級／架構級 | L2 過題集、L3 Owner 接受（19A/20/22） | **MISSING**；25D 指將核准摩擦搬到演化層 | 19–22；25 建議壓成二尺度；39/40 未保留三尺度字樣作主門檻 |
| T15 | 地形升格：預測誤差收斂 | 誤差改善／收斂判定 | 地形版本／座標（定義缺） | 回流校準（19/20 未指獨立判定者） | **MISSING**；22 已廢棄地形權威 | 16/18/22；25C 指無座標、無度量、無基線；39/40 Φ 降查表 |
| T16 | PAVE 定位分：子系統 89 vs 完整 kernel 62 | 無 | 無 | 23C 純設計面评审 | 不適用（非樣本量） | 23；這是設計分，不是已證明；不得當實測 |

### 4.2 39/40 後期門檻（僅作衝突對照，不計入 16–26 覆蓋）

40 §十一提供了目前最接近「四欄可證偽」的清單；但仍有欄位缺判定者或分母。摘錄如下：

| 門檻 | 數值／門檻 | 分子／分母（文本可推） | 判定者 | 樣本下限／判定 | 缺欄 |
|---|---|---|---|---|---|
| 碰觸全口徑 | 月度 ≤20、制度 ≤6；每件 ≤2 | 事件數／月、制度事件／月、碰觸／件 | 全口徑入帳（未指定獨立者） | 月度（分母：月） | 誰複核事件、分類邊界 |
| 假完成 | 月抽樣 min(全部,20)、注入月 ≥10 攔 ≥9、漏檢 1＝硬門違規 | 假完成攔截數／抽樣數；漏檢數 | 稽核（未指定） | 月抽樣 min(全部,20)；注入 ≥10 | 抽樣隨機化、不同模型／任務分層 |
| 未驗收寫記憶／重複生效 | 繞過 1 件＝硬門違規 | 繞過件數／全量判定 | 全量判定（未明誰判） | 全量 | 獨立 checker、事件定義 |
| 誤擋 | ≤5%；月 ≥40 件才判率 | 誤擋件數／全部派工件數 | checker 覆核 | 月 ≥40 | 「誤擋」與「合法拒絕」界線 |
| checker | 處置中位為主門（≥10 件判）；佔比 ≤35% 週判 | 處置分鐘／件；checker 工時／週工時 | 未明（推論：帳本／Owner 週報） | 中位 ≥10；週判 | 判定者、超門自動動作細節 |
| 無聲停滯 | ≤5 分鐘；整夜零訊號 1 件＝硬門違規 | 最長無訊號時長；整夜零訊號件數 | 外部心跳 | 全量 | 心跳服務／告警歸屬 |
| 備份還原 | 月演練 ≥1 | 成功演練次數／月 | 排程器 | 月 | 成功標準與 RTO/RPO |
| MAKER 一次組對 | ≥80%；≥10 件判率；AES 退回 ≤20% | 一次成功／全部；AES 退回／全部 | 第 1 代出口（未指定） | ≥10 | 判定者、任務分層 |
| 常駐部件 | 總 ≤4、一期 3；PAVE 0／IOEL≤2／CAME≤1／SPFR0／LAFE≤1 | 自架常開進程／服務數 | 部件預算審計（未指定） | 第一期 | 是否把 sidecar／託管／排程算入；26 的 OPA sidecar 何屬 |
| 升格 | 同類型 ≥20 件、checker 攔真缺陷 ≥3、CAR ≤1.15、處置中位 ≤15 分鐘 | 缺陷件數／達標同型件數；成本／單席基線；分鐘／件 | 未明（推論：PAVE/AES） | 同型 ≥20；中位 ≥10 | 判定者與盲測分離 |
| 退場 | 連續兩世代 CAR >1.15 且攔截 <3／20 件，第二席降紙面 | 世代 CAR；攔截真缺陷／20 | 未明（推論：制度自動） | 兩世代 | 世代切分與季節性 |
| 放鬆階梯 | 預算 +≤20%／月累計 ≤5%；誤擋樣本 ≥40 放寬一級 | 增額／基線預算；累計／月額；誤擋／全部 | 週報一鍵回滾（Owner？） | 月；≥40 誤擋 | 判定者、放寬後再犯率 |
| LOOP | 無上限；每 5 輪未結案強制 RCA | 未結案輪次／5 | 制度排程 | 每 5 輪 | 「未結案」定義、RCA 品質判定 |
| 提取完整性 | L0 100%、L1 100%、L2 0、L3 100%、衝突 0 | 已處置／分母 | checker 抽查 min(全部,30)＋注入 ≥10；誤處置 >5% 整批退 | 每批；30；10 | 分母來源、抽樣方法 |
| 樣本不足 | 記 UNKNOWN 不記通過 | — | — | 四欄可證偽 | 缺的正是「四欄」完整定義與責任人 |

**C2 門檻結論**：16–26 的驗收大量是「全稱安全口號」（0／全擋／≤5／≤2）而非可量測實驗；17/25 已把「先計數」列為前提；39/40 才補上若干分母與樣本下限。但在目前材料中，**判定者獨立性、抽樣方法、分層、區間、超門自動動作歸屬、以及有效樣本 vs 總樣本**仍多數 MISSING。若照 40 自述「樣本不足記 UNKNOWN 不記通過」，則在未補四欄前幾乎所有門檻只能記 UNKNOWN。

---

## 5. 反證與衝突

### 5.1 治理稅（超過 PAVE 能證明節省的部分）

- **PAVE 本身沒有量測過的 overhead。** 16 明寫 A0 vs A2 未量測前設計分與已證明分分開；17D 指地基未結案、十件自建維護工時未入帳；22 仍為研究／規格 only。
- **17A/25A 的外部反證是壓力測試而非無關數字**：
  - AgentGuard（25A 引）任務級政策強制 episode 時間 ×5.6、context +14%，效用守住 ±1pp；
  - per-tool reviewer 成本 +89%、強制 subagent +55%、verification ritual +23%，且 reviewer／ritual 無準確率增益；
  - AGENTS.md +20–23% 成本、步數 +2.45–3.92，無顯著成功率增益；
  - 959 件核准／14 日、日尖峰 181、一次性授權 21.3%、過期 15.0%、耐久授權 31.6%；
  - 93% permission prompts 被核准；88,787 任務／1.14M tool calls 中拒絕約 3.5%，且拒絕文本 88% 是新要求 → 全自動會拿走規格輸入通道；
  - LLM guardrail 省 33.2% 核准，代價放行 13.1% 人類原拒絕者；
  - 25 的保守估計：五段疊加 +30–100% 成本／延遲、未計維護；單人場景淨值為負，直到真多方／真價格／事故證據出現。
- **反方不是反對 PAVE 全部**：17/25 都承認薄核存活：硬憲法過濾、決策凍結、完成只認帳本、候選＋未選原因、冷啟動只記帳、見證先行＋衰減 lease。問題是「五段全開＋聯邦預建」與「無成本上限」。
- **39/40 才設成本上限**：常駐總 ≤4、第一期 3；量測四數；碰觸月度 ≤20、制度 ≤6；量測額度 ≤同期生產 30%。但這些是後期規範，不是 16–26 已證明或已量測；且 26 的 sidecar／container／agent 工具鏈是否都被計入 0／≤2／≤1 需盤點。

### 5.2 常駐膨脹與自建責任

- **自建數字反覆變動**：16 自建十件；17/18 收斂六件；22 正式規格列六件（INTENT_CARD、DECISION_RECORD、CEL 編譯、Grant 交集、單位註冊表、事件契約）；25 主文稱自建六降四、Lane B 也稱六降四；26 主文稱「我方膠水總計十件」（CAME/SPFR 範圍另稱膠水四件）；39/40 稱零引擎自建、PAVE 常駐 0。這是清點口徑不一的膨脹風險，不是已完成瘦身。
- **26 的外部部件清單本身是一個常駐面**：OPA sidecar（127.0.0.1:8181）、biscuit-python library、MXC process container、ledgerchain 形 SQLite、Inspect AI 預留、Codex sandbox、Hermes gateway/Kanban、Orca／omp。39/40 說 PAVE 0、IOEL ≤2、CAME ≤1、SPFR 0、LAFE ≤1，但**沒有把 OPA sidecar、MXC、ledgerchain、Inspect 放進部件預算表的哪一格**；若它們不算進「常駐」，等於把治理稅藏在定義外。
- **25D 的維護稅**：checkpoint 金鑰＋外存＋驗證是永久運維稅；無外部 anchor 的 hash chain 可整鏈重建；minisign 單點簽名弱於 transparency log＋timestamp；對非工程背景單人，金鑰保管與 MXC/sidecar 升級是高負擔。
- **39/40 的補救方向正確但仍屬紙面**：按件預算、超支本件內砍舊換新、每件引擎槽獨立退場、膠水磨合預算、部件連續 2 月維護成本超過攔截／節省量測值就降級。這些在 16–26 沒有，40 也待 Owner 接受；缺「誰計時、誰核帳、超支誰停」。

### 5.3 與 39/40 的具體衝突（不可默默合併）

| # | 16–26 的主張 | 39/40 後期口徑 | 衝突性質 |
|---:|---|---|---|
| X1 | 25/26：OPA 1.23.3 主選、CEL 編寫期；22 為 CEL 第一、OPA 第二；16 Cedar 主 | 40 §九-2：表格＋CEL 唯一執法面；OPA 延後；Cedar 出 runtime；25–27 OPA-primary 是中間口徑 | 直接選型衝突；若 40 生效，26 的 OPA sidecar 接線圖與 C1 建議都要改 |
| X2 | 22：leastward 0.10.1 釘版；25/26：biscuit-python 直用；16 AAT 自寫 | 39/40：砍 biscuit／Cedar；PAVE 0 常駐 | 工具鏈衝突；22 與 25/26 都不是最終；被砍後用什麼做 lease 未解 |
| X3 | 22：PAVE 五段包含 Beta 後驗、缺陷向量、健康帳、聯邦介面增補；25/26 再把段 5 改煙霧、OPA、AaOS | 39：PAVE 0、意圖卡、見證／checklist、Φ 查表、lease 形狀、表格＋CEL、四態、NO_DEAL 階梯；求解器延後、校準延後、holdout 降回歸；40：量測只四數、三軌配額、常駐上限 | PAVE 本體範圍與驗收方式衝突；22 的完整規格不是最終最小形 |
| X4 | 26B C1：CAME/SPFR 定版仍寫 Cedar，主張全域改 OPA | 40：Cedar 砍、OPA 延後、表格＋CEL；25C 又指 Cedar/OPA/CEL 都只是承載 | 解 C1 的答案又被 40 改；CAME/SPFR 的 Cedar 尚未同步，需改成表格＋CEL 才算閉環 |
| X5 | 16：升級例外四類（意圖矛盾／不可逆／預算超限／對外發布花費） | 40 §七：五類（另加「只有 Owner 能按的權限門」）；39/40 另有 NO_DEAL 階梯與月度碰觸預算 | 例外清單版本差；16 的「唯一升級口」不再完整 |
| X6 | 16/18：六維衰減（tool/argument/resource/budget/time/depth）；22 術語表與 40 line 151 卻寫三維 | 39/40 未解 | 衰減維度定義衝突；若未合併，Grant 交集與 subsumption 無從驗收 |
| X7 | 21/22：本地簽章 minisign 2.0.1 Ed25519；16 cosign；40 候選啟動接縫使用 cosign | 40 未明說兩者分物件 | 範圍未切割；若 PAVE 本地政策包與 GENIE ARTIFICIAL 激活件是不同物件，應分「簽章矩陣」而不是互相覆蓋 |
| X8 | 23：PAVE 是子系統不是完整 kernel，子系統 89／完整 kernel 62；24：聯邦機制核已提取、拓撲未導入；22 §7 已加聯邦介面 | 40 line 70 稱「價值協議層就是 kernel／治理／制度面本身，PAVE 是其正式化」；40 §九-11 又說 PAVE-SPEC/1 承接共同可行／成本地形／ΔSynergy／外部性未入帳／缺陷字典序；39/40 聯邦 JIT 紙面 | 定位語意未對齊：治理／制度面「kernel face」不能自動升格為 OS kernel；22 §7 的聯邦介面與 40 的 JIT 不預建邊界需寫清 |
| X9 | 22 §7：CR-V02 單 Owner vs 雙人核定衝突，暫 HOLD；K0 修改一律 HOLD | 39/40 未見 CR-V02 的新裁決 | 治理根議題仍在；在未解前，K0 變更與聯邦治理無法完成合法閉環 |
| X10 | 16–26 未給治理稅/常駐總上限（26 甚至引入 sidecar／MXC） | 39/40 常駐總 ≤4、第一期 3、PAVE 0；量測四數；碰觸月度≤20 | 舊計劃的落地成本被後期上限否定；26 的接線圖須按 40 重算預算 |
| X11 | 18/22/25 都保留不同程度的「Beta 後驗」「ΔSynergy」「缺陷向量」「健康帳」 | 39/40 校準延後、holdout 降回歸；無 Beta/ΔSynergy 作主判決；40 §九-11 列 ΔSynergy 與缺陷字典序作 PAVE-SPEC 名稱 | 40 自身也有殘留張力：§九-11 提到 ΔSynergy／缺陷字典序，但§八量測四數與§九 line 194 的低成本判決未給其位置；需 Owner 釐清是「保留名詞」還是「保留判決權」 |
| X12 | 22 說 PAVE 是「GENIE 預設具體可落地技術」、預設走 PAVE 不另設平行機制 | 39/40 將 PAVE 降為常駐 0 的制度面，OPA/Cedar/biscuit 砍、求解器延後、見證 checklist；40 又是 Muse 初步整合版待接受 | 「預設技術」與「常駐 0 的制度語意」不是同一種承諾；不可把 22 的規格章節當施工令 |

### 5.4 PAVE 只是子系統，不是 kernel：宣稱上限

- **功能分母**（23C）：約 12 項 kernel 功能，PAVE 深覆蓋 4.5–5（授權、准入、記帳／配額、審計、演化治理）、部分 3（中介、檔案狀態、生命週期）、缺 4–5（排程、記憶／context paging、IPC、隔離 sandbox、typed syscall；device/tool drivers 亦缺）。最致命的是缺失項包含 microkernel 定義核心。
- **reference monitor 三條件**（23C、25B）：always invoked、tamperproof、small enough to verify。PAVE 的 hook 明示 fail-open、shell／subprocess／background 未必經過；25B 引 Who Guards the Guard? 2,639 hooks、16% fail-open、10 個 guard 自身 command injection、31/31 live canary 寫入；AaOS 攻擊 0/50 vs 未保護 25/50。故 PAVE 連第一條 complete mediation 都未成立；「Verifiable Evidence」只能證「走過這條路的動作有證據」，不能證「所有動作都走過」。
- **K0/K1/K2 的 ring 類比無硬體強制**（25C）：同住 OS、同權限、同檔案系統；K2 不持 K0 權威是文件規則不是 CPU 例外；SQLite exactly-one writer 可被同權限程序改寫後重簽；無 TEE/remote attestation 時，單機 signing 不能抵抗同帳號 attacker。故 23 的「子系統 89」也只在純設計面；一旦談 tamper-proof、它仍要依賴宿主（MXC/seL4/AaOS）或外部錨定。
- **正確宣稱**：PAVE 是 **SWNF GENIE／FABRIC 的授權、證據、記帳與演化治理子系統（reference-monitor core 的語意層）**，可組合在 AaOS／seL4／MXC 或宿主 hook 之上；不是 OS kernel，不是完整 security boundary，不是已證明 production-ready。
- ** PA VE 領先的僅一維**：治理語意＋演化判決（MFW、成本地形、ΔSynergy、缺陷向量、三尺度、健康帳）；這一維是古典 kernel 理論沒有的「治理 kernel 本身」的上一層。23 也說 23 的 89 是子系統定位；不可把這一維優勢外推成「全面勝過 AIOS／AaOS／seL4／AgentsOS」。

### 5.5 聯邦缺口

- **24 主裁決**：機制核已提取（共同可行、聯合可行、衰減通行證、效應帳本、資源帳、三尺度、成本地形、ΔSynergy）；**聯邦拓撲層未導入**（多 Kernel 聯邦並存、成員准入／退出、跨 kernel 信任與身分、對外接入介面、Holon/MHC 單位、元憲法上位定義與三機制序）。PAVE 是「單一聯邦成員內部的價值治理管線」，不是「聯邦本身治理規格」。
- **22 §7 的追補**：K0/K1/K2 法位、DC01–DC06、receiver 雙門、global witness、ledger/fencing、三治理責任、三不等式、互惠 margin 非負；並明 K0 修改 CR-V02 未決前一律 HOLD。實際只紙面；K2 定義最薄；12 不變量與 13 類判定器逐字清單仍未回讀原件。
- **25C 的可執行性反證**：DC01–DC06 沒有共享 constraint schema registry、unknown claim 必拒、round-trip 型別保真、本地強制每條轉發約束、floor rejection predicate；若 meet 退化到最弱 peer，強方 floor 會被靜默丟棄。Receiver 雙門在分割下死結：DC05 不盲目重試＋雙門需雙方在線＋斷線 NO_DEAL，三者合起來可能任何網路抖動都停工；DC01 禁用全域裁決者，使 timeout／lease 搶占無裁決主體。K0 唯一 Owner root 是 bus factor 1，又與 DC01「無全域支配主體」矛盾；CR-V02 HOLD 等於承認根程序未定。
- **K0 的生成與變更權**：24C/24D 記 K0 只能 Owner 明示＋正式變更，RSI/worker/GENIE UI 禁改；CR-V02 原要求 ≥2 獨立人類，與唯一 Owner 衝突，AI checker 不算第二人。25C/25D 指主管是所有權與 lockout 風險；39/40 未解。這是「去中心化聯邦」と「單人私有根」的結構矛盾，不是文件遺漏。
- **現況**：25D 說多個獨立 kernel 成員目前不存在；聯邦介面應凍結紙面、第二真實成員出現才實作。40 §九-11/§七 也把聯邦 JIT 紙面定版、觸發才啟用。因此任何把 PAVE 寫成「已支援聯邦」的宣稱都超過證據。

### 5.6 其他深層反證

- **外部新穎性有限**：22 §五自承 PAVE 每個零件外界都有同形物（CapProof、AGENTCAP、Oracle locus、paved road），所以「不是對外界的範式突破」，只是對自家框架的翻譯；25C 更指 MFW 是 constraint satisfaction／admission certificate 換皮，且自創 MFW/MFAP 丟失檢索鍵；21D 說 value protocol 在 agent governance 無共識錨點。
- **命名反證**：paved path 是 opt-in／可離開的引導，authorization 是 fail-closed 的拒絕，兩者焊在同一縮寫；黃金路徑實證有 adoption／golden cage 問題（25A：Backstage 4 人平台隊六個月、使用者 140→28、−80%）；CNCF/SlashData hybrid 僅 5%。這些是打「pave」品牌承諾，不是打硬約束語意。
- **評測與統計反證**：17D 與 25D：A0/A2 需 ~70／臂；實務 uplift 中位 1.88%、僅 13–36% 顯著；n 小時 McNemar 是擲骰；fixture 有 null baseline 38%、失敗票入題集是倖存者偏差；缺陷向量嚴格下降造成 Pareto 僵局；Beta 後驗 n=20 時 prior 主導 0.103–0.182，n=2000 才收斂；健康帳「gate 觸發率趨零」最省力路徑是放寬 gate／重分類／改名 notify；記錄者＝被測者，無 countermeasure。39/40 部分吸收（只量四數、樣本不足記 UNKNOWN、事故停止），但 39/40 本身又新增 CAR≤1.15、≥3 缺陷等未經檢定力的門檻。
- **資料與源頭品質**：19 的 SUNF／字典／HQMCF 三源皆規劃／討論彙編，無實作無量測；SUNF 兩檔中「共贏／勢場／吸引子／地形」零命中；HQMCF 前段價值／權重／底線／外部性／校準設計計數 8／0／0／0／0；量子場自標 H-profile、物理通道 MISSING；字典 V5.5 未逐行讀；VAGF/QSRF 原件不在 source；24D 只是記憶佐證、仍待回讀 rc1。因此 PAVE 的「原件依據」只能當設計來源，不是已證機制。
- **P0 未結案**：16–26 多處明示 AES P0 為硬地基門；17D 記錄第二輪雙 REJECT、第三輪修補中、段 4 不施工；22 §六說 P0 未結案。C2 未獨立查目前狀態（檔案為研究 only 的快照），但 corpus 內的事實共識是：**在 P0 結案前，段 4 正式帳本判定與 production-ready 皆不成立；最多 shadow**。
- **打不穿的薄核**：17/25 一貫承認：硬憲法先過濾、決策凍結、完成只認帳本、候選＋未選原因、冷啟動只記帳、衰減 lease、見證先行。這些是 PAVE 最小可辯護核心；批評主要打外衣（權重數學、企業棧、聯邦預建、未量測的 eval 與健康帳）。

---

## 6. 建議入逐主張帳本的 14 條主張與反證問題

以下每條都有「可證偽問句」；未跑或未填四欄時，帳本狀態應寫 `UNKNOWN`，不得寫 PASS。

| ID | 主張（待對帳） | 出處／層級 | 反證問題（可證偽） | 過關所需證據 |
|---|---|---|---|---|
| C2-01 | PAVE 能降低 Owner 碰觸且不把裁決推回 | 16 §2.4；17A/25A 反證 | 以全口徑計數（意圖、接受、轉向、例外、週報、UAC、故障）實際每票碰觸是否 ≤2、月 ≤20、制度 ≤6？是否只是把核准變成規則或隱藏成通知？ | 事件帳、分母、Owner 親自核對；至少一個月真實工單；否則 `UNKNOWN` |
| C2-02 | PAVE 的治理收益大於治理稅 | 25；39/40 | 在相同題目、等預算、相同模型下，PAVE 相對 A0／原生 sandbox 的總成本（含維護工時、sidecar、審批、誤擋）是否較低？30–100% 稅率是否被實測推翻？ | 配對成本、維護工時、A0/A2 或 A0/final 比較；預先登記 MDE；樣本下限 |
| C2-03 | 共同可行見證（六路交集＋四 margin）比權重函數可靠 | 19–22 | 是否存在「各自 PASS 但不同候選／同一候選卻仍違約」的假聯合？margin 的資料來源、量尺與容差是誰定？manifest 變更後 stale 見證是否會擋下而非沿用？ | 注入題（假聯合、空集合、不同 digest）＋可重播 witness digest；判定者獨立 |
| C2-04 | 字典序＋滿意門檻可在沒有真實交換率時做正確取捨 | 17C/18/20 | 優先序表本身是否只是 Owner/模型先驗？出現死結、循環或明顯劣解的比例多少？是否有「真價格」被誤用為一般權重？ | 真實工單死結率、Owner 推翻率、真價格使用記錄；否則只證明可執行，不證明正確 |
| C2-05 | 型別化拒絕能消滅 fail-open 與靜默放行 | 19/22/25/39/40 | 枚舉是否封閉、每類是否有 reason code／重試／升級政策？hook timeout、guard crash、缺欄、超 2^53、未知 capability 各走哪一型？是否有任何路徑 fail-open？ | typed rejection schema＋fault injection＋每一類的日誌收據；判定者不是檢核者自記 |
| C2-06 | 四態分離（TASK_DONE≠ERC≠RELEASE≠EVOLUTION）能消滅假完成 | 19C/20/22 | `ERC` 的公式與資料來源是什麼？誰可獨立把 ERC 升到 RELEASE？是否存在 worker_done／檔案存在即 RELEASE 的旁路？抽樣稽核 0 假完成是否真有隨機化？ | 真值表、狀態機、獨立 checker 紀錄、抽樣計畫與 KPI；否則 `UNKNOWN` |
| C2-07 | 衰減 capability lease＋Grant 交集能落實 least agency | 16/17/18/22/25/26 | 是否可能放大或繞過？撤銷／到期／fencing 是否同一交易邊界？mkdir、shell、背景 subprocess、直連憑證是否都受 lease？biscuit log 洩漏是否會交出子授權？ | scope 放大注入、撤銷競態測試、路徑覆蓋矩陣；若 40 已砍 biscuit，需先補實作 |
| C2-08 | 「表格＋CEL 唯一執法面」比 Cedar／OPA 更能落地 | 40 §九-2（與 25/26 衝突） | 表格的 schema、版本、責任人、與 CEL 的合成規則是否已有？OPA 延後後 decision logs 遺失是否可接受？CAME/SPFR 的 Cedar 何時改？ | 表格定義、CEL 試跑、CAME/SPFR 三規格同步、Owner 接受紀錄；缺任一即不能宣稱 |
| C2-09 | PAVE 是 Agent OS kernel 的授權／證據子系統，而非完整 kernel | 23；25C；40 用詞 | 12 項功能分母是否被挑戰／重算？在完整 kernel 宣稱下 62 分是否仍成立？「value protocol is kernel face」是否只是治理面，非 OS kernel？ | 可重算的功能對照表；定位語句凍結；外部评审；不把「子系統」偷偷升格 |
| C2-10 | 聯邦介面（K0/K1/K2＋DC01–06＋receiver 雙門）足以支援多 kernel 聯邦 | 22 §7/24/25C/39/40 | 第二成員出現前的紙面是否有可執行 schema registry、unknown claim deny、floor rejection predicate？斷網下的 receiver 雙門是否死結？CR-V02 與 DC01 矛盾如何解？ | 觸發後實作計畫、兩成員演練、DC 注入題、CR-V02 Owner 裁決；目前應標「紙面／未證明」 |
| C2-11 | 演化判決（ΔSynergy／缺陷向量／Beta／三尺度）在單人量級有統計意義 | 18–22；17D/25D 反證 | 70／臂、同型 ≥20、30 件門檻在真實任務分佈可否達到？β prior 敏感、嚴格字典序造成僵局、fixture 倖存者偏差是否被控制？40 若改四數，舊指標是否已退場？ | 預註冊、功效分析、盲測 holdout/fixture 版本、真實工單抽樣；未達記 `UNKNOWN`，不得把觀察當判決 |
| C2-12 | 健康帳「gate 觸發率→0」不會變成可刷 KPI | 19/20/25D/40 | 若同時放寬 gate、重分類觸發、改名 notify，是否會讓數字變好但漏放上升？是否有 counter-measure（漏放、推翻、Owner 修正、事故）且記錄者≠被測者？ | 獨立 counter-KPI、抽樣稽核、事故率與否決率同表；否則此主張不成立 |
| C2-13 | PAVE 可用零常駐／低常駐在單人 Windows 落地 | 39/40 預算；26 部件 | 26 的 OPA sidecar、MXC、Hermes、watchdog、ledgerchain、Inspect AI 算不算常駐？PAVE 0 是否只是把成本移到 IOEL/LAFE/託管？三硬測（無人登入、零 UAC、Orca 關）是否通過？ | 四類計數（自架常駐／託管／排程／程序內）、實際程序清單、P0 結案、三硬測收據；未達前不可宣稱 |
| C2-14 | 2026-11 後外界證據已被正確引用且足以支持 PAVE | 16–26 各 lane | 主要來源是否同儕審查／一手官方？撤稿、preprint、廠商自測、二手轉述是否分級？版本日期是否有衝突？C2 未重查前，是否被誤寫成 VERIFIED？ | 來源卡（URL、日期、類型、可否重現）、獨立重查、撤稿／版本監控；否則僅 `文件記載`，不是 `已證明` |

---

## 7. 實讀清單與限制

### 7.1 實讀清單

- **完整實讀（40/40 檔，428,282 bytes）**：§1 表列全部 `16_` 至 `26_` 檔案（含 5+5+1+4+1+5+1+4+5+5+4 = 40 檔，所有附錄均已開啟至 EOF）。
- **額外抽讀（不計入覆蓋）**：
  - `39_LAFE收斂修訂版五件分工協作CKRS\CKRS_LAFE收斂修訂版_五件分工協作_部件按件預算_2026-12-28.md`：全文（16,960 bytes）。
  - `40_升級新版總規劃CKRS\CKRS_E12-SUNF-VNMCE_SWNF-GENIE-MAKER_升級新版總規劃_2026-12-28.md`：§七至§九（157–230 行）、標題／關鍵詞命中；用於 39/40 衝突對照。40 全檔未在本次逐行讀完，僅作交叉核對，不列入 40/40。
- **未改動**：16–26 與 39/40 原件、索引、憑證、source、worktree 均未寫入；沒有執行測試、沒有連網重查外部來源；唯一寫入為本檔。

### 7.2 限制

1. **文件是研究／設計／反對立場，不是實作或量測報告**：已證明分在 16–26 與 39/40 都為 0（SUNF 系統另標 18）；所有百分比、樣本、成效皆是作者引用的外部資料或設計門檻，不是 PAVE 自己的實驗結果。不得把設計分、外部案例、或「VERIFIED」自標混成已證明。
2. **外部資料未由 C2 重查**：arXiv 編號、套件版本、發布日、廠商公告、撤稿狀態、星數、下載數等均只按文件記載；文件自相互矛盾（例如 AWS AgentCore Policy GA 日期、Cedar 綁定版本、leastward 版本、OPA/CEL 排名）已在相關節標出，但其餘未逐一重查。若需對外引用，應由 Lane G／Main 以一手來源覆核。
3. **時間順序為文件自述，不是檔案時間戳推斷**：所有檔案同日（2026-12-28）；「39 已採納、40 待接受、25–27 中間」係依 40 §六／§九與 22 標題的自述，不是 C2 觀察 Owner 實際簽核。若時間戳／Owner 訊息另成立，應以 Owner 當場更正為準。
4. **39/40 只部分讀**：本報告對 39/40 的引用限於所讀段落；若 40 其他段有更晚的推翻、實測或待決，本報告未涵蓋。39/40 不應被當作本 Lane C2 的 40 檔實讀成果。
5. **未獨立查驗 AES P0／施工現場**：16–26 內文記載 P0 未結案；C2 唯讀未進 P0 evidence、test env 或工作樹複核。任何「P0 已結案／可 enforce／production-ready」的現況主張不在本報告證據範圍。
6. **「型別化拒絕」「放鬆階梯」「表格」等名詞缺正式原件**：本報告只能指出 16–26 無成文定義，並引用 39/40 的補充；不能在無 Owner 裁決下替它們發明 schema、reason code、權重、門檻或判定者。
7. **沒有可執行 PAVE 代碼**：本次未讀到 16–26 的 schema 檔、程式、測試收據或 tryout 結果；CEL 三方試跑、CP-SAT、leastward/biscuit、MXC、ledgerchain 均為紙面選型與未實測清單。任何「已通過」都只能是 `UNKNOWN`。

---

**Lane C2 簽結**：40/40 全檔實讀完成；本報告已把可證實的版本鏈、關鍵轉向、門檻缺欄、反證、與 39/40 的衝突，以及 14 條待入帳主張問題分開記錄。建議 Main 在合併時：先立 **Owner supersede registry**（特別是 X1–X12），再對每條 C2-01～C2-14 補「分子／分母／判定者／樣本下限」，未補者一律 `UNKNOWN`，不得以設計分或外部案例替代已證明。
