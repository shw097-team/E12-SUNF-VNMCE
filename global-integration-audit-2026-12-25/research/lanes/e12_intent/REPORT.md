# REPORT｜lane-e12-lower / e12_intent

**任務**：T03（Goal `G-E12-SUNF-GLOBAL-AUDIT-REMEDIATION-20261225`；Plan `P-E12-SUNF-GLOBAL-AUDIT` R1）  
**審查題目**：《E12-CRE V2.0 x E12-KAF_討論》→《E12-CRE × E12-KAF_工程整合藍圖》v1.0.0-candidate 的原始意圖、升級原意、需求痛點、功能定位、技術選型、目標與要求保真度  
**本 lane 邊界**：唯讀來源／前 RUN；本 lane 只寫 `research/lanes/e12_intent/`。未執行來源礦、資料庫、HY-LTK_Workspace 程式，不讀憑證、不上網。  
**Claim ceiling**：文件審計 `DOCUMENT_ONLY / TEST_ENV_ONLY`；`host_authenticity_verified=false`；本報告不是 Owner ACK、正式 qualification、J5、production release 或 SUNF Runtime 實作證據。  

## 1. 方法與來源分母

- 深讀 `source/E12-CRE V2.0 x E12-KAF_討論.md` 全 3,692 行；來源實際有 **4 組**顯式 `## Prompt:`／`## Response:`（行 9/29、903/922、1860/1880、2923/2965）。第一回覆內含 HY/12-EDD/SUNF 鑑定、AES 全棧升級、Codex 科研引擎、KAF 資產織構四個主題弧；若任務簡報稱「五個主要 Prompt/Response 段」，應由主控校正分母，不能加計不存在的區塊或虛構回覆。
- 對照：E12 blueprint v1.0.0-candidate（813 行）、`deliverables/contracts/e12-cre-kaf-integration-contract-v1.schema.json`、`requirements.json`、`work-packages.json`、`hy-ltk-absorb-map.json`；上位 SUNF v3（1,062 行）與 CANONICAL PLAN v2.0-upgraded（440 行）。
- 下位來源：`12-EDD × HY-LTK × SUNF-VNMCE_全域工程整合藍圖`、`12-EDD_12經統一工程解碼字典_藍圖`、`E12_SWOF升級／算法函數代碼_蒸餾_討論`、HQMCF V7、HY-LTK rc.2、V5.5 等（詳見 `lower_lineage/REPORT.md` 與 `toolchain/tool_selection_matrix.json`）。
- 本 lane 依 JIT 的自動循環做事後分段：清冊 → 深讀 → O4 gap 判查 → O1b 定向補讀（schema、下位 lineage、SUNF v3）→ O5 claims → O6 自檢／引文回查；**未執行 CKRS CLI/JIT 或產品 harness**，不宣稱執行收據。

## 2. 執行裁決

**保留但未完成。** E12 blueprint 的骨架方向、`E12-KAF` 單一 Registry、五 facets、D0–D7/IR0–IR4 框架、Navigator 六決策（名稱層）、AFC 三元組（文字層）、append-only/stale、HY-LTK 只讀候選與 claim ceiling 大多保真；但不能視為完整承接。此次找到 **23 gaps（16 HIGH、7 MEDIUM；對應 25 claims）**，其中多個直接違反原意/上位契約，必須先修補才能作下一輪 canonical 的輸入。

## 3. 保真且應保留的錨點

1. 科研引擎不是另一套字典：來源行 1917；藍圖行 70 保留。
2. HY-LTK 專域參考 → 12-EDD/E12-CTFE 領域編譯 → SUNF 產品 Runtime；藍圖行 25、114–120、243–261 保留責任分離。
3. 單一 append-only Registry、五類邏輯資產、Wiki/FTS/Graph/DuckDB/QMD 為可重建投影；藍圖行 34、347–357 保留方向。
4. 八狀態與「知識自成長不等於文件數量增長」；來源行 3157–3176，藍圖行 374–393 有承接（但 schema 問題見 gap）。
5. 不是每句經文都必須產出函數，支援/候選不能自動變成 Runtime 權限；來源行 418、532–542、2774；藍圖行 381–421、651–669 有保留。
6. HY-LTK 公開 GitHub（commit `91a1148…`）只證 public projection／候選驗證，不稱 L5/正式 qualification；來源行 285–314，藍圖行 451–463。
7. A0–A4 全 NOT_RUN、不得填改善率、local PASS 限 TEST_ENV_ONLY；藍圖行 619–641、709–720 與來源一致。
8. 抽讀未見藍圖把產品 qualification 寫成已完成；claim ceiling 維持 `HOLD/FAIL-CLOSED`。

