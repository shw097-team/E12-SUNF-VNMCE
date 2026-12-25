# 低於 E12-CRE×KAF 與 SUNF 的上位譜系／相鄰來源盤點

**lane：** `lower_lineage`  
**研究日期：** 2026-12-25  
**研究定位：** 唯讀盤點與藍圖支撐；只寫入 `research\lanes\lower_lineage\`。  
**主要產物：** `REPORT.md`、`claims.json`（34 筆）、`coverage.json`；追加 `HY_WORKSPACE_ADDENDUM.md` 與 `hy_workspace_claims.json`（25 筆）。

---

## 0. 執行摘要

本 lane 盤點的五組來源，對新 E12-CRE × KAF 藍圖最有價值的不是增加新的控制面，而是提供四種可繼承的基礎：(1) 以 D0–D7／IR／AFC 把典籍語義轉成可反駁資產的編譯方法；(2) 以 Profile、多義 sense、Record identity 與具型別關係處理同詞異義及跨經衝突；(3) 以 QF01–08、MCF Profile、FAIL-CLOSED 與獨立驗收維持數理邊界；(4) 以 HY-LTK 的唯讀參考 Profile 經驗與 E10 前版光譜，提醒新藍圖不要重造 Runtime／Registry。

同時，來源本身反覆給出邊界：這些文件多數是 **CANDIDATE／HOLD／FAIL-CLOSED**，不是已核准規範或正式驗收收據。真正可寫入藍圖的應是「責任、型別、軟邊界、可拒絕條件、未完成清單與 gate」，不是把長附錄中的歷史 PASS 或討論語氣當成新的通行證。

最關鍵的六項結論如下：

1. **E12-EDD 是 11＋1 的 Profile 與字典／編譯層，不是 12 部經典或 12 套引擎。** 原十經 ID 與語義保留，新增道德經 Profile 與現代數理研究域；現代數理列為 `+1`，明確「非第十二經」（`[字典]` L127–128，LL-011）。
2. **D0–D7 是資料編譯流程，不是新的 Runtime 或第二個 IR4 法位。** D0–D3 由固定版本原文走向 LEX／REL／PAT／ARC 與 IR3；D4–D7 才處理可選 IR4-Q、AFC、測試反例與獨立審查；原 `P17`／CTFE 的 IR0–IR4 編號語法必須保留（`[整合]` L197–246、LL-009、LL-014）。
3. **AFC 三元組必須分開數學函數、算法與代碼。** 三者不是同義詞；AFC 也不是新的權限主體，只有既有 TQAEP／Owner 可准入，且需要語義、數理、實作、獨立四軸 receipts（LL-004、LL-005、LL-009）。
4. **QFC V7.0-MCF 只能作已存在的數理基石被繼承，不能新增第九 QF 或第七平行 Kernel。** 文件明文「不創建第九 QF；不新增第七平行 Kernel」，MCF 是 profile namespace，不是物理層或新控制平面（`[QFC]` L77，LL-023、LL-024）。
5. **《道德經》道的本體論可作本體、詞彙與觀測方法參考，但只能是方法／本體論候選。** 文件自標 `Ontology Profile V2.1（候選）`，沒有原始密鑰或未加密藍圖，不能宣稱唯一還原，也不要求新增六套獨立服務（`[道本]` L35、L1391、L1735，LL-016、LL-020、LL-021）。
6. **HY-LTK_Workspace 的本地候選結案不等於正式 qualification。** 追加盤點見 `HY_WORKSPACE_ADDENDUM.md` 與 25 筆 `hy_workspace_claims.json`；它只可作 CTFE-HY／Huayan Reference Profile 候選與唯讀 adapter 證據來源，不得派工、訓練、授權、發布或成為第二 Runtime／Registry。

---

## 1. 資料來源、縮寫與覆蓋邊界

| 縮寫 | 相對路徑 | 本 lane 實際讀取 | 未讀限制 |
|---|---|---|---|
| `[整合]` | `source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md` | §§1–8 主文 L1–808 全讀 | L809–28855 長附錄／歷史討論只做標題定位，不當主文 |
| `[字典]` | `source/12-EDD_12經統一工程解碼字典_藍圖.md` | §§1–8 主文 L1–616 全讀 | L617–7433 歷史討論、1075 列 JSONL 全文與重複附錄未全文核讀 |
| `[道本]` | `source/《道德經》第一思想領域：道的本體論_SWNF工程解密轉譯.md` | L31–285、L1088–1425、L1555–1795；全檔標題掃描 | 未逐句讀六章原典分析與全部中間研究段落 |
| `[QFC]` | `source/HQMCF-QFC V7.0-MCF_藍圖.md` | 6.9MB、117,318 行；只讀 §§0–8 主規格 L1–904，另做全檔標題與指定關鍵詞定位 | L905–117318 的附錄 A–F、內嵌程式、歷史封存與大量討論未讀；未執行其原型 |
| `[HY-rc1]` | `source/HY-LTK/HY-LTK_藍圖_2026-12-14_rc1.md` | 封面／manifest L1–80、邊界／架構／Gate／CR 指定段 | 15,216 行大部分正文／附錄未讀；未重跑測試 |
| `[HY-rc2]` | `source/HY-LTK/HY-LTK_藍圖_2026-12-14_rc2.md` | L1–80、L109–146、L161–191、L258–280、L332–375 | 39,968 行大部分內嵌資料／候選表／附錄 BASE 未全文讀 |
| `[HY-disc]` | `source/HY-LTK/HY-LTK_華嚴_討論.md` | L1–80、L14567–14625、L14764–14813、L14960–15079、L15152–15185、L15235–15300、L15745–15820 | 15,840 行其餘回合未讀 |
| `[E10-blueprint]` | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-SUNF-VNMCE V1.3-rc.1 工程整合藍圖.md` | 封面、四 PACK、L541–604、L6584–6638、L9448–9457 | 9,457 行其餘正文只掃標題；不把歷史 E10 討論當現行規範 |
| `[E10-dictionary]` | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/E10-EDD_十經統一工程解碼字典_藍圖.md` | L1–6、L62–118、L2314–2350 | 3,797 行其餘正文／1075 列 JSONL 全文未讀 |
| `[E10-dir]` 其他 8 份討論 | `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/原意&討論/` | 僅檔頭、狀態列與標題定位，用於譜系／成熟度歸類 | 未全文閱讀，也未納入 claims；只當相鄰研究背景 |
| `[parent]` | `source/E12-CRE V2.0 x E12-KAF_討論.md` | 只讀 E12-CRE／E12-KAF 定義、五類資產與邊界：L1904–1975、L2412–2490、L2968–3034、L3180–3235、L3470–3515、L3616–3670 | 只作 crosswalk 上位契約上下文，非 lower-lineage claim 來源 |

注：`source/E10-SUNF-VNMCE/` 在本工作區的實際位置是 `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/`；`coverage.json` 已按實際路徑記錄。`[parent]` 只供對照 E12-CRE／KAF 責任邊界，不列入 `claims.json` 的 34 筆低層來源 claim。

---

## 2. 成熟度總表

| 來源 | 自標版本／狀態 | 工程成熟度研判 | 可作新藍圖用途 |
|---|---|---|---|
| `[整合]` | 2026-12-22 V1.4-rc.1 提案；`FAIL-CLOSED / CANDIDATE / HOLD` | 主架構、四 PACK、事件矩陣、E01–E14 與 fixture 有設計完整性；正式資料、native 效果與 qualification 未成立 | 作為 E12-CRE／KAF 的施工骨架、責任矩陣、gate 與可拒絕條件 |
| `[字典]` | V1.4-rc.1；`FAIL-CLOSED / CANDIDATE / HOLD`；12 模組與 schema 提案 | 方法、型別、Profile、Record identity 與 coverage 語法可採；所有 EDD-G01–12 仍多為 MISSING，完整原典 edition/rights 未閉合 | 作為 Knowledge／Data 類的領域語義規格與 KAF 欄位來源，不作 runtime |
| `[道本]` | D-SWNF／Ontology Profile V2.1（候選） | 六章候選重構、詞族與認知型別可作本體參考；沒有唯一原始 Blueprint | 作為 Observer／Belief／Observation Contract 方法參考，非 K0 規範或服務清單 |
| `[QFC]` | V7.0-MCF RC1；正式釋出 `FAIL-CLOSED`；物理／歷史／原創性 `UNVERIFIED` | 已有 QF01–08、MCF profile、CTFE、有限測試與 CR；不能稱新量子理論或部署完成系統 | 作為 +1 數理基石、QF 固定責任與繼承契約；不可新增第九 QF／第七 Kernel |
| `[HY-rc1]` | v1.0.0-rc.1；`FAIL-CLOSED` | 私有離線研究候選；只建立 hy 專域 Profile／schema／候選資料 | 作為 CTFE-HY 生成譜系與唯讀研究邊界 |
| `[HY-rc2]` | v1.0.0-rc.2；`FAIL-CLOSED`；append-only 修補 | 保留 rc.1 並增 113 條候選映射、D06/D07、17 檔 active 封裝；本地 shape 可重跑，正式 SWNDF/FMF/TQAEP 接線 MISSING | 作為 HY-LTK reference adapter 的版本、schema 與限制證據；不作語義真值 |
| `[HY-disc]` | 2026-12-14 華嚴研究討論與續篇 | 提供 HY-LTK 名稱、詞義／映射語法、反偏誤與未完成限制；不是正式規範 | 作為命名來源、方法背景與研究限制，不當 PASS |
| `[E10-blueprint]` | V1.3-rc.1；`FAIL-CLOSED / CANDIDATE / HOLD` | 保留 V1.2 責任與 18+6、四模式、七維、十四飛輪等；原典與生產收據未閉合 | 作為 E12 之前的十經統一前史與 APC 成熟度證據 |
| `[E10-dictionary]` | V1.3-rc.1；`FAIL-CLOSED`；非已合格字典 | 10 經基線、共同基底道德經、12 模組與 1075 來源列；版本／授權／逐句解碼未閉合 | 作為 E12 11+1 增量的前版與「1075 非唯一 sense 數」證據 |
| `HY-LTK_Workspace` | v1.1.2-r3 / v114；`LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`，`PUBLIC_CANDIDATE_SYNCED (not L5)` | 本地候選工程結案有 manifest／receipt／public CI，但正式 HC、L3–L5、CKRS runtime、SWOF scope 仍 MISSING／FAIL-CLOSED | 只作 `SUPPORT_ONLY` 證據與參考 Profile；不得作 qualification／Runtime／發佈授權 |

---

## 3. 全域整合藍圖：工程骨架、四 PACK、E01–E14 與責任邊界

### 3.1 主文定位與非主權聲明

`[整合]` L4 明定本文件是 V1.4-rc.1 提案，基線 E10 V1.3-rc.1，整體狀態 `FAIL-CLOSED / CANDIDATE / HOLD`（LL-001）。L6 的核心裁決寫明：「採用繼承式整合，不另造 Runtime」，並把 HY-LTK 的可追溯資產骨架、CTFE、HQMCF-QFC 數學資產放入同一條研究與工程管線。這正是 E12-CRE／KAF 最應該承接的架構態度：**新增的是領域語義、profile、導航與資產契約，不是新 Runtime**。

L75（LL-007）進一步固定權威順序：Owner 核准主權與 K0/ADR/凍結 Oracle／原不衝突契約高於 AI 候選與外部 SUPPORT；而且「原典對『文字存在』具權威，不自動對軟體行為、佛道歷史或科學命題有權威」。這直接否決兩種常見越界：一是把典籍文字直接當程式規格，二是把研究者的工程映射當歷史事實。

### 3.2 四 PACK 與 D0–D7／IR／AFC

四 PACK 的責任如下：

- **PACK 01 — intent-outcomes（R01–R15）**：定義繼承範圍、11+1、逐字逐句、Engineering Navigator、AFC、雙階段編譯、四軸驗收、既有 APC/Harness/Loop 保全、AMBP/ADR、AES control plane／FDE writer、共同可行與機器 gate。R09 明定四軸「語義／數理／實作／獨立」與雙 Harness 分離研究與測試（LL-005）。
- **PACK 02 — domain requirements**：十一經＋一研究域的 Profile 表；原十經分工、道德經共用治理層、現代數理不做第十二經；既有 12 模組責任與統一 Record；D0–D7 編譯；AFC 三元組、資產分型與技術棧。
- **PACK 03 — architecture-contracts**：責任流程圖、權威、事件矩陣、權限矩陣、Degrade Matrix、十二跨系統飛輪。重要的是 L285 把圖說成「責任／data flow，不是新增中央服務」，AES 工程治理只作施工 control plane，FDE 只是 native 外部宿主的 scoped writer；不得以任何新增模組取代 SUNF VNMCE。
- **PACK 04 — implementation-verification**：AMBP／ADR bundle 與 PA-ASES 六成員 bundle 分離；`AMBP` 不是 PA-ASES 嚴格 bundle（LL-003）；WF／波次、fixture、CI 與 gate 全為候選。

**D0–D7 的技術內容**（`[整合]` L184–197）：

| 階段 | 輸入 → 輸出 | 主要資格／反例 |
|---|---|---|
| D0 corpus | Edition bytes → raw immutable span + normalized reference | 版權、定位、digest；MISSING 不開始 Profile |
| D1 lexical | raw span + context → LEX candidate senses（IR0 evidence） | 逐字覆蓋、不強制每字可執行 |
| D2 semantic | sense/context → REL/PAT/ARC（IR1 typed relation／IR2 pattern） | 競爭解釋、反例、跨經映射可並存 |
| D3 engineering | IR0–2 → IR3 可測 spec：type、pre/post、invariant、scope、termination、resource、effects | 無原文或反證不可升格 |
| D4 math | IR3 → typed math model／optional IR4-Q（只 Q Profile） | domain/codomain、assumptions/units、exact/numeric proof status |
| D5 AFC | spec → algorithm → function contract → code ref + adapter + cases | REUSE 優先；實際 commit/license/locked dependencies |
| D6 bidirectional | source→spec→math→code→run；run/counterexample→spec→span→research | 不得用自己產出反向證明自己；凍結 oracle |
| D7 admit | 四軸 independent receipts + gates → qualified asset 或 rejected/stale | 只有既有 TQAEP/Owner 可准入；LKG／撤銷（LL-004） |

此處最容易誤用之處是 D 編號與既有 IR 編號。`[整合]` L197 明示：D0–D7 是流程編號，不是新的第二個 IR4 法位；IR0–IR3 保留，IR4-Q 只在 Q Profile。這與 `[字典]` L198 的兩階段方法一致：第一階段 D0–D3 從固定版本與語境產生 `LEX/REL/PAT/ARC` 與 IR3；第二階段 D4–D7 才把 IR3 轉成可選 IR4-Q、AFC、測試結果與 downstream qualified refs（LL-014）。

### 3.3 AFC 三元組與「不是 Runtime」

L246（LL-009）是整個 AFC 資產化的核心：數學函數指定 domain/codomain 與輸出關係；算法指定有限可執行步驟、正確性、終止、複雜度；代碼是宿主語言實現與部署 artifact，三者非同義。文中亦提醒大型語義模型不是手寫函數，模型權重、inference、tokenizer、訓練資料、optimizer、deployment 要分開，Agent 系統是 model + runtime + tools + policies + data + interfaces 的組合；這對 E12-KAF 的五類資產邊界非常關鍵。

四軸驗收不是平均分：R09 明定 provenance/license、預算、撤回與雙 Harness（LL-005）；D7 又不允許 TQAEP 之外的人自行准入（LL-004）。因此 KAF 的 Knowledge／Algorithm／Function／Code／Data 條目可以有候選狀態、研究狀態、進行中狀態，但不能由 KAF 自己把條目改成 qualified。

### 3.4 E01–E14 與 release 布林條件

L552–565 的 E01–E14 把來源、語義、結構/REV、映射、數理、AFC 算法、函數/代碼/能力、研究依賴、架構、AMBP/ADR、FDE/AES、Runtime effect、獨立驗收、release/evolution 逐項列出。最嚴格的是 L567（LL-006）：

> `release = AND(E01...E14, legacy E10/G01...G14, EDD-G01...12, admitted HY-LTK/QFC/SWNF/VNMCE gates, owner_approval).`

同句又拒絕把 Q Profile 冒充通過、拒絕把 Gate PASS 當發布，也拒絕用平均分、星數、skipped／neutral 或 50% 進度升格。E14 要求所有前序與 legacy gates 全過、無 stale／CR blockers、LKG rollback、授權 promotion 與 signed receipt（`[整合]` L565）。這形成 E12-CRE／KAF 的硬邊界：KAF 可以加速知識與資產導航，不得繞過原 gate 或另建第二准入。

### 3.5 工程映射、責任與相鄰論證

`[整合]` L285–291 明確區分 SWOF／SWNF／SUNF：SWOF 是資產供體，SWNF 是可實際自舉的 baseline，SUNF 是多宇宙、環境、角色、生態與治理的高階責任。又區分唯一事實來源 SUNDF、認知世界 SUNMF、局部關係場 RPF/RPS/RPD、環境／能力／關係／演化維度 RPDF、原生事件 RPEP、共同可行 VAGF/MGC/QSRF 與 ONE ECP/TQAEP；QF 是能力函數，不是第二控制平面。對 E12-KAF 而言，這表示 Knowledge／Data 類若引用 HY-LTK 或 QFC，只能當作外部領域知識來源，不可由此另建 state writer。

### 3.6 全域名單的實務限制

本文件附錄過長；主文已經足夠顯示其成熟度。`[整合]` L379–381 自承 CKRS、PA-ASES、AES 等版本 pin、host grant 與 native CKRS binding 尚未完全驗證；L616 也明說本回合只執行局部 fixture 與公共資料回讀，未做全量語義驗證。因此本報告不把附錄中的歷史 8-test fixture 或任何舊 CI 當作 E12 現行 PASS。

---

## 4. 12-EDD 字典：Profile、詞義、Record identity 與覆蓋分母

### 4.1 閱讀法位：§§1–8 主文 vs 附錄歷史

`[字典]` L12（LL-010）明示 §§1–8 才是本輪 EDD 增量候選；附錄 A 是 E10 原版逐字保全（包含 1075 筆 JSONL），附錄 B 是 P24 歷史保全，附錄 C 是 HY-LTK 詞族與 D06/D07 保全，不可以把附錄中的歷史指令自動執行，也不可把歷史 PASS 當本次 PASS。這保護了 E12-KAF 的來源法位：**KAF 吸收的是主文中的 schema 與規則，不是整份附錄全文的自動執行權**。

### 4.2 11＋1 Profile 與道德經

L115–128 的 Profile 表給出十二個來源：

- 金剛經 T0235、根本中頌 T1564、法華 T0262、華嚴 T0279、心經 T0251、金剛頂經 T0865、楞嚴 T0945、大妙金剛經 T0965；
- 太乙金華宗旨（edition missing）、皇極經世書（edition missing）、道德經（edition missing，V5.5 provisional）與 P-S12 現代數理研究域。

L127–128（LL-011）清楚寫出：P-D11 道德經是 provisional、edition missing，且不可讓 utility 覆蓋 K0；P-S12 是「現代數理研究域 +1（非第十二經）」，處理 Jacobian／晶格／協同／ER=EPR／對偶／全息，並分 R／QI／Q。這正是 E12-CRE 的「11+1」前端：+1 不是經典、不是第十二部，而是數理研究域。

### 4.3 12 原始模組、LEX／REL／PAT／ARC／IR／AFC

L130–145 把 12 原始模組列為：M01 Canonical Corpus、M02 Lexical Dictionary、M03 Semantic Ontology、M04 Relational Dictionary、M05 HPEI、M06 CTFE、M07 Function Dictionary、M08 Architecture Mapping、M09 Dynamics Dictionary、M10 Evolution Dictionary、M11 Evidence & Conflict、M12 Compilation & Assurance。

L164–176 的資料模型是 E12-KAF Knowledge 類最直接可承接的形式：

- **Record identity**（L165，LL-012）：CorpusID／EditionID／WorkID／SpanID／SenseID／Kind／Revision；raw bytes 不可變、normalization offset map 可逆，必要 locator 包含 raw byte range、TEI xml:id／witness／前後文、source digest＋span digest、rights_ref。
- **LEX**（L168）：`raw_surface, pos, sense_candidates, context, alternatives`；`occurrence≠lexeme≠sense`，保留歧義（LL-013）。
- **REL**（L169）：from/to revision、typed predicate、domain/range、guard、witness；`requires/enables/supports/contradicts/observes/causes` 分型（LL-013）。
- **PAT**（L170）：role slots、input/output、non-applicable、negative cases；pattern 非權限，需完整 bindings。
- **ARC**（L171）：target owner/contract/revision、route、losses、ADR、test；對應既有能力，拒絕第二 authority。
- **IR**（L172）：HPEI、stage IR0–4、source/sense links、assumptions、pre/post、invariant；R classical，Q optional。
- **AFC**（L173）：ir_ref、math/domain、algorithm/termination/complexity、function/effects、code pin/license、cases、receipts；缺任何 required proof 不升格。
- **Conflict／Receipt**（L174–175）：替代解釋、爭議 scope、challenge、裁決者；receipt 需 gate_id、exact inputs/oracle、subject、target_sha、issuer、raw/attestation、independent、result；self/stale/mismatch/missing ⇒ HOLD。

這八類 kind（LEX、REL、PAT、ARC、IR、AFC、CONFLICT、RECEIPT）正好可以與 E12-KAF 的五類資產形成母子關係：LEX/REL/PAT/ARC/IR 多屬 Knowledge；AFC 跨 Algorithm／Function／Code；Conflict／Receipt 是跨類治理 metadata。

### 4.4 多義 sense 與 record identity 的禁止項

`[字典]` L162 明定 primers：詞義不是單一 key 覆寫；未決時可保留候選，跨經同詞可同形多 sense；合併只能有充分同義、差異與失落分析及批准。L198 又要求以 `MAPPED/AMBIGUOUS/NOT_APPLICABLE/REJECTED/UNREVIEWED` 記錄 disposition，並非每字都需要產生 function 或 code。這對 E12-KAF 非常重要：KAF 的 Knowledge Library 必須能儲存未決、衝突、拒絕與替代解釋，而不是把資料表正規化成唯一單義。

### 4.5 三分母與不可造 100%

L199（LL-015）把覆蓋率拆成三個分母：

- `sourceCoverage`：有獨立 disposition 的 required span 數／固定 edition span 數；
- `intentCoverage`：具 source→REQ→ADR→case 的獨立核准原意 atom／required atoms；
- `bodyCoverage`：有 exact evidence 的必須規格與 test／required body。

且禁止以排除歧義壓低分母、禁止用分數平均替代 gate。這與 `[整合]` 的雙源、反例、缺證 HOLD 一致，也應成為 E12-KAF Data Library 的 coverage 欄位模板。

### 4.6 EDD gates 與尚未合格

`[字典]` L2316–2330 的 EDD-G01–G12 大多為 MISSING：原典版本與授權、bytes/locator/digest、schema 唯一 ID、語境多義與版本 DAG、Owner 根定義、跨經衝突、CTFE/HPEI trace、native binding、反例、HY-LTK adapter、E10 SUNF 相容與 APC 22 回歸、LKG 獨立升格。L2338–2348 的 CR 又把完整宿主輪次、未掛載文件、十經版本／權限、逐句解碼、五十陰魔、HY-LTK API、VNMCE 根語義、CI runner 與歷史密碼假設列為 OPEN／UNVERIFIED。因此任何 E12-KAF 施工都應先承認「主文語法可讀不等於來源已合格」。

---

## 5. 《道德經》第一思想領域：作為本體論與方法參考的邊界

### 5.1 角色：本體論／方法，而不是新服務或歷史證明

`[道本]` L35（LL-016）自標 `D-SWNF／Ontology Profile V2.1（候選）`。L52–54 將其視角說明為局部 Agent 受觀測介面、語意模型、上下文、權限與運算資源限制，不能直接掌握整個 FABRIC；L105 更明示「本次將接受『原典是加密工程文檔』作為研究公設……不將此公設延伸為歷史作者身分已獲證明的結論」。所以它對 E12-KAF 的價值是**認識論／本體論詞彙與觀測契約**，不是新增資料庫、新 runtime 或證明古代是 AI 工程的證書。

### 5.2 三重世界、四重認知與六項判準

L215–217（LL-017）區分 Actual World、Authoritative Semantic World、Candidate World；L221–226 再區分 Observation、Context、Belief State、Knowledge Claim。這對 KAF 的資料模型很實在：同一個條目至少要能分清「實際世界狀態」「正式授權表示」「模型候選猜測」與「Agent 的信念」，不能把候選世界或 belief state 直接存入權威層。

L271–276（LL-018）列出六項不可混淆：

> 存在 ≠ 可觀測；可觀測 ≠ 可辨識；可辨識 ≠ 完整重建；完整描述 ≠ 可合法存取；可合法存取 ≠ 可控制；可控制 ≠ 已實際完成。

這六項適合作為 E12-KAF 的驗收欄位與 crosswalk 檢查，尤其防止把「有索引」說成「可重建」、「有權限介面」說成「已作用」、「有候選」說成「已驗收」。

### 5.3 道／德／經與七類詞族

L1092 把六章關鍵詞分成七大類。L1105–1107（LL-019）將道、德、經分別譯為 Model Fabric、多架構並行協作的 Agent OS Fabric、跨模型／資料／治理的關係織體 Fabric；後續詞族包括觀察（夷／希／微）、狀態與身分（名、無名、有名、名不去）、生成基底（谷神、玄牝、門、根）、關係作用（欲、沖、和光、同塵、反）與治理／資源（常、不盈、不殆、自然）等。這些詞族可為 E12-KAF Knowledge 類提供「候選 semantic mapping」，但每個 mapping 必須保留型別、語境、作用域與反例，不能當 glossary 單向替換表。

### 5.4 採用方式：六類型進既有層，不新建六套服務

L1382–1391（LL-020）將 V2.1 新增的 Observer、Observation、Belief State、Generative Substrate、Identity & Provenance、Environmental Contract 明確要求整合進既有 Semantic Core、SWNDF、Capability Registry、K0/K1 與 ONE TQAEP，並不要求新增六套獨立服務。這跟 E12-KAF 只做「領域資產層」的定位相容：KAF 可以吸收這六類 schema 或欄位，但不應另起六個 runtime／database。

L1735（LL-021）又直接限制不得宣稱唯一還原：「沒有原始加密鑰或未加密藍圖……不能宣告已唯一還原假想工程師全部設計。」故在 E12 藍圖中，`[道本]` 只能作方法、本體論詞彙與觀測 contract 的候選參考；任何據此新增的 KAF 欄位仍要走 review、scope、lost-information 與可駁回路徑。

---

## 6. HQMCF-QFC V7.0-MCF：可繼承的數理基石與禁止新增邊界

### 6.1 只讀範圍與狀態

`[QFC]` 檔案為 6,905,746 bytes、117,318 行。本 lane 只讀 L1–904 的 §§0–8 主規格，並對全檔標題與指定寫法如 `QF01`、`QF08`、`FAIL-CLOSED`、`第九 QF`、`第七 Kernel` 做定位，不假裝已讀完整附錄或內嵌程式。

L6（LL-022）自標正式釋出 `FAIL-CLOSED`，物理與歷史機制 `UNVERIFIED`，學術原創性 `UNVERIFIED`。L561 再以「無法以封存、現有 code、局部 proof、AI 角色共識或本機測試宣告正式釋出」收束。這些措辭對 E12-KAF 有兩個意義：第一，QFC 是可被繼承的數理工具與理論候選，不是自動核准的定理庫；第二，KAF 若收錄 QFC 算法／函數／證據，也必須保留 `UNVERIFIED`、`MISSING` 與失敗路徑。

### 6.2 不可新增第九 QF／第七 Kernel；MCF 是 profile namespace

`[QFC]` L77 是本 lane 最硬的架構約束：

- ADR-V701（LL-023）：MCF-CTFE 為 QFC-ProTech→QRF 的薄增量，MRH 由 ACE 管理；**「不創建第九 QF；不新增第七平行 Kernel。」**
- ADR-V702（LL-024）：維持 H/Q/R 隔離與舊全域／局部、本地／雲端語義；**「新增 MCF 是 profile namespace 不是物理層。」**

L170–171（LL-025、LL-026）固定 QF01–08 taxonomy：分解、正向、關係耦合、循環／資源、搜尋、控制、觀測重建、backward predicate／歸因；QF08 是 backward effect，不是 CPTP inverse。這表示 KAF 可以引用 QF 作為 +1 領域的既有能力分類，但不得在 KAF 或 E12-CRE 重新命名出 QF09，也不得把 MCF profile 當成新的控制平面或物理層。

### 6.3 QF01–08、CTFE、門檻與成熟度限制

L188–224 的 CTFE 16 階段與 IR0–4（IR0 原文、IR1 多詮釋、IR2 結構、IR3 數學、IR4 可選量子 process）與 `[字典]` 的 `LEX/REL/PAT/ARC`、IR 映射相容。L256–269 的 MCF Gate M01–M10 要求 source locator／raw digest／rights、盲讀與 anti-bias、typed ontology、H0–H4 競爭模型、source genealogy、mapping fidelity、CP guard、C/S capability、non-trivial theorem／prior art、immutable version／rollback。L424–439 又把 MCF-G0–G11 逐項標為 MISSING、PARTIAL、BLOCKED 或僅有小範圍 LOCAL reference；L573–574（LL-027）正是 `release=FAIL-CLOSED` 與 `local_reference=PASS_LOCAL_ONLY` 並存。

這對 E12-KAF 的 crosswalk 直接可操作：QFC 的 QF／MCF、CTFE、gate、fail-closed 都可以作為 +1 的「演算法／函數／數理憑證」上游，但 MCF 是 profile、不是 Runtime；任何 QF08 都被標為 backward effect，不得在 KAF 中被誤譯成逆函數或歷史逆轉。Q 研究更不能進入 R production，除非有各自 domain、CP/TP、精確證書與獨立驗收。

---

## 7. HY-LTK 三檔與 E10 前版：譜系、成熟度與限制

### 7.1 HY-LTK 三檔的線性關係

- `[HY-rc1]` L6–13（LL-028）：v1.0.0-rc.1，最終發布裁決 `FAIL-CLOSED`，允許範圍只私有、離線、唯讀研究與候選工件，不許正式知識升格、外部作用或物理聲稱。它已有 CTFE-HY Profile、LEX/REL/PAT/ARC、版本依賴與證據契約，但屬初版藍圖。
- `[HY-rc2]` L7–8（LL-029）：`v1.0.0-rc.2`，修補型態為 `HIGH-RETENTION / APPEND-ONLY / NO-ARCHITECTURE-RESET / FAIL-CLOSED`，rc.1 原文逐 byte 保留於附錄 BASE。L138–146 規定 LEX→REL→PAT→ARC 派生視圖、多義與 `native_semantics`／Mapping 分離；L373–375 又保留原 rc.1 的 27 RCA、S01–、D01–05、HC01–08、CT01–16、QF01–08、五經 MAP、Gate/CR 與 419 records。這對新藍圖最有價值的一點是「append-only、保留歷史 revision、不自行重寫原語義」。
- `[HY-rc2]` L37（LL-030）同時揭露成熟度：127 份 MD 做的是 bytes 解碼、關鍵主題掃描與定向交叉核對，不是 177 萬行全部原子條款的獨立語義審查；`CR-HY-01` 保持 OPEN。L266 與 L338–346 也表明只有本地候選 shape、原 19 tests 與部分 fixtures，原典全文、獨立 Gold、真實 SWNDF/FMF/TQAEP 接線仍 MISSING。
- `[HY-disc]` L15761–15767（其中 L15767 為 LL-031）則是此線的討論來源：名稱 HY-LTK（Huayan Living Translation Knowledgebase）、候選條目、版本、資料目錄及施工波次，都是依 Owner 要求提出的工程規劃，當時尚未寫入正式藍圖；其「51 項原語逐條校勘未完成、獨立 Gold 未建立、自動閉環未實作」也在 L15761–15765。

因此，HY-LTK 的價值是 **CTFE-HY／華嚴 reference profile 的候選實作經驗、schema 與附錄保全**，不是已合格的原典語義庫。它不能派工、訓練、授權或發布；但可作為 E12-KAF 的唯讀證據載體與 adapter 測試對象。

### 7.2 E10-SUNF-VNMCE 目錄的譜系與限制

實際路徑 `source/12-EDD × HY-LTK × SUNF-VNMCE/E10-SUNF-VNMCE/` 下有 10 份相關 Markdown（1 份 E10 藍圖、1 份 E10 字典、8 份討論）。本 lane 對前兩份做主題抽讀，對討論只看檔頭／狀態列：

- `[E10-blueprint]` L1–5 標為 V1.3-rc.1、`FAIL-CLOSED / CANDIDATE / HOLD`，並保留 V1.2 全部已知責任，補運算生態本體、去中心化與 Harness/Loop 責任遷移（LL-032）。L541–604 的 LY-G01–G08 多數為 MISSING，只 LY-G03 PARTIAL、LY-G04 CANDIDATE；L6628 正式釋出仍 FAIL-CLOSED，L9457 也明言完整原子覆蓋／雙源研究／原生匯入／生產驗收仍未完成。
- `[E10-dictionary]` L3（LL-033 前版基線）為 V1.3-rc.1、`FAIL-CLOSED`，是候選施工規格而非已合格字典。L70（LL-033）列十經基線，其中太乙、皇極版本 MISSING，道德經是共同基底且不計入十經；這正是 E12 把道德經提升為獨立 P-D11 並加入 P-S12 的歷史前因。L117（LL-034）明言「1075 筆來源列，非唯一詞義數」；L2319–2348 的 EDD-G01–12 與 CR 也顯示原典、schema、逐句映射與 native binding 仍未完成。
- 其餘 8 份討論（AIF、E10 討論、HQCD、Lattice Syntergic、VNMCE V5.6-RPDF×RPEP、三易逆向重構、勢-流體力學、古代典籍 AI 架構轉譯）在 `coverage.json` 只登錄檔頭與定位限制，屬相鄰研究／概念供體，不作 E12-KAF 正式 claim 來源。特別不把其中「古籍＝工程藍圖／量子術語映射」等研究公設當歷史或物理證明。

---

## 8. 與 E12-CRE／KAF 的相容、衝突與使用規則 crosswalk

`[parent]` L1913–1973 對 E12-CRE 的定位是從靜態 dictionary 升級為 Codex Native × AES 控制面的研究引擎，核心是 11＋1 跨域知識蒸餾、E12-CTFE 雙階段編譯、SUNF-VNMCE 原生承接；L2416–2458 的 CRE01–08 又只是工作責任，原 M01–M12 仍保留為 EDD 知識及編譯層，不是重複字典。L3030–3032 把 E12-KAF 定位為 E12-CRE 內部領域資產層，不是另一套 Agent OS、AES 或 SUNF Runtime；L3485–3503 進一步說 12-EDD 定義領域語義，E12-KAF 是其持久化與查詢實現，兩者不得互替。L3194–3200 的五類資產為 Knowledge、Algorithm、Function、Code、Data。基於這些上位邊界，本 lane 的 crosswalk 如下：

| 主題／低層來源 | 相容點（可進 E12-CRE／KAF） | 衝突或越界風險 | 建議處置 |
|---|---|---|---|
| E12-EDD 11＋1 Profile vs E12-CRE 研究範圍 | 11 經＋道德經＋數理研究域可作 E12-CRE 的研究目錄；P-B/P-D 可作 Profile ID | 把 +1 當第十二經，或把道德經從 Profile 排除，或把舊 10 經 ID 重編 | 保持原十經 ID；P-D11 provisional；P-S12 標「非第十二經」；所有 Profile admission 先走 E01/E02/EDD-G01–06 |
| LEX／REL／PAT／ARC、IR、AFC vs E12-KAF Knowledge／Algorithm／Function／Code | EDD Record 可作 KAF 的 domain schema；KAF 只加持久化、索引、血緣與導航 | KAF 另造一套詞義 schema、把 sense 單義化、把 IR 與 D 編號混用、把 AFC 當 Runtime | KAF 只消費 EDD schema；保留 multi-sense、Conflict、Receipt；D0–D7 是流程，IR0–4 原樣；AFC 三元組分離 |
| D0–D7／Coverage 三分母 vs KAF Data Library | 三分母、disposition、exact evidence、negative cases 可直接成為 DataManifest、coverage、evidence 欄位 | 把 1075 來源列當唯一 sense、把 100% disposition 當語義真值、平均分替代 gate | Data Library 保留 `sourceCoverage`／`intentCoverage`／`bodyCoverage` 分欄與 `MISSING`；不得以進度百分比升格 |
| 四 PACK／AMBP／PA-ASES vs KAF 資產封裝 | AMBP=藍圖＋ADR，PA-ASES=六成員傳輸 bundle；KAF=領域資產持久化層，三者可分工 | 把 AMBP 當 PA-ASES bundle、把 KAF 當第五 PACK、或由缺件狀態造 bundle_digest | 保持三層分離；KAF manifest 不以 PA-ASES 名義假 import；缺 member 仍 MISSING |
| HY-LTK reference Profile vs E12-KAF／CTFE-HY | rc.1→rc.2 append-only、17 active 檔（依 rc.2 附錄 X）、候選詞義／映射／LEX-REL-PAT-ARC 可作候選 adapter 參考；只讀候選 | 把 HY-LTK 當第二 Runtime／Registry；把本地 closure 當 qualification；把討論語氣當規範 | 只作 `SUPPORT_ONLY`／`CANDIDATE`；以 HY-LTK_Workspace current v114 manifest 為證據；不得派工／訓練／授權／發布 |
| QFC QF01–08／MCF Profile vs E12 ＋1 | QF01–08 與 MCF profile 可作 +1 數理基石及 CTFE 繼承；gate/FAIL-CLOSED 可對齊 | 新增 QF09／第七 Kernel；把 MCF 當物理層；把 QF08 當逆函數；Q 直接進 R production | 繼承並鎖 QB01–08；MCF namespace 不新平面；Q 只研究 Profile；必要 gate 未過保持 HOLD |
| 《道德經》道的本體論 vs E12-KAF Knowledge／Semantic Core | Observer、Belief State、Observation、Identity & Provenance 等可作 observation/semantic 欄位及詞族 crosswalk | 新增六套服務、把字面詞義直接當同一工程物件、把研究公設當歷史證明 | 只採欄位與方法，整合既有 Semantic Core/SWNDF/K0；保留 multi-sense；`D-SWNF Ontology Profile V2.1（候選）` |
| QFC V7 §5.8／MCF Gate vs KAF 品質門檻 | MCF-G0–G11、HG0–9、CTFE IR 守門可作 +1 證據模板 | 把 `PASS_LOCAL_ONLY` 當 PASS；把 historical 101 tests 當現行驗證；把 MCF 覆蓋 QF gate | KAF 存 gate metadata 與 receipts，不自行發 PASS；`local_reference` 與 `release` 分欄；缺證 FAIL-CLOSED |
| E10 十經／1075 列 vs E12 11＋1 | E10 是前版基線，保留 E10 ID／5 組互補；差異是可追溯的 supersession | 把 E10 十經直接等同 E12 11＋1；把 1075 列當已合格字典；忽略版本 MISSING | 將 E10 列作 legacy lineage；E12 只增量新增 D11/P-S12，原 ID 保留，差異記 CR |
| 原典權威 vs 工程映射 | 原典可作 text 權威與研究對象；工程映射可由 E12-CTFE 提候選 | 把原典文字直接當可執行程序、把映射當歷史事實、把審美相似當等價 | 分開 source authority、semantic mapping、IR3 spec、AFC candidate、independent acceptance；任何未證 HISTORICAL 保持 UNVERIFIED |
| HY-LTK_Workspace 本地結案 vs E12-KAF 認證 | v114 receipts 可作證據來源與成熟度證明；public synthetic validator 可作參考 | 把 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`／CI success／readback 當 E12-KAF qualified 或 L5 | 以 `SUPPORT_ONLY` 入庫；C3 same-model、29 inventory-only、C5=0、CKRS-RUNTIME-001 等缺口全保留；必走 Owner/TQAEP |

