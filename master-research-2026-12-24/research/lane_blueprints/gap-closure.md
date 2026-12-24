# O4 / T09 Gap Closure：三項精準回讀（lane-blueprints）

> 產出：子代理 B｜日期 2026-12-24｜寫入範圍：僅 `research/lane_blueprints/gap-closure.md`（本檔）  
> 來源：`source/` 原檔 + `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23` v2-upgraded plan + 本 session `research/` 清冊。行號為 Python `split('\n')` 之 1-based 行號；引號內為逐字引文（皆由程式從指定行切出）。本檔不改寫前次 `lane-blueprints-report.md` 與 `lane-blueprints-evidence.json`（145 條）之既有內容，僅補充新定位並引用既有 claim IDs。

---

## 1) 65 實體 vs 64 唯一 SHA：重複是 nested vs top-level 全域藍圖

### 1.1 兩組數字

| 口徑 | 檔數 | Bytes | 出處 |
|---|---:|---:|---|
| v2-upgraded plan 授權來源 `source/` | 64 | 35,128,846 | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md` L19、L66（另 L152 C12） |
| 本輪 source-inventory（實體） | 65 | 36,542,820 | `research/source-inventory.json` L5–L6；`research/source-dedup.json` L2–L3 |
| 本輪唯一內容 | 64 | 35,128,846 | `research/source-dedup.json` L4、L5–L10；減法：36,542,820 − 1,413,974 = 35,128,846 |

**Plan 逐字引文**

- L19：「`source/` 有 64 檔／35,128,846 bytes；`資料庫/SWNF GENIE` 有 2,953 檔／407,955,505 bytes。」
- L66：「| 授權來源 | `source/` | 64 | 35,128,846 | 含指定 6 份核心文件、HY-LTK 3、HQMCF 30、12-EDD 子資料夾 15、AI 教程 10；多為討論／候選藍圖 |」
- L152：「| C12 | 舊 source 76 vs 現 64 | 前 RUN 當時 76；目前 source 只剩 64／35,128,846 | 各 run 自報分母；本輪以 64 與 HY-LTK 3 為準；不得把 76 當現況 |」

（6 + 3 + 30 + 15 + 10 = **64**。即 plan 的 64 是 2026-12-23 當時的實體檔數，不是「剔除重複後的唯一數」。）

**本輪清冊逐字引文**（`research/source-dedup.json`）

- L2–L4：「`"total_files": 65,` / `"total_bytes": 36542820,` / `"unique_hashes": 64,`」
- L5–L10：「`"duplicate_groups": [` … `"12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md",` / `"12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md"`」
- L12–L18：「`"12-EDD × HY-LTK × SUNF-VNMCE": { "files": 16, "bytes": 8560401 }` / `"(root)": { "files": 6, "bytes": 10126924 }`」
- L24–L30：HQMCF 30 檔 10,200,483 bytes；HY-LTK 3 檔 2,971,173 bytes；AI教程_1208 10 檔 4,683,839 bytes。

**source-inventory 逐字引文**（`research/source-inventory.json`）

- L5–L6：「`"file_count": 65,` / `"total_bytes": 36542820,`」
- L8–L13：nested 列 `"rel": "12-EDD × HY-LTK × SUNF-VNMCE/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md"`、`"bytes": 1413974`、`"sha256": "3a6beee1fe3c5d0f3ee166a0761265355aae6497a4eb7ff2688a6f2fddc92b25"`、`"lines": 28856`、`"headings": 1731`。
- L120–L125：top-level 列 `"rel": "12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md"`、同 bytes **1413974**、同 sha256 **3a6beee1…**、同 lines 28856、headings 1731。

### 1.2 哪一份是後加的？是 nested 副本

- 檔案系統 metadata 觀測（非文字行號，來自 PowerShell `Get-Item`）：
  - `source\12-EDD × HY-LTK × SUNF-VNMCE\12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md`（nested）：`Length 1413974`；`CreationTimeUtc 2026-12-24 05:04:38`；`LastWriteTimeUtc 2026-12-21 17:02:05`。
  - `source\12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md`（top-level）：`Length 1413974`；`CreationTimeUtc = LastWriteTimeUtc = 2026-12-21 17:02:05`。
- 群組計數也對得上：2026-12-23 plan 稱 `12-EDD 子資料夾 15`、root 核心 6；今日 nested 16、root 6。**新增的 1 檔 = nested 全域藍圖**（root 的 top-level 全域藍圖在 12-21 已存在，屬「指定 6 份核心文件」之一）。nested 副本保留了 12-21 的原 mtime，但 creation 在 12-24。

### 1.3 64 唯一內容口徑（結論）

- 65 實體 − 1 份重複副本（nested global blueprint，1,413,974 bytes）= **64 個唯一內容，35,128,846 bytes**。
- 算術：36,542,820 − 1,413,974 = 35,128,846；群組：root 6 + HY-LTK 3 + HQMCF 30 + nested 15（16 減去新增副本）+ AI 教程 10 = 64。
- 因此 plan 的「64 檔／35,128,846 bytes」＝今日「64 唯一 SHA／35,128,846 bytes」；差額 1 檔、1,413,974 bytes 正是新增的 nested 全域藍圖副本。兩者**在唯一內容口徑上完全一致**，不是資料漂移或漏檔。
- 修正前次報告措辭：`lane-blueprints-report.md` 稱 index 16（top-level）為 index 0（nested）的鏡像；內容上兩者 byte-identical 不受影響，但 provenance 上 **top-level 是 12-21 较早的原件，nested 是 12-24 新增的副本**。引用可任取其一，計數僅能算 1 份；證據獨立性不因兩份而增加（原 LB-E026 之「byte-identical duplicate」仍成立）。

---

## 2) Legacy 測試分母：93+6、101、19、44 的來源、版本與範圍

**通則：這些是四個不同 suite／版本／時間點的本地 `PASS_LOCAL_ONLY` 計數，不是同一套測試，也不是本 session 重跑的結果。不得相加，不得互相冒充，不得寫成「全部測試通過」。** 另：`lane-legacy` 的 Q-LEG-14 已列此 gap；本節把它逐數字釘到原檔行號。

| 分母（tests + subtests） | 來源檔案（版本 / 日期） | 範圍與內容 | 逐字引文與行號（quote） | Gate 狀態 |
|---|---|---|---|---|
| **93 + 6 subtests**（另 6 條 report/guard 命令 exit 0） | `HQMCF/歷史藍圖/HQMCF-QFC_藍圖.md`（=V7 稱「BASE」；108,765 行；`f3290fb0…`） | BASE §8.4 自擷取 active manifest **28 檔**；pytest；BASE 交付回讀 | L691：「原 80+新 13 cases、6 subtests、6 reports/guards 全 exit 0…PASS_LOCAL_ONLY」；L108765：「成功在全新隔離目錄擷取 28 檔…重新執行 pytest：93 passed、6 subtests passed，並重新執行六條 report/guard 命令，全部 exit 0…HG1 維持 PASS_LOCAL_ONLY，其餘 gate 不升格。」 | HG1 PASS_LOCAL_ONLY；HG0、HG2–HG9 MISSING/BLOCKED |
| 93 的形成過程（80 → 91 → 93） | 同上 BASE（記錄於 V7 藍圖附錄） | 併 B54+BD → 80；加 QRF → 91；加 contracts → 93；皆 +6 subtests | `HQMCF-QFC V7.0-MCF_藍圖.md` L6199：「合併 B54+BD 後 80 passed, 6 subtests；加 QRF 91 passed, 6 subtests；加 contracts 93 passed, 6 subtests。」L6204：「93 passed, 6 subtests passed in 1.06s」 | 歷史本機過程紀錄 |
| **101 + 6 subtests**（另 7 條 report/guard 命令 exit 0） | `HQMCF-QFC V7.0-MCF_藍圖.md`（**V7.0-MCF RC1**；2026-12-11；117,318 行；`533c3e62…`） | V7 active manifest = **BASE 28 路徑 + 6 個新增參考檔（合計 34 檔）**；加 V7 程式（`hqmcf/mcf.py`, `tests/test_mcf.py`, `scripts/mcf_report.py`）後重跑 | L1114：「原 BASE 28 個路徑（除 CI 新增一行外 byte-identical），以及 6 個新增參考檔。」L1125? no—L412：「101 tests+6 subtests+7 commands（本機觀測）」；L3168：「測試：101 passed、6 subtests；七個報告/guard exit=0（見原輸出）。」L3175：「101 passed, 6 subtests passed in 1.12s」；L794–L795：「"local_test_count": 101,」「"local_subtests": 6,」 | 本機觀測；L407 明言「不能把本輪 101 tests 代原未閉合 gate」；正式 FAIL-CLOSED |
| 「**34 檔 / 101**」（global blueprint／字典的引用口徑） | `12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md`（V1.4-rc.1；2026-12-22）＝index 0；`12-EDD_12經統一工程解碼字典_藍圖.md`＝index 17；`E12_SWOF升級／算法函數代碼_蒸餾_討論.md`（U03）＝index 12 | 指 V7 的 34 檔 Manifest／101 tests 基線；E12 自身**沒有**跑這 101 項 | index 0 L222：「U03 L7750–7803 歷史 34/34、101/101、6 獨立數理測試及 0 失敗是該輪原樣結果；本次未重跑正式 101。」；L229：「W-Q0 凍結34檔/101 tests」；L536：「HQMCF 34 files &101 tests」；L602：「CR07 … 34/101 未本次重現」；index 17 L234/L245/L322/L530 同義（「先現有 34檔/101 tests 凍結和回歸」「34/101 未本輪重跑」）。U03 原紀錄：index 12 L7760–L7768「# 34 / 34」「# 101 / 101」「# 6」「# 0」；L7778「101 passed, 6 subtests passed in 1.40s」；L7786–L7788「與藍圖原本第 3168～3175 行記載的 V7 本機測試紀錄一致…不是全部數學命題…均已證明正確」；L8847「W00…34 檔 Manifest、101 項測試基線」；L8990「V7 現行工程檔案擷取 34/34」 | V7 本機 PASS_LOCAL_ONLY；E12 端 UNVERIFIED／未重跑 |
| **19 tests**（`Ran 19 tests in 0.233s`） | `HY-LTK/HY-LTK_藍圖_2026-12-14_rc1.md`（rc1；676,903 bytes；15,217 行） | 附錄 E：自本 MD 擷取 **8 檔** 後在空目錄重跑；`HYReferenceTests` 19 個；另有 candidate report（419 records / 419 revisions）、source locators、impact、propose、6 context views、release rejection | L15084：「從本 MD 實際擷取 8 檔（manifest byte/SHA-256 驗證成功）後於空目錄重跑…」；L15112：「Ran 19 tests in 0.233s」；L15123：「"status": "PASS_LOCAL_SHAPE_ONLY"」；L15142–L15143：「"independent_review": "MISSING", "release": "FAIL-CLOSED"」；L15216：「**最終判定：PASS_LOCAL_SHAPE_ONLY；正式發布 FAIL-CLOSED。**」 | 正式發布 FAIL-CLOSED；independent review MISSING |
| **44 tests**（`Ran 44 tests in 0.416s`） | `HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md`（rc2；1,643,451 bytes；39,968 行） | 附錄 O：rc2 active 施工檔 **17 檔**（附錄 X）；44 = 25 `test_hy_evo`（L803–L827）+ 19 `test_hy_ltk_reference`（L828–L846），即 rc2 在 rc1 19 項之上新增 25 項 evo tests（本行為逐行計數推導）；input_files 127 / unique 126；records 533 / revisions 580；stale 10 patterns | L391–L392：「"input_files": 127, "unique_input_hashes": 126」；L431–L432：「"local_test_scope": "PASS_LOCAL_CANDIDATE_SHAPE_ONLY", "local_test_count": 44,」；L849：「Ran 44 tests in 0.416s」；L865：「## 附錄 X — 唯一 rc.2 Active 施工檔案（17 檔）與擷取器」；L863：「10 個 stale 原 pattern…HA-PAT-001…010」；L369：「所有正式必要 gates 的證據未齊，正式發布 FAIL-CLOSED」 | 正式 FAIL-CLOSED；owner_ratification MISSING（L389） |

**旁證（HY closeout，非新 suite）**：
- `HQMCF/報告_CLOESOUT_HANDOFF/HY-LTK_SESSION_REPORT_2026-12-14.md` L49：「W01 基線重建…17 檔、44 tests pass、419→533 records/580 revisions、digest `dbdfd914…`、10 stale、release-check exit 2、940 spans/5 sources」。
- `…/HY-LTK_CLOSEOUT_2026-12-14.md` L21：「C2 基線與知識實體 PASS…（44 tests、533/580、10 stale、release exit 2）」。
- `…/HY-LTK_FINAL_CLOSEOUT_2026-12-14_v1.1.1.md` L11：「D1 baseline…17/44/533/580, 661/708」；L23–L25：L3 independent qualification MISSING、L4 native real use MISSING、L5 authorized release FAIL-CLOSED；L30：「750 carried CR IDs preserved; 0 closed」。（661/708 是後續 v1.1.1 W06 的 records/revisions，不是測試數；勿與 44 相加。）

### 2.1 不混用規則（summary）

1. **BASE 93+6**：`HQMCF-QFC_藍圖.md` 的 28 檔 active manifest，屬 V6.x/BASE 世代（V7 自述「BASE 28 路徑」）；本地 pytest＋6 subtests＋6 guard。
2. **V7 101+6**：`HQMCF-QFC V7.0-MCF_藍圖.md` 的 34 檔 active manifest（BASE 28 + 6 新增），V7.0-MCF RC1（2026-12-11）；本地 pytest＋6 subtests＋7 guard；≠ BASE 的 93， 也 ≠ E12 的 gate PASS。
3. **34/101**（index 0、17、12）：只是對 V7 #2 的引用／重述（U03 一輪重跑 1.40s）；E12 V1.4、12-EDD V1.4 自身**未重跑**，CR07 仍 OPEN。
4. **HY rc1 19**：rc1（2026-12-14）8 檔擷取、`PASS_LOCAL_SHAPE_ONLY`；**HY rc2 44**：rc2（2026-12-14）17 檔 active、`PASS_LOCAL_CANDIDATE_SHAPE_ONLY`、10 stale、533/580。兩者都 `release FAIL-CLOSED`、外部 L3–L5 MISSING；且 rc2 自述不可把 rc1「無 stale」分母用於 rc2（rc2 L373）。
5. 本 session 自己的 fixture（V1.4 全域 8 tests、12-EDD 7 tests、V5.5 25、V4.0 28、V1.3 512 組）是**另一批** E12/AES 本地測試，更不可與 legacy HQMCF/HY 分母混算（LB-E023、E028、E043、E110、E120；index 0 L463–L475；index 17 L472–L485）。

---

## 3) AIF 上位地位：AIF 提案 → E10 V1.3/V1.4 降格 → 最高位 SUNF-VNMCE V2.0-HMGF 已收斂名稱

### 3.1 AIF 討論（index 3，2026-12-15/16）：曾是「上位名稱」候選

- index 3 L2651：「Relational-Native × Value-Native × Field-Centric Autonomous Intelligence Fabric 是否適合統攝全體？ | **成立。** 適合作為統一架構的核心設計典範與上位名稱。」（LB-E067）
- index 3 L2810–L2813：「核心架構名稱 | Autonomous Intelligence Fabric；簡稱 | AIF；設計典範 | Relational-Native × Value-Native × Field-Centric…」（LB-E069）
- index 3 L7187：「我的最終定案建議，是保留 Autonomous Intelligence Fabric（AIF）作為統一上位架構名稱，並正式將 World-Self Coupled Federated Model Fabric 提升為 Ψ 的核心承載規格。」（LB-E072）
- 但 index 3 L7130–L7132 自陳全部係未核准候選、未改 GitHub、未部署（LB-E071）。

### 3.2 E10 V1.3-rc.1（index 2，2026-12-16）：把 AIF 降為「多視角規格」，且否定萬倍效能/MERA

- index 2 L6833–L6837：「其中 AIF 與 E10-SUNF 的總體架構責任存在高度重疊。因此，**不推薦將 AIF 建立為 SUNF 的上級架構**，也不推薦 SUNF 與 AIF 各自發展獨立產品。**推薦將 AIF 吸收為 E10-SUNF 的自主智慧架構視角**，將 RPDF／RPEP 納入 VNMCE 的原生運行規格。」（LB-E065）
- index 2 L7502：「| LB01 | AIF 與 SUNF 重複總體架構 | AIF 降為多視角規格 |」（LB-E058 系列，新引）
- index 2 L7599：「| E10-ADR-021 | AIF 作為 SUNF 多視角規格 |」
- index 2 L6987：「AIF 附件本身也已否定萬倍效能及完整 MERA 實現的證據充分性。」（LB-E066）
- index 2 L7126：「不因 AIF、SLF 或《周易》的加入而將 E10 改稱 E11、E12。」（LB-E064；此命題其後被 E12 命名取代，但反映 V1.3 對 AIF 的定位：只是支援性視角，不是改名依據。）

### 3.3 E12 / V1.4 全域藍圖（index 0，2026-12-22）：主文未採納 AIF，只列 Missing／CR03

- index 0 L42：「|Autonomous Intelligence Fabric（AIF）_討論.md|歷史 normative/support 待核|…|Missing|CR01/03/04/12/17|」（LB-E003 範圍外，新引）
- index 0 L52：「基線 P20 L7–36 曾清點的 AIF、VNMCE V5.6-RPDF×RPEP、三易逆向重構、古代典籍AI架構轉譯_GOOGLE 四份原件本次未直接掛載：MISSING…」
- index 0 L598：「|CR03|全歷史逐原子來源/語義/body coverage 不足；舊 AIF/RPDF/三易/Google等原件缺|…」
- index 0 主文 L1–L812 無其他 AIF 內容（全文檢索），即 V1.4-rc.1 的自有規格（R01–R15、E12-ADR-01–14、W00–W10）**未把 AIF 寫入任何職責**。

### 3.4 最高位《SUNF-VNMCE V2.0-HMGF_討論》（`source/SUNF-VNMCE V2.0-HMGF_討論.md`，649,485 bytes，15,118 行）：名稱已收斂

**（a）全文 AIF 只出現 1 次，且是被納入 MHC，不再是上位名稱：**

- L12017–L12022 對照表：「| 原有架構 | 既有責任 | HMGF 整合方向 | … | AIF | 多視角自主智慧 | MHC 統一運算本體 |」（唯一以「AIF」字樣出現之列；其他 `AIF` 命中為 `RustyAIFW` 專案名 L9337–L9352，與 AIF 無關。）

**（b）正式系統名保留 SUNF-VNMCE；下一代候選架構命名為 SUNF-VNMCE V2.0-HMGF：**

- L11995–L12007：「## 1.3 建議的新版本定位 / 建議保留 SUNF-VNMCE 的正式系統名稱，將下一代候選架構命名為： / **SUNF-VNMCE V2.0-HMGF** / **Holonic Manifold Native Architecture** / 流形全子原生運算架構。 / 不另外建立 SUNF、HMGF、MHC 三套彼此競爭的 Runtime。 / …」
- L11985–L11993 責任分工：「VNMCE | 元生成、共同價值與治理；SUNF | 全域運算生態及原生運行；HMGF | 全尺度自治運算組織及組合原理；MHC | 具現的局部運算單元；HQMCF-QFC | 多尺度正逆向運算能力；12-EDD × CTFE | 知識、數學、算法及能力資產生產；AES | 原生工程施工及治理工具鏈」。
- L7655–L7671（HMGF V1.0 首次提出）：「# HMGF V1.0 / **Holonic Meta-Generative Fabric** / 全尺度 Holon 元級生成與自治運算織構」；L7671：「HMGF 是候選的統一架構視角，不建議因此再新增一個與 AES、SWNF、SUNF、VNMCE 競爭控制權的 Runtime。」
- L10506：「**HMGF V2.0 - Holonic Manifold Generative Fabric（流形全子元級生成運算織構）。**」；L10510 先提「HMC - Holonic Manifold Cell」，隨即在 L10575–L10581 更正：「其中第 30 輪已將 Manifold、Holon、Cell…提出正式名稱 **Manifold Holon Cell（MHC）**。…這項原始資料使第一部提出的 HMC 命名需要進行相容性修正。**本報告後續統一沿用既有 MHC（Manifold Holon Cell），不另外建立 HMC 基本物件。** HMGF V2.0 則保留為本次整合架構的候選版本名稱。」
- L13549–L13551：「**MHC - Manifold Holon Cell，流形全子胞腔。** MHC 是共同運算契約族…」；L14836–L14837：「| AD01 | SUNF 原生 HMGF 化 | / | AD02 | MHC 統一運算本體 |」。
- L15037–L15043（第二十九篇最終工程定義）：「**SUNF-VNMCE V2.0-HMGF - Holonic Manifold Native Architecture** 是一套以 VNMCE 為共同元規律及價值治理，以 SUNF 為語意宇宙原生運算織構，以 HMGF 為跨尺度生成與組合架構，以 MHC 為共同運算契約，以 HQMCF-QFC 為正逆向因果及多尺度運算能力，並以 12-EDD × E12-CTFE × HY-LTK × AES 為科研、能力生產及工程施工工具鏈的受治理自治運算生態。」

**（c）但這是候選建議、非 Owner 正式批准，正式產品資格 HOLD：**

- L15009–L15011：「本方案自行提出的版本名稱、十六項資料契約、四十八個 AFC 入口、二十四項不變量、十六項工作包、九階段遷移及二十個 ADR Domain，均屬**候選工程設計，尚未取得 Owner 正式批准**。本輪未修改任何正式專案文件、儲存庫、Kernel、Oracle 或既有 ADR。」
- L15015「研究完整性 LIMITED」、L15019–L15027「架構選型 RECOMMENDED／工程方案 CANDIDATE」、L15031–L15033「正式產品資格 HOLD」。
- L14976、L14999–L15001：此討論以 CKRS-0.6.0 技能規範與平台研究能力為之，`ckrs.py` UNAVAILABLE、CKRS 原生 JIT/Evidence Verify 等 NOT_RUN；平台資料不得冒充 CKRS VERIFIED。
- 另：第 2 順位《E12-CRE V2.0 x E12-KAF_討論》（3,692 行）全文檢索 `AIF/HMGF/Holonic Manifold/MHC` 命中為 **0**——名稱收斂僅見於第 1 順位 V2.0-HMGF 討論。

### 3.5 名稱收斂結論（可直接寫入總報告）

1. **正名為 SUNF-VNMCE**：最高位 V2.0-HMGF 討論明言「保留 SUNF-VNMCE 的正式系統名稱」，未採用 AIF 作系統名。
2. **下一代架構名為 SUNF-VNMCE V2.0-HMGF - Holonic Manifold Native Architecture**（候選）；HMGF＝「全尺度自治運算組織及組合原理」，MHC（Manifold Holon Cell）＝「具現的局部運算單元／統一運算本體」。
3. **AIF 的最終地位**：在 V1.3 被降為「E10-SUNF 的自主智慧架構視角／多視角規格（E10-ADR-021）」；V1.4 主文未採納（列 Missing/CR03）；V2.0-HMGF 討論僅以「AIF｜多視角自主智慧｜MHC 統一運算本體」一列收編為 MHC 視角。**AIF 不是上位名稱，也未成為任何 Runtime。**
4. 法位：名稱收斂是最高位討論的「建議／RECOMMENDED」與「候選工程設計」，**尚未 Owner 批准、正式產品 HOLD**；但作為「最新最高位是否已收斂名稱」之問題，答案是：**已收斂至 SUNF-VNMCE V2.0-HMGF（Holonic Manifold Native Architecture），AIF 僅保留為被 MHC 吸收的多視角概念**。

---

## 4. 更新之定位摘要（與既有 lane-blueprints 證據對應）

| 編號 | 新定位 | 依據 claim IDs（既有）／新增引用 |
|---|---|---|
| G-01 | 65 實體／64 unique = plan 64／35,128,846 唯一內容；差額為 nested 全域藍圖副本 1,413,974 bytes（created 2026-12-24） | 新增：plan L19/66/152、dedup L2–10/L12–18、inventory L5–6/L8–13/L120–125；既有 LB-E026、E003、E030 |
| G-02 | BASE 93+6（28 檔）；V7 101+6（34 檔＝28+6）；34/101 為對 V7 之引用，E12 未重跑 | 新增：BASE L691/L108765、V7 L1114/L3168/L3175/L794–795/L412/L6199；既有 LB-E017、E040、E043 |
| G-03 | HY rc1 19 tests（8 檔）；HY rc2 44 tests（17 檔；25 evo + 19 ref）；皆 FAIL-CLOSED | 新增：rc1 L15084/L15112/L15123/L15142–15143/L15216；rc2 L391–392/L431–432/L849/L865/L863/L369；handoff L49/L21/L11 |
| G-04 | AIF：討論提案 → V1.3 降為視角（LB01、E10-ADR-021）→ V1.4 僅列 Missing → V2.0-HMGF 收斂為 SUNF-VNMCE V2.0-HMGF；AIF 只以「多視角自主智慧」一列被 MHC 吸收 | 既有 LB-E067、E069、E072、E065、E066、E064、E003、E071、E023；新增：index 2 L7502/L7599、index 0 L42/L52/L598、V2.0-HMGF L7655–L7671/L10575–L10581/L11985–L12007/L12022/L13549–L13551/L14836–L14837/L15009–L15043 |

**未修改之界限**：本檔僅補充定位，未把任何候選升格為核准；AIF/V2.0-HMGF 名稱收斂仍屬 `RECOMMENDED / CANDIDATE / HOLD`；legacy 各套件測試仍屬各自版本的 `PASS_LOCAL_ONLY`，不是 production 驗收。本檔未重跑任何測試、未新增外部檢索、未修改來源或其他目錄檔案。