## 4. 高嚴重度缺口（Top 5 先列，完整 23 筆見 gaps.json）

| ID | Sev | Gap | 主要來源與目標定位 | 最小修補／Oracle |
|---|---|---|---|---|
| E12-GAP-02 | HIGH | 14 項 AES 能力與 PA-ASES 具名工具被抽象化 | 來源 1416–1439「每任務考慮 14 項能力」；藍圖 113 只有泛稱 Goal/Plan/Grant/Lease/FSAR | 建 14 能力×責任矩陣（OIRP/SBB/CEE/OpenSpec/AMBP/RCC/DOP/TRC/JIT/EDL）；缺具名列即 fail |
| E12-GAP-01 | HIGH | Codex Native Host/Goals/CLI/SDK/app-server/MCP 只剩名稱 | 來源 1949、2060；藍圖 803 僅把 Codex 放在名稱 | 新增 Research Host Binding；以 Goal/Plan digest 綁宿主，禁第二主迴圈 |
| E12-GAP-03 | HIGH | HandoffEnvelope schema 缺 `aes_manifest_ref`、`subject_digest`、`scope_digest`、`contract_versions` 等 | SUNF v3 335–350；藍圖 §5.2；schema 492–504 只列 scope_ref/mapped_types/records/ttl_seconds/authority_granted/cr_refs | 對齊 v3 欄位或明寫 adapter；strict negative 全拒 |
| E12-GAP-10 | HIGH | 科研四契約（HypothesisRecord/ExperimentProtocol/ScientificClaim/ResearchDecision）與 Decision Ledger 完全缺席 | 來源 2092–2096、2449–2458；藍圖 431–433 的 13 definitions 無此四型 | 增四型與 linkage 到 Kaf/Evidence；缺區分預測/反例/決策 ref 即拒 |
| E12-GAP-11 | HIGH | CKRS 雙通道 A/B 與跨通道不互證規則未落地 | 來源 1301–1319；藍圖 114 只有泛稱研究/反證 | 加 research_channel enum 與 A/B 各自 scope/Gate；A 不可證 B、B 不可證 A |
| E12-GAP-09 | HIGH | AfcCandidate schema 強制 Algorithm+Function+Code 非空，破壞多對多與 D3/D4 早期階段 | 來源 428–429；schema 279–319（minItems 1） | 拆獨立 AFC 資產或依 stage 條件化；測試多對多與 D5 無 code 候選 |
| E12-GAP-06 | HIGH | HY Code 吸收表使用非法 state `QUARANTINED_CANDIDATE` | 藍圖 367 八狀態、473 使用非法狀態；schema state enum 無此值 | 改 state=CANDIDATE + quarantine 欄位；HY row 必須過自家 schema |
| E12-GAP-07 | HIGH | IR4 的 approved bridge+CP/TP/TNI+review 被壓成三個 nullable ref | SUNF v3 724、HQMCF 77；藍圖 408、schema 420–422 | 分拆 CP/TP/TNI/approved 證據；逐一刪除負例皆 INSUFFICIENT_BRIDGE |
| E12-GAP-08 | HIGH | NOT_APPLICABLE/AMBIGUOUS/UNREVIEWED 都被壓成 REJECT | 來源 418；SUNF v3 722；schema decision enum 只有六決策 | decision 與 span_disposition 分欄（五值）；未審查不可計覆蓋 |
| E12-GAP-13 | HIGH | KAF-W00–W11 / CRE-W00–W11 / CRE01–08 / CRE-Gxx 被重寫，HY 重用 W09–W11 | 來源 2718 明令用 CRE 前綴避免衝突；藍圖 517–540 重分配 W09–W11 給 HY | 建 legacy→new mapping；HY WP 改 HY-WP 前綴；duplicate/missing ID test |
| E12-GAP-14 | HIGH | AIKD 完全缺席，將核心蒸餾方法供體變成黑箱 | 來源 2157–2189、2872；藍圖套件 grep 0 | 列 AIKD 方法層（12-slot、三分母、NRTV、Replacement Gate、4MiB/256/128）；不改寫原文 |
| E12-GAP-23 | HIGH | CKRS tree digest 收據不一致 | receipt 8 `0b37a6…`；藍圖 700 `25df2984…` | 單一 current receipt＋observed_at＋prior drift；digest 不符即 BLOCK |