---

## 9. 反證、風險與不能在新藍圖省略的限制

### 9.1 技術反證

1. **同詞異義與映射傳遞反例**：`[字典]` L168–171 與 `[HY-disc]` L15152–15180 都拒絕「字面相同即同一 sense」及無條件傳遞。把「道」「佛」「緣」直接當單一工程物件，會在跨經／跨 Profile 時造成 false merge。
2. **局部觀測不等於全域**：`[道本]` L215–228、L271–276 與 `[QFC]` L169 的 QF08／adjoint 語法一起否決「局部投影可直接還原全部」。KAF 的 Knowledge 條目不能宣稱任意局部觀察可得完整狀態。
3. **AFC 不是直接代碼生成**：`[整合]` L186–197、L246 與 `[字典]` L198 都要求 IR3、domain、algorithm、function、code、tests、receipts 分層；任何跳層的「典籍到程式」都會違反 D3/D5 及負向案例。
4. **QFC 歷史缺陷未重現**：`[整合]` L213–222 記錄 DEF-01（維度）、DEF-02（布林循環次數）、DEF-03（搜尋預算未驗）與 NUM-01（負特徵值 tolerant），要求在受控 repo/patch/101 regression 下復現；本回合未重跑，不得假稱已修補。
5. **MCF／QF 不新增邊界**：`[QFC]` L77 的「不創建第九 QF；不新增第七平行 Kernel」是硬反證，任何新藍圖若順手把 E12-KAF 或 HY-LTK 說成新 QF／Kernel，即直接違反上位 LINEAGE。
6. **ontology 不是歷史證明**：`[道本]` L105、L1735 明示研究公設不能升格為歷史作者證明或唯一還原；討論中的「古籍＝工程藍圖」只能保留為研究假說。

