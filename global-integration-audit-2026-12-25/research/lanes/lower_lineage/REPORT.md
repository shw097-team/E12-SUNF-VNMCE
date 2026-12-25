# REPORT｜lane-e12-lower / lower_lineage

**任務**：T03（Goal `G-E12-SUNF-GLOBAL-AUDIT-REMEDIATION-20261225`；Plan R1）  
**範圍**：E12 討論→E12 blueprint 的下位 lineage 交叉比對；12-EDD 11+1 / E10-10T / PRIOR-11+1；D0–D7、IR0–IR4、CT01–16、MCF-L0–L5、QF01–08、HY-LTK L01–L08；V5.5→E10→E12→SUNF crosswalk；名稱、層級、責任、版本、權利與成熟度漂移。  
**邊界**：唯讀來源與前 RUN；只寫 `research/lanes/lower_lineage/`；不執行來源礦／資料庫／HY-LTK_Workspace，不讀憑證、不上網。  
**Claim ceiling**：文件審計 `DOCUMENT_ONLY / TEST_ENV_ONLY`；無產品 qualification、Owner ACK、J5、host attestation 或 production release。

## 1. 方法與來源

- 主比對：`source/12-EDD_12經統一工程解碼字典_藍圖.md`（7,433 行）、`source/12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖.md`（28,855 行，含 E10-SUNF 附錄）、HQMCF V7（117,318 行）、HY-LTK rc.2（39,968 行）、V5.5（47,965 行）、E10-EDD（3,797 行）、E12_SWOF 討論（9,105 行）。
- 上位／目標：SUNF v3（1,062 行）、CANONICAL PLAN（440 行）、E12 blueprint（813 行）與其 strict schema / examples；逐項以 grep + 抽讀定位，不把附錄歷史 PASS 升格。
- 來源列出的三命名空間以不同法位並存：`E10-10T`（十經＋道德經共同基底，E10-EDD:70）、`E12-11+1`（十一經＋S12 研究域，12-EDD:2）、`PRIOR-11+1`（canonical:143 只是 legacy-01…legacy-11 佔位）。三者未經 Owner 凍結前不得混算。

## 2. 交叉比對結果（12 gaps：7 HIGH、5 MEDIUM；15 claims）

