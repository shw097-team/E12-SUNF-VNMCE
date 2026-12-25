# REPORT｜CANONICAL → SUNF v3 → E12 主契約骨架承接審查

**Lane**：`lane-contract-sunf`｜**範圍**：`canonical_contract`｜**日期**：2026-12-25  
**模式**：唯讀研究；本 lane 未執行來源礦／資料庫／HY-LTK_Workspace 程式、未讀憑證、未上網、未修改 canonical 交付或來源。  
**Claim ceiling**：`SOURCE_LOCATOR_AUDIT_ONLY`；這是候選契約的原文審查，不是 Owner ACK、正式 qualification、host attestation 或 production release。

---

## 1. 來源定位與重算

| 角色 | 檔案（相對 `E12 & SUNF-VNMCE_Workspace`） | 行數 | Bytes | SHA-256（本地重算） |
|---|---|---:|---:|---|
| 主契約骨架（C） | `AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md` | 440 | 53,552 | `6a8f309f470de2f52223aca5631b2915286ab01549ea18384b9ca19ed13b3b69` |
| SUNF v3（S） | `AES_CKRS_LOOP_SUNF_HMGF_BLUEPRINT_V3_2026-12-24/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` | 1,062 | 123,372 | `4e5cd76c896033432512110663b8c033be985b64513dbd7720b835142d75c312` |
| SUNF v3 同內容副本 | `AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/deliverables/SUNF-VNMCE_V2.0-HMGF_工程整合藍圖.md` | 1,062 | 123,372 | `4e5cd76c896033432512110663b8c033be985b64513dbd7720b835142d75c312` |
| E12 藍圖（E） | `AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25/e12-cre-kaf-blueprint-2026-12-25/deliverables/E12-CRE × E12-KAF_工程整合藍圖.md` | 813 | 80,064 | `daff5a31bb024a8df946b2230082c9000bdb2c1cf788cbad36aba84ede396115` |
| 最高上位討論（D） | `source/SUNF-VNMCE V2.0-HMGF_討論.md` | 15,118 | 649,485 | `bc726a01830c97e4fbff6182c762f8c8c9148b3326f3e9a5fb0d20ed87aa994a` |

**SHA 對齊結果**：SUNF v3 第 10 行自報 CANONICAL 440 行與 SHA-256，實算一致；SUNF 兩份副本 byte-for-byte 一致。此一致性只證明檔案身份，不證明內容已被 Owner 核准。

---

## 2. 執行裁決

1. **骨架承接大體存在，但未完成單一權威收斂**：SUNF v3 在 §0–§15 建立了責任邊界、Handoff、Effect/Readback、Admission/Assurance、LKG 五個上位契約；E12 藍圖亦把 CANONICAL 00–05 對映到自身 §00–§13。但最關鍵的 Runtime 作用准入／effect ledger／驗收／Qualification 歸屬，三份文件互相衝突（CC-01、CC-02）。
2. **16 契約／24 不變量／共同事件均未達 CANONICAL N3 的「顯式映射」退出條件**：16 契約在 E12 §5.3 只有 flat list，24 不變量只有摘要，且 SUNF v3 只明列 15 個不變量的落地位置；共同事件在 E12 §05 完全缺席（CC-03、CC-04、CC-07）。CANONICAL 自己已把這件事列為 `CR-GU-07`（C:193），SUNF v3 列 `CR-BP-09`（S:979），E12 列 `CR-KAF-06`/H02（E:311、676、684）。
3. **至少 2 個 BLOCKER**：不是文字瑕疵，而是 (a) 同一功能存在兩套終審 authority 的衝突；(b) 以本地實作反推上位權威並宣稱「完整功能原意」，而同文承認 runtime 欄位尚未實作、RoundGuard 僅部分實作。
4. **是否需要在 remediated 版加入「上位取代／legacy alias」條款？需要，而且不能只靠加上一句就通過。** 兩份目標藍圖目前只有各自的 legacy appendix，沒有跨文件、可裁決的 supersession clause。SUNF v3 的 AES-EAG/AES-IAG 承接是 v3 候選修正，不是 SUNF 討論的明示授權；討論第 14669 行反而明言 AES 與 SUNF「不應互相取代」。因此 remediated 版必須加入**帶位階、帶範圍、帶生效條件、帶唯一 writer、帶舊名投影與拒絕碼**的條款，並把 AES 承接本身保持 `CANDIDATE / OWNER_HOLD`，不能自我宣稱已取代 CANONICAL 或上位討論。