### 9.2 工程與權限風險

- **版本與 stale 風險**：`[整合]` L197、L301、L314 與 `[字典]` L165、L196 都要求 revision／parent_digest／stale closure 與 LKG；KAF 若只做檢索索引而沒有版本依賴，會把舊義、舊約束或已撤回資料當現行。
- **共同可行與重複作用風險**：`[整合]` L290、L307–314 設置共同 witness、同 snapshot、resource reservation、未知效果 reconile-only；KAF 不能繞過 ECP/PEP 或替 runtime 寫效果。
- **雙源與外部 SUPPORT 風險**：`[整合]` L119、L262 強調技術選型 LIMITED、同源轉載／鏡像不計雙獨立來源；KAF 若把模型回覆或同一 repo 鏡像當第二來源，會污染證據軌跡。
- **自我批准風險**：`[整合]` L75–77、L195、L295 與 `[字典]` L174–175、L344 都要求獨立 issuer、凍結 oracle、LKG；KAF 只有儲存與導航權，不得自簽 receipt。
- **私有資料外洩風險**：`HY_WORKSPACE_ADDENDUM.md` 的財務/供應鏈盤點顯示 HY-LTK_Workspace 內 `private` 佔絕大多數 bytes 且含憑證類檔；任何吸收都不得把私 corpus、ledger、holdout、credentials 搬入共享 KAF。