其餘 HIGH：E12-GAP-04（EffectReceipt 缺 idempotency/provider/readback time；無 EffectIntent/Attempt 型別）、E12-GAP-05（typed_edges 只 string[]、envelope 缺 rights/time/scope）、E12-GAP-12（三向轉譯/四研究閉環只留名詞或全缺）、E12-GAP-16（hqmcf-qfc-mcf namespace/profile_level 漂移）。MEDIUM：15（T/R/QI/Q 與三蒸餾型別）、17（HY L01–L08 與 44/533/580 分母）、18（M01–M12/八 record kind 對映）、19（科學/形式工具鏈）、20（2026 外部研究具名限制）、21（Owner 三層預授權/摘要）、22（教程方法集合）。

## 5. RCA：為何會漏

1. **抽象壓縮**：把來源可操作清單（14 能力、AIKD、PA-ASES 工具、科學工具、OIRP/OpenSpec）抽成角色名；角色表看似完整，責任、介面與退出條件全消失。
2. **文字規範與 strict schema 不同步**：§5.2/§6.5/§6.6 寫了 strict 契約，schema 卻缺欄位、把 typed edge 降成字串、HY 例用非法狀態。若無 semantic cross-field gate，86 tests 綠燈也抓不到藍圖自己的例。
3. **版本/ID 無聲 supersession**：直接新造 20 WP 並重用舊 KAF 編號，違反來源 2718 的前綴分離要求；下位 M/L/CT/IR 層也沒有分層 crosswalk。
4. **來源反向斷裂**：外層論述加入「AES 1.0/r14」與 HY 專章後，原始研究契約（H1 科研四契約、T/R/QI/Q、雙通道、三蒸餾）未同步搬入，造成「新外殼、舊責任遺失」。
5. **證據綁定漂移**：CKRS tree hash 三個值，且無 observed_at；這使「以收據為準」的口號不能作為可重算保證。

## 6. 修補/回歸/驗收順序（建議給 canonical writer）

1. 先修 schema/上契約（GAP-03/04/05/06/07/08/09）：補欄位、strict enum、typed edges、IR4 子證、span disposition；每個新負例必須進 harness。
2. 再補意圖/方法責任（GAP-01/02/10/11/12/14/15）：Research Host、14 能力矩陣、四科研契約、雙通道、三向/四閉環、AIKD、科學法位與蒸餾型別。
3. 再做 lineage/workflow 對映（GAP-13/16/17/18）：M01–M12、8 kinds、HY L01–L08、CT01–16、MCF-L0–5、namespace/legacy ID migration。
4. 再做工具與外部證據表（GAP-19/20/21/22）：引用 tool matrix 與 external research/non-claims；Owner operating model 與教程方法集合進 WP/Gate。
5. 最後做收據更新（GAP-23）：重跑/重簽單一 current receipt，藍圖/manifest/receipt 三者一致後才拆 HOLD。
6. 回歸 oracle：strict schema 正反例、跨文件 grep/coverage、DAG duplicate/missing、IR4/Handoff/Effect/HY state 負例、A0–A4 NOT_RUN 不升格、產品 qualification 禁止宣告。

## 7. 交付與殘餘 HOLD

- 本 lane 產物：`REPORT.md`、`gaps.json`（23 gaps）、`claims.json`（25 claims）。
- 所有 gap 均有 `file:line + short quote`、`affected_section`、`why`、`recommended_repair`、`oracle`、`residual_hold`。
- **殘餘 HOLD 不可由本輪文字修補解除**：Owner ACK/K0/Oracle/名冊/原典 rights、實際 Codex/AES 宿主綁定、AES `RUNTIME_EFFECT` adapter/actual readback、IR4/CP-TP-TNI、HY 私有 corpus/L3–L5、HQMCF gates/MISSING、A0–A4 實跑、任何生產 qualification/release。
- 本報告不宣稱產品 qualification；所有結構性修補僅為候選工程規格，待 Main canonical writer 整合、fresh review 與回歸驗證。