**Gap 統計**：9 個（BLOCKER 2、MAJOR 6、MINOR 1）。結構化完整欄位見 [gaps.json](gaps.json)。

---

## 3. CANONICAL → SUNF v3 → E12 章節承接矩陣

| CANONICAL 章 | 原始作用 | SUNF v3 承接 | E12 藍圖承接 | 審查結論 |
|---|---|---|---|---|
| 00 執行裁決、範圍、十決策 | 主契約入口與不可談判決策 | §0 執行裁決＋ADR-BP-01..12 | §00 承接表＋KAF-ADR-01..10 | 骨架承接存在；但 ADR 集合未做 reconciliation，且 E12 的物件互相衝突（CC-01、CC-02） |
| 01 全域清冊、前 RUN、HY lineage | 分母與來源治理 | §1.2–1.5、§10.3–10.4 | §02、§07 | 狀態邊界、隔離與 not-execute 保留；不是本次主要 gap |
| 02 升級帳本、衝突、來源處置 | 升級與衝突鑑定 | §1.4 C-01..C-11、§14.2 | §03、§11 | C-09 等已記錄 v3 的 authority 變更，但沒有解決與 CANONICAL 的競合（CC-01） |
| 03 責任邊界、架構、契約、gates | 單一 writer／IR／schema | §2、§4–§8、§9 | §04、§05、§06 | 上位契約有實質化，但權威分裂、16/24/events 映射不足、record key 漂移（CC-01、03、04、07、08） |
| 04 施工 DAG、JIT/HARNESS/LOOP、評估 | 有界優先級與 A0–A4 | §12、§13 | §08、§09、§10 | 大致承接：M/N/L/R、O0–O8、A0–A4 NOT_RUN；release gate 逐條映射不足（CC-05） |
| 05 保證、收據、獨立審查、限制 | claim ceiling 與證據 | §13.4–13.5、§14–§15 | §12、§13、§11 | local `TEST_ENV_ONLY`、Owner ACK MISSING 的誠實邊界保留；v3 的「完整功能」措辭越界（CC-02） |

### 3.1 權威承接逐功能對照

| 功能 | CANONICAL 骨架 | SUNF v3 | E12 藍圖 | 判定 |
|---|---|---|---|---|
| 工程 Goal/Plan/Grant/Lease | AES 唯一工程控制面（C:22、33） | AES 1.0.0/AMBP r14（S:24、40、272） | AES 工程控制（E:271） | 一致；工程 grant 不得跨成 runtime grant |
| Runtime 執行准入 | `ONE ECP／Native PEP`（C:22、234、252、315） | `AES-EAG` 承接 legacy alias（S:148、279、487） | §4.1 畫 `SUNF admission`（E:284），§4.2 又稱 SUNF 是 Runtime state/effect/Qualification（E:278），App B 映射 `AES-EAG`（E:797） | **BLOCKER：同一功能三個 owner 敘述** |
| Effect ledger / reconcile | 位於 SUNF Runtime，經 ONE ECP/Native PEP→EffectReceipt（C:234–235） | AES RoundGuard 為唯一 effect state（S:234、401、474） | Effect 安全條款存在，但 Runtime 閉環仍把 EffectIntent/Receipt 放 SUNF admission 後（E:284） | **BLOCKER：canonical writer 未統一** |
| Runtime acceptance / Qualification | ONE TQAEP 獨立驗收（C:22、235、252、315） | AES-IAG 唯一 Mission terminal，legacy TQAEP alias（S:235、280、483、488） | 第 278 行 Qualification→SUNF；App B 又映射 ONE TQAEP→AES-IAG（E:798）；B01 又把第二 ECP/TQAEP 拒收（E:651） | **BLOCKER：Qualification 簽發者未決** |
| LKG / rollback | SUNF Runtime LKG（C:22、252；repository 層 InstallLKG 另分） | AES/PA InstallLKG 已有 local 收據；SUNF production RuntimeLKG 未成立（S:572–614） | 矩陣把 RuntimeLKG 給 SUNF（E:278），同時承認 product LKG 未建（E:666、677） | 分層可接受，但需沿用同一權威表並保留 HOLD |