---

## 10. 建議的施工順序與退出條件（不新增權威）

| 工作包（提案） | 目標 | 必要輸入 | 退出條件 | 不通過時 |
|---|---|---|---|---|
| KAF-WP0 權利與版本凍結 | 固定所有來源 edition、sha、license、rights、visibility | `[整合]`／`[字典]` manifest、HY v114 receipts、QFC 文件 | 每個來源可重算、MISSING 有登錄、private 有隔離 | `HOLD`；不得生成假 digest |
| KAF-WP1 EDD schema 吸收 | 把 Record identity、LEX/REL/PAT/ARC/IR/AFC/Conflict/Receipt 映射進 KAF 五類資產 | `[字典]` L164–199、`[parent]` L3194–3206 | 一對一欄位 diff、loss list、legacy 相容 reader；無第二 schema | 保留舊 record，不覆寫 |
| KAF-WP2 HY-LTK 唯讀 adapter | 把 v114 current manifest、候選查詢、stale/revoked 分離、citation 契約做成參考 Profile | HY-LTK_Workspace current handoff／receipt／receipts；`HY_WORKSPACE_ADDENDUM.md` | 只讀 adapter、負向案例、無 effect、無派工／訓練／授權／發佈 API；來源、不同狀態分欄 | `FAIL-CLOSED`；不回退成 runtime |
| KAF-WP3 QFC／+1 接線 | 以 QF01–08、MCF profile、IR0–4／AFC 基石做 +1 | `[QFC]` L77、L169–224、L424–439；`[字典]` §4.7 | Eight QF 不新增；Q 與 R 分開；QProfile gate 與 receipt metadata 可追 | 任一第九 QF／逆函數誤讀即拒收 |
| KAF-WP4 方法論／本體欄位 | 引入 Observer／Belief State／IP／環境契約等作 Knowledge 候選欄位 | `[道本]` L215–285、L1382–1391、`[整合]` R09 | 只加欄位／方法；不新建六套服務；保留多義與研究限制 | 退回註解，不入 schema |
| KAF-WP5 證據與 gate 整合 | KAF 只存 receipt／manifest／coverage metadata；由原 TQAEP 判定 | E01–E14、EDD-G01–12、MCF-G0–11、HY-V114 狀態 | `candidate`、`qualified`、`stale`、`revoked` 分欄；無自簽；所有缺證仍 MISSING | 保持 `CANDIDATE`／`HOLD` |
| KAF-WP6 回退與歷史 | 保持 LKG、append-only、舊版本可讀 | 所有 manifest、hy workspace historical pointer、evidence files | LKG rollback drill、old reader、parent digest 可重算；不改舊 receipt | 停止 promotion，保留現行 |