| ID | Sev | 漂移／缺漏 | 來源定位＋短引文 | 目標定位 | 修補方向 |
|---|---|---|---|---|---|
| LL-GAP-01 | HIGH | HQMCF namespace 不一致 | SUNF v3:43「hqmcf-qfc-mcf」；canonical:271 | E12 schema:205「HQMCF-QFC」；藍圖:36 | 統一 namespace + legacy alias + migration test |
| LL-GAP-02 | HIGH | IR4 的 CP/TP/TNI 被壓成 `math_guard_ref` | HQMCF:77「IR4 必須 CP/TP/TNI 等 domain guard」；SUNF v3:724 | 藍圖:408；schema:420–422 三個 nullable ref | 分拆 approved bridge/CP/TP/TNI/review 必填子證；缺一 INSUFFICIENT_BRIDGE |
| LL-GAP-03 | HIGH | CT01–16 / MCF-L0–5 / profile_level 缺 crosswalk | canonical:144–145、283–288；HQMCF:122–131、188–207 | 藍圖:203 文字稱分欄；schema 無 profile_level/CT 欄 | 三軸表：D0–D7、IR0–4、CT01–16、MCF-L0–5；adapter-only 斷言 |
| LL-GAP-04 | HIGH | HY L01–L08 與 44/533/580 分母消失 | HY rc.2:24881–24892；canonical:97–99 | 藍圖:468–474 只有五 facet/部分計數 | 八類→五 facets/typed edge 表；44 tests scope=shape-only、419+161→533、580、10 stale |
| LL-GAP-05 | HIGH | 12-EDD 八 record kind/identity 無 KAF 對映 | 12-EDD:166–175、185–196（schema_ref/payload/source rights） | KAF schema:162–274 只五 facets、string refs | 保留 record_kind/payload/schema_ref；八 kind→facet/subtype |
| LL-GAP-06 | HIGH | QF01–08 來源內兩套角色標籤未裁決 | HQMCF:171 fixed taxonomy vs HQMCF:224 CTFE labels | E12:38、276 只有名稱區間；SUNF v3:797 採用一組 | 列 canonical QF01–08/alias；把衝突列 CR；negative test |
| LL-GAP-07 | MEDIUM | D0–D7 與 IR0–4 對映不完全 | 12-EDD:197–199；HQMCF:209；SUNF v3:724 | 藍圖:408 只 D 表＋IR0–2 HOLD | D→IR 完整表、D6 run/counterexample→research、合法 stage/layer 組合 |
| LL-GAP-08 | MEDIUM | 名冊標籤/ID 漂移 | E10-EDD:70「中論 T1564」；SUNF v3:706「P-B02｜根本中頌」；12-EDD:186 P-B01..P-S12 | E12:36/202 只說名冊 HOLD，無 member crosswalk | 3 namespace×member 表（B01–08、D09–11、S12）＋B02 別名＋rights HOLD |
| LL-GAP-09 | MEDIUM | V5.5→E10→E12→SUNF crosswalk 未承接 | V5.5:44971 MHC、33836–33837；SUNF v3:743–752 | 藍圖:295 只列一級詞清單 | 引用 §10.4 crosswalk、scope tag、禁 legacy primary |
| LL-GAP-10 | MEDIUM | M01–M12 模組 ID 被八泛稱責任取代 | 12-EDD:130–145「原 P24 §4.2 的十二責任為投影，不是替代這十二個原名」 | 藍圖:327 只列八責任 | M01–M12→八責任/WP one-to-one mapping；no-orphan test |
| LL-GAP-11 | HIGH | CKRS 0.7.0 tree digest 三值 | receipt:8 `0b37a6…`；SUNF v3:12 `266f35a8…` | 藍圖:700 `25df2984…` | current receipt 唯一化、observed_at/prior drift；不符即 BLOCK |
| LL-GAP-12 | MEDIUM | 狀態/record 結構擴張無 migration | 12-EDD:185–196（5 status、不含 QUALIFIED；kind 8 值） | schema:222–233（8 states）＋藍圖:473 非法 state | state/kind migration 表；QUALIFIED 只讀外部 receipt；禁非法 state |

## 3. 已保留／值得肯定的 lineage 錨點

1. **D0–D7 與兩階段概念**：12-EDD:197–199、Global:186–195 與 E12 blueprint:397–406 名稱大致對齊；不是新造第三階段。
2. **AFC 不是三個混名**：來源 420–432 與藍圖 423–429 均保留 Algorithm（終止/資源/正確性）、Function（前後置/副作用）、Code（版本/依賴/測試），且文字上保留多對多。
3. **HY 狀態邊界**：HY rc.2:136 明確不派工、不運行模型、不訓練、不授權、不發布；藍圖 §7 保留唯讀 candidate 邊界與 public commit `91a1148…`。
4. **V5.5 原意**：Harness 主體控制可被 Agent Dynamics 取代，但必要作用強制、狀態管理與安全責任保留（V5.5:33836–33837）；SUNF v3 §10.4 用 RPDF×RPEP、VAGF/MGC、MHC/Cell/Holon 承接，但這是「概念原意→新詞」，不能把 RPDF 等字面倒推為 V5.5 原文。
5. **成熟度誠實**：12-EDD:7、Global:4、HQMCF:6、V5.5:7、HY rc.2 均 FAIL-CLOSED/candidate；E12 blueprint 的 claim ceiling 未見產品 qualification 過度宣稱。

## 4. 關鍵 lineage 解讀