**必要條款內容建議**：三份文件首頁加同一 `AuthoritySupersessionClause v1`，欄位至少包含：`scope_class`、`superseded_ref/line`、`superseding_authority`（僅一位）、`legacy_alias[]`、`allowed_locations[]`、`ratifier`、`effective_from`、`status`（CANDIDATE/HOLD/ACTIVE）、`fail_closed_code`。在 Owner 未簽前，AES-EAG/IAG 只能標為 candidate projection；不得以 v3 自身成為上位修改依據。

---

## 4. 16 契約、24 不變量、事件與 record schema 覆蓋

| 對象 | CANONICAL 要求 | SUNF v3 | E12 藍圖 | 缺什麼 |
|---|---|---|---|---|
| 16 共同契約 | C:315「顯式對映」＋C:334 退出條件 | §9.1 有 16 列職責表；但 §14.2 CR-BP-09 說 exact version/schema 未凍結 | §5.3 只有一行 16 個名字；明說 13 definitions 不等於 16，mapping 在 CR-KAF-06 | 逐契約 field、owner、schema URI、事件、invariant、正負測試、生命週期與 CR 映射（CC-03） |
| 24 不變量 | 硬 AND，不得分數抵銷（C:40、300、309） | §9.2 有 24 列，但落地映射段只覆蓋 15 個；INV-01/02/03/05/09/10/11/12/14 無明列 gate/oracle | §5.4 僅一段摘要 | 24 列 invariant registry、每列 owner/oracle/negative fixture/HOLD（CC-04） |
| 12 共同事件 | C:315 要求 effect readback、UNKNOWN 對帳；原型在 D:14500–14517 | §9.3 12 事件有表，但多個 owner 已改為 AES-EAG/AES-IAG 或混合且無 legacy→new 裁決 | §5 完全沒有事件契約子節 | 12 事件跨文件 owner 對照、唯一 writer、payload、invariant、oracle（CC-07） |
| KAF record envelope | C:273 `stable_id/kind…` | S:685 同用 `stable_id/kind…` | E:365 `record_id/asset_type`；E:429 `asset_key` 又用 `stable_id/kind/record_digest` | 正規鍵、alias、migration、golden join（CC-08） |
| Release gate | C:300 精確布林 AND＋Owner ACK；D:14808–14815 六合取式 | §7.5 六個 AES/PA gate；Appendix A 重抄原六條件但正文 gate universe 未逐一映射 | §5.5 只概括 | 原六條件↔v3 six gates 的 6×6 對照；RegressionPassed/ContractConformant 明列 gate（CC-05） |
| clean-room／legacy alias | C 無 SUNF ontology 細則，但要求單一權威 | §12.4、Appendix B 有 alias 表；規則稱 legacy 詞只可在 App B/adapter/history，正文卻多處出現 | §5.1、Appendix B 有 map，但字面規則同樣過窄 | 可執行 legacy 區塊語法與 AAT-01/02/07 重跑（CC-06） |

---

## 5. Gaps

> 以下每個 gap 均含必要欄位；完整機讀版本見 `gaps.json`。引文以 UTF-8 行號保留，長文只摘短句。

### CC-01｜BLOCKER｜`drift`｜Runtime 作用准入、effect ledger、驗收與 Qualification 的權威歸屬跨文件分裂
- **來源證據**：C:22「SUNF-VNMCE、ONE ECP／Native PEP、TQAEP 是唯一 Runtime、作用、讀回、獨立驗收、LKG 與 Owner 升格權威。」；C:315「SUNF 准入由 ONE ECP／Native PEP／TQAEP 自行決定。」；S:24「以本地 AES 1.0.0／AMBP r14 作為唯一可執行控制與獨立保證核心…依 `ENGINEERING_BUILD`／`RUNTIME_EFFECT` scope class 分帳」；S:296 同 scope 分帳條；E:278「Runtime state、actual effect/readback、Qualification」→SUNF；E:284「typed Handoff → SUNF admission →…→ independent qualification」；D:14669「AES 是施工控制責任，SUNF 是運行控制責任。兩者透過正式契約連動，不應互相取代。」
- **受影響章節**：CANONICAL §00.1/§03；SUNF v3 §0.1/§4/§6/§7/§9.3/App B；E12 §0.1/§1.5/§4/§5.2/§9/App B。
- **為何重要**：同一功能出現兩套終審 authority，可能出現雙 grant、雙 ledger、雙 terminal，直接違反單一 writer 與唯一權威。
- **建議修補**：三文件共用「權威承接／legacy alias」表與版本化 supersession clause；明列唯一 writer/receipt/reject code；Owner 未核准前把 AES-EAG/IAG 承接保持 CANDIDATE/HOLD，不得同時接受兩套 admission/terminal。
- **回歸 oracle**：機器解析 authority 表，每功能恰一 owner；legacy 名不得作 owner；若同 scope 同時把 SUNF admission 與 AES verify-grant 當終審即 `DUPLICATE_AUTHORITY`；未簽 Owner ADR 只能 HOLD。
- **Residual HOLD**：需 Owner 對是否由 AES 承接 SUNF 討論明列之 L5/L6 Runtime 權威作正式裁決。