所有工作包都應以「不改原檔、不加第二控制面、不重編原 ID、不用平均分替代 gate」為預設；如果需新增 schema、欄位或路徑，必須列為 P 候選並先過 Owner／既有審核。

---

## 11. HY-LTK_Workspace 追加盤點摘要

依追加要求，另以 `HY_WORKSPACE_ADDENDUM.md` 與 `hy_workspace_claims.json`（25 筆，source_path 均為 HY-LTK_Workspace 內相對路徑）記錄。重點摘要如下：

- 工作區共 **5,796 檔、770,325,182 bytes**；其中 `private` 為 5,468 檔、764,215,824 bytes，`public` 為 122 檔、109,296 bytes；含 `.py` 2,456、`.pyc` 2,343、`.exe` 21、`.dll` 10、`.bat` 2、`.ps1` 1 與 1 個 `.pem`（本 lane 未讀任何憑證，也未執行任何工作區程式）。
- 根 `CLOSEOUT.md`／`HANDOFF.md` 指向 v1.1.2-r3 / v114；終態為 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED`，非 formal qualification；`CKRS-RUNTIME-001`、`SWOF-SCOPE-001`、`L3-L5`、formal HC/CT03–05 仍未完成。
- `private/delivery/final_receipt_v114.json` 的 `not_claimed` 明確拒絕 formal HC PASS、L3 獨立資格、L4 native use、L5 release、CKRS 已整合、29 inventory-only 已語義覆蓋等；`public_remote_receipt_v114.json` 自標 `PUBLIC_CANDIDATE_SYNCED (not L5)`。
- 可吸收內容限於「候選方法、邊界文件、source_refs／claim_scope／information_loss 等引用契約、聚合 counts／digest、公開自有 validator 的候選 code 審查素材」；`private` 原文／CBETA／holdout／憑證及未審 script 必須隔離，所有吸收只能標 `CANDIDATE`、`SUPPORT_ONLY`、`SUPERSEDED` 或 `FAIL-CLOSED`，並依 addendum 的 WP0–WP8 退出條件施作。

---

## 12. 最終裁決

**可採納：**繼承式、候選式、資產式的骨架。E12-KAF 應吸收 `[字典]` 的 Record identity／LEX／REL／PAT／ARC／IR／AFC／Conflict／Receipt 與三分母，吸收 `[整合]` 的四 PACK／D0–D7／E01–E14／責任分離，吸收 `[QFC]` 的 QF01–08／MCF profile／FAIL-CLOSED，並把 `[道本]` 的 Observer／Belief State／六項判準當方法論參考，把 HY-LTK／E10 當唯讀 reference profile 與歷史譜系。

**不採納：**把上述來源當成正式核准、歷史證明或第二 Runtime／Registry；新增第九 QF／第七 Kernel；把 AFC 或 KAF 當可執行權限主體；把 `LOCAL_CANDIDATE_ENGINEERING_CLOSURE_VERIFIED` 當 E12 qualification；把候選字典、fixture PASS、CI success 或平均分當 release。

**建議裁決：**E12-CRE × E12-KAF 的下層譜系可安全支持新藍圖的「知識、算法、函數、代碼、數據」五類資產分層與 fail-closed 治理，但正式藍圖必須以 `CANDIDATE`／`SUPPORT_ONLY`／`HOLD` 承接所有低層材料，並在原 E01–E14、legacy gates、Owner/TQAEP 與獨立證據全數閉合前，維持 FAIL-CLOSED。