### 4.1 11+1 / E10-10T / PRIOR-11+1
- E10-EDD 是 **十經基線**；道德經是共同基底（E10-EDD:70），其十經中 B02 寫「中論 T1564（根頌與註分離）」、D10 版本 MISSING。
- E12 字典是 **十一經＋一現代數理研究域**（12-EDD:2），成員用 P-B01..P-B08、P-D09..P-D11、P-S12（12-EDD:186）；SUNF v3 則在 P-B02 使用「根本中頌」、P-D11 標 provisional（SUNF v3:706–716）。名稱是候選別名，不是 Owner 凍結。
- `PRIOR-11+1` 僅在 canonical 中作 legacy placeholder；不得當已證 11 部來源（canonical:143）。

### 4.2 層級與責任
- `D0–D7`：12-EDD、Global、E12 共用大框架；但 IR0–IR2 正式名/欄位在 E12 被寫成 HOLD，與 SUNF v3:724 及 12-EDD:198 的具體描述不同步。
- `IR0–IR4`：唯一 typed IR；不得 IR5。IR4 不是一般量子化；HQMCF 77/209/235 與 SUNF v3 724 要 approved bridge+CP/TP/TNI+independent review。
- `CT01–CT16`：是 HQMCF 的 QFC→QRF 16 階段 adapter（HQMCF:188–207；canonical:283），不是 E12-CTFE 本體。
- `MCF-L0–L5`：是 profile namespace（HQMCF:122–131），不是 IR 層或第九 QF；canonical:144–145 要 `profile_level`/`ir_level` 分欄。
- `QF01–QF08`：HQMCF:171 固定 taxonomy 與 HQMCF:224 CTFE profile 的標籤不同，應由數學 reviewer 裁決；SUNF v3:797 已採 control/observation/backward 等一組，但 E12 未承接裁決。

### 4.3 HY-LTK / V5.5
- HY rc.2 八類 L01–L08（Source Corpus、Semantic Lexicon、Mapping Registry、Relation & Rule、Hypothesis & ADR、Counterexample、Validation、Artifact Index），與 E12 五 facet 不是 1:1；需 mapping 與 subtype、counterexample/validation 不可被壓成一般 knowledge。
- HY 44 tests 是 local candidate shape-only；419 baseline、161 delta、533 effective、580 revisions、10 stale patterns 是另一組候選分母；127 entries/17,155 segments 與 public CI 都不能替代/相加作正式驗收。
- V5.5:44971–44993 的 MHC/Holon 是後期命名校準；`RPDF/RPS/RPD/RPF/RPEP` 主要在 E10/E12_SWOF 承接，不是 V5.5 的字面固定術語。SUNF v3:743–752 已有概念 crosswalk；E12 只有名字列，缺原意/scope/禁則。

## 5. RCA 與回歸 oracle

**根因**：相同異名/同名異義沒有先建「namespace×ID×版本×責任×rights」表；上層 canonical 把不同文件層級折成單一 schema 時，profile_level、record_kind、CP/TP/TNI 與 L01–L08 被移除；證物時代不同（AES 0.9→1.0、CKRS 0.6→0.7）卻未帶 observed_at，產生 tree digest 漂移。  
**修補順序**：先修 namespace/IR4/level 表（01–03、06、07）→再補 record/HY/M/QF/V5.5 crosswalk（04、05、08–10、12）→最後以單一 current receipt 鎖證據（11）。  
**oracle**：(a) crosswalk 覆蓋率 100%（無 orphan）；(b) 非法 namespace/stage/IR/QF/state 負例全拒；(c) HY 44/533/580 僅 shape/候選，不能填資格；(d) 兩份名稱的清單都指向同一 canonical ID 與 alias；(e) tree digest 三方一致或明列 drift；(f) 不改寫來源 bytes、不改歷史 tags。

## 6. 輸出與 HOLD

- 輸出：`REPORT.md`、`gaps.json`（12 gaps；7 HIGH/5 MEDIUM）、`claims.json`（15 claims）。
- 不宣稱產品 qualification；原典/版本/rights、Owner 名冊、HY private corpus、HQMCF gates/CR、IR4、CT/MCF adapter 實跑與 fresh review 均維持 HOLD。建議 Main 在 canonical 修補時引用本檔 gap_id 與 `tool_selection_matrix.json`，並把無法由文件修補者列入 OPEN_HOLD/CR，不以改名或平均分消音。