### CC-02｜BLOCKER｜`source_reverse`｜以本地 AES 實作反向推導上位權威，且「完整功能原意」與部分實作邊界矛盾
- **來源證據**：S:232「已把舊 `ECP／Native PEP` 與 `TQAEP` 的**功能原意**吸收到同一套可執行控制與保證核心」；S:483「AES…已具備舊 `ONE ECP／Native PEP` 與 `ONE TQAEP` 的完整功能原意。」；S:972「現行 RoundGuard effects 表為部分實作。」／「尚未實作」；D:14669「…不應互相取代。」
- **受影響章節**：SUNF v3 §4.1/§4.5/§7.1/§14.2 CR-BP-03b/13；CANONICAL §03.2；E12 §5.1–5.2。
- **為何重要**：把 code 的可用能力當作上位法源，是來源方向反轉；且同文自認 Runtime 部分未實作，不能宣稱「完整」。讀者會誤以為 ECP/TQAEP Runtime 等價已落地。
- **建議修補**：把字樣降為 LOCAL_PARTIAL，新增逐功能等價表（ENGINEERING_BUILD/RUNTIME_EFFECT × IMPLEMENTED_LOCAL/PARTIAL/NOT_IMPLEMENTED/NOT_RUN × 獨立收據）；權威移轉僅能由上位文件改版或 Owner ADR，不得由實作反推；CR-BP-03b/07/11/13 保持 OPEN。
- **回歸 oracle**：出現「完整功能原意」時 16 項原意對應列必須全有 implemented+independent receipt+readback+上位授權依據，且 CR-BP-03b 已關；否則 `FAIL_CLOSED`。
- **Residual HOLD**：需 Owner ADR、獨立功能等價審查與 RUNTIME_EFFECT 實機證據。

### CC-03｜MAJOR｜`requirements_coverage`｜E12 §05 對 16 共同契約只有一行清單，沒有逐項機檢承接映射
- **來源證據**：E:290「本章是…上位摘要與工程化約束」；E:311「本藍圖不宣稱這 16 項已全量機讀落地；現行 v3 JSON Schema 是 13 definitions，16→schema 映射仍列 CR-KAF-06。」；S:643「這 16 契約在既有 Schema Registry 擴充…」；S:979 `CR-BP-09` exact version 尚未凍結。
- **受影響章節**：E12 §5.3、§9.2、§11.2 H02、§11.3；SUNF v3 §9.1、§14.2 CR-BP-09。
- **為何重要**：名稱齊全不等於可機檢承接；沒有 schema/owner/event/invariant/test 的 flat list 會被誤讀為已完成整合，13 definitions 也無法證明 16 契約全落地。
- **建議修補**：加入同構 16 列矩陣（original locator、v3 responsibility、sole writer、schema URI/status、events、invariant IDs、positive/negative oracle、CR），缺 schema/test 者明示 HOLD，並列 13→16 差集。
- **回歸 oracle**：16 名稱各恰一次、零拼字漂移；每列有 schema 或 OPEN CR；13 definitions 與 16 的差集必須明列；測試需覆蓋每列。
- **Residual HOLD**：正式 schema/event version 凍結待 Owner。

### CC-04｜MAJOR｜`requirements_coverage`｜24 不變量在 E12 僅摘要、在 SUNF v3 只有 15 項明列落地映射，缺完整機檢 oracle
- **來源證據**：S:645「### 9.2 SUNF 二十四核心不變量…」；S:662 的落地映射只列 INV-04/06/07/08、13/15、16/17/18、19/20、21/22/23、24（15 個）；E:313「### 5.4 24 核心不變量（摘要）」；E:315 以單段列 1–24；D:14567「上述所有條件均為硬性判定，不得透過價值分數補償。」
- **受影響章節**：E12 §5.1/§5.4/§9.2/§11.1 B17；SUNF v3 §9.2。
- **為何重要**：INV-01/02/03/05/09/10/11/12/14 無明列 owner/gate/負例；硬 AND 承諾不可機檢，也難以防回歸。
- **建議修補**：建立 24 列 invariant registry（exact_text、source_locator、owner、schema_fields、positive oracle、negative fixture、fail_closed_code、CR_if_unimplemented），SUNF v3 補 9 項缺漏，E12 由摘要改链接/內嵌同表。
- **回歸 oracle**：24 IDs 各一次，每列有 owner+oracle/negative fixture 或 OPEN CR；未映射且無 HOLD 即 FAIL；任何分數抵銷／truthy 整數應 `FAIL_CLOSED`。
- **Residual HOLD**：未實作 gate 逐項登錄 CR；本輪不宣稱已機檢通過。

### CC-05｜MAJOR｜`integration_upgrade_regression`｜v3 Release gate universe 未保留原始六合取式逐一映射，尤其 RegressionPassed／ContractConformant 缺明列 gate
- **來源證據**：D:14813「RegressionPassed」、D:14814「RollbackAvailable」；D:14804–14815 六項 Release 合取式；S:551 僅列六個 AES/PA gate（grant、effect reconcile、FSAR、verify-accept、PA assure、LKG rollback）；S:1019 又重抄「BaselineVerified ∧ ContractConformant ∧ NativeEffectVerified ∧ IndependentAcceptance ∧ RegressionPassed ∧ RollbackAvailable」。
- **受影響章節**：SUNF v3 §7.5/§9.2 INV-23/§13.2 T20/Appendix A #9；E12 §5.5/§9.2/Appendix A。
- **為何重要**：原公式的回歸與契約 conformity 未明列為 schema 必要 gate，可能讓新能力回歸案例漏過 Release 檢查。
- **建議修補**：新增六條件↔六 gate 的 6×6 crosswalk；若未被 FSAR/PA 明確定義涵蓋，加入獨立 `RegressionPassed` 與 `ContractConformant` gate，更新 schema enum/examples/negative tests/E12 §5.5。
- **回歸 oracle**：ReleaseDecision validator 對六 conjunct 任一無映射或回歸 gate=false/缺失/skip → `FAIL_CLOSED`；T20 fixture 不得生成合法 release。
- **Residual HOLD**：gate universe 變更需 Owner／獨立審查與新契約版本。

### CC-06｜MAJOR｜`anti_downgrade`｜clean-room legacy 詞位置規則自相矛盾：要求只在 Appendix B，正文卻大量使用，無可執行豁免語法
- **來源證據**：S:49「Primary ontology 只用 GEN2 新詞；Agent／Harness／Loop 只在 Appendix B／adapter／history…」；S:865 AAT-02「只出現在 Appendix B／adapter／history evidence」；S:238 正文即使用 `ONE ECP／Native PEP`、`ONE TQAEP`；E:295「`Agent／Harness／Loop／ECP／TQAEP` 只准在 Appendix B、adapter、legacy compatibility mapping 或歷史證據出現」。
- **受影響章節**：SUNF v3 §0.2 ADR-BP-12/§4.1/§7.1/§12.4/AAT-01,02,06,07/App B；E12 §5.1/App B。
- **為何重要**：字面規定會誤殺自己的正文，或讓任意作者以「解釋」使用 legacy 詞，削弱 anti-anchoring gate。
- **建議修補**：明定 primary schema/heading/gate/authority 禁 legacy；只在帶 `legacy-alias` 標記的受控區塊、Appendix B、adapter、history 可引用。更新 AAT 判準並全文重掃／fresh review；否則把正文舊名全部移入附錄。
- **回歸 oracle**：靜態 parser 檢查所有 legacy tokens 僅在受控 alias block/App B/adapter/history 且各映射 canonical target；primary 欄命中即 `LEGACY_PRIMARY_ONTOLOGY_REJECTED`；修正後 v3/E12 自洽通過。
- **Residual HOLD**：新語法與 AAT 重跑需獨立 review；AAT-07/08 仍 NOT_RUN。

### CC-07｜MAJOR｜`source_reverse`｜共同事件契約未在 E12 §05 承接；v3 改寫多個事件權威卻無 legacy 對照與裁決依據
- **來源證據**：D:14506「| `LeaseGranted` | 原生授權 Owner |」；D:14510「| `TaskAccepted` | TQAEP |」；S:672 改「AES Execution Admission（AES-EAG；legacy ECP alias）」；S:676 改「AES Independent Assurance（AES-IAG；legacy TQAEP alias）」；E:309 直接進 §5.3 16 契約，E:317 直接進 §5.5 Release，§5 無事件子節。
- **受影響章節**：SUNF v3 §9.3；E12 §5（整章）；CANONICAL §03.6/§03.8。
- **為何重要**：事件 writer/來源 authority 若無對應關係，可能雙寫、錯簽或漏接 readback。
- **建議修補**：共用 12 事件表（original authority locator、v3 authority、legacy alias、sole writer、payload_min、invariant_refs、oracle、ADR_status）；owner 變更標 CANDIDATE_OWNER_HOLD；E12 §05 新增共同事件子節。
- **回歸 oracle**：12 事件名齊全、各恰一 primary writer；不得 SUNF/AES 同簽；owner 變更需 Owner ADR，否則 `DUPLICATE_AUTHORITY`。
- **Residual HOLD**：事件權威變更需同一個 Owner 裁決；event schema 未凍結。

### CC-08｜MAJOR｜`integration_upgrade_regression`｜KAF record identity 欄位在 CANONICAL/SUNF 與 E12 之間漂移：stable_id/kind vs record_id/asset_type
- **來源證據**：C:273 record envelope 用 `stable_id / profile / revision / parent_digest / kind / …`；S:685 用「`stable_id`、`kind`、`profile`、`revision`（正整數）」；E:365 用「`record_id`、`asset_type`、`profile`」；E:429 又用「`asset_key = (profile, stable_id, kind, revision, record_digest)`」。
- **受影響章節**：CANONICAL §03.4；SUNF v3 §9.4；E12 §6.3/§6.8/§8.1 KAF-W02,W06。
- **為何重要**：KAF→SUNF handoff、typed edges、stale 反向追蹤與 digest 對接可能無法可靠 join 或錯誤映射。
- **建議修補**：凍結單一 canonical key，建議對齊 `stable_id`/`kind`；或以 schema 明定 `record_id`/`asset_type` 的 typed alias，於輸出/HandoffEnvelope 正規化；同步 `record_digest`→`content_digest` 映射與 migration。
- **回歸 oracle**：record schema 檢查 canonical key 或別名表；跨三文件 golden record join／digest／revision 測試須一致，否則 FAIL。
- **Residual HOLD**：欄位遷移需版本化 migration 與 Owner 核准。

### CC-09｜MINOR｜`requirements_coverage`｜E12 的「五個上位工程契約」與 SUNF v3 的五契約集合不一致
- **來源證據**：S:28「責任邊界、AES 功能承接與唯一權威矩陣」；S:32「**LKG**（§8）」；E:303「**Handoff**」；E:306「**Qualification / Release**」。v3 五章是責任邊界、Handoff、Effect、Admission/Assurance、LKG；E12 §5.2 則以 Qualification/Release 取代責任邊界。
- **受影響章節**：SUNF v3 §0.1、§4–§8；E12 §5.2。
- **為何重要**：導覽與機器 crosswalk 看似對應卻不是同集合；Qualification/Release 是 v3 §7 子契約，不是第六主契約。
- **建議修補**：E12 §5.2 改為與 v3 同五列，另列 parent_contract 指向 §7 的 Qualification/Release 子視圖，或加 5+1 對照。
- **回歸 oracle**：契約目錄集合逐一等於 v3 五項；子契約有 parent_contract；差異無 crosswalk 回 `CONTRACT_SET_MISMATCH`。
- **Residual HOLD**：無（文件對齊即可）；整體 Owner HOLD 不變。

---

## 6. 殘餘限制

- 本 lane 只做文件與行號證據審查，沒有執行 SUNF、AES、PA、HY-LTK、HQMCF 或任何資料庫程式；因此不重跑 v3 所稱 103 tests、E12 所稱 86 tests、也不背書其收據。
- 沒有讀取、驗證或使用任何 GitHub 憑證，也沒有上網或推送；全域任務的 repo 出版由主代理負責，本 lane 僅交付六個本地研究檔。
- `AEC` 一詞在 D、C、S、E 四檔為 0 命中；本報告不把未出現的文獻／術語捏造成缺口；已檢查的是 `AFC` 與文中實際存在之共同契約。
- 所有 gap 的正式關閉需 Owner／獨立 reviewer 以新證據鏈關閉；本報告不宣告產品 qualification。
