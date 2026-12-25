# REPORT｜lane-e12-lower / toolchain

**任務**：T03 工具／技術／選型／工作流／開源項目具名、覆蓋度與防降級審查。  
**邊界**：唯讀來源／前 RUN；只寫 `research/lanes/toolchain/`；未執行來源礦、資料庫、HY-LTK_Workspace 程式；未上網、未讀憑證。  
**Claim ceiling**：`DOCUMENT_ONLY / TEST_ENV_ONLY`；本矩陣的 status 是設計／治理處置，不是安裝或 qualification；所有產品／正式 release／Owner ACK 維持 HOLD／FAIL-CLOSED。

## 1. 矩陣摘要（`tool_selection_matrix.json`）

- 共 **167 rows**；欄位含 `item_id/name/category/source_locator/named_in_sunf_v3/sunf_v3_locator/named_in_e12_blueprint/e12_locator/role_in_source/status/anti_downgrade/repair/residual_hold`。
- 具名於 SUNF v3：**37/167**；具名於 E12 blueprint suite：**49/167**（布林是指文本具名，不代表角色完整）。
- status：`ADOPT 37`、`ADAPT 25`、`CANDIDATE 66`、`SUPPORT_ONLY 24`、`HOLD 10`、`REJECT 4`、`NOT_RUN 1`。
- anti_downgrade：`PRESERVED 28`、`NAME_ONLY 12`、`OMITTED 118`、`DOWNGRADED 9`、`OVERCLAIMED 0`。
- **解讀限制**：`OMITTED 118` 包含來源本來就標為候選／背景／拒用的項目（CANDIDATE 58、SUPPORT_ONLY 20、REJECT 4、HOLD 5、ADOPT 15、ADAPT 16）。其中 **31 個來源已優先／採納／適配（ADOPT 15 + ADAPT 16）卻仍在 E12 藍圖缺席**，是覆蓋度的主要實質缺陷；不是 118 個都必須安裝。`OVERCLAIMED=0` 表示未發現把工具狀態寫成高於證據；很多是「未記」而不是「過度宣稱」。
- 僅收錄來源實際出現的名稱；**Polars** 在本次核心來源／抽讀語料中未出現，依題意（不可憑空添加）不納入矩陣。`向量索引` 具體落為來源具名的 LanceDB、Qdrant。

## 2. 最顯著的工具鏈缺口（8 gaps：5 HIGH、3 MEDIUM）

| ID | Sev | 缺口 | 核心證據 | 修補／oracle |
|---|---|---|---|---|
| TOOL-GAP-01 | HIGH | 14 項 AES 能力與 PA-ASES 具名工具被抽象化 | E12 討論 1416–1439；藍圖 122–136 無 14 能力名稱 | 建 14 能力×責任表；補 OIRP/SBB/CEE/OpenSpec/AMBP/RCC/DOP/TRC/JIT/EDL；逐列 status/oracle |
| TOOL-GAP-02 | HIGH | 科學計算／形式化工具全缺 | 討論 2332–2345 (SymPy/NumPy/SciPy/QuTiP/Qiskit/PennyLane/Lean+mathlib/Z3/Hypothesis/JAX)；藍圖 §1.6 無 | 逐工具 CANDIDATE/HOLD/ADAPT，版本/license/TRC/適用域/反例；不得稱已裝 |
| TOOL-GAP-03 | HIGH | 沒有 machine-readable 的工具狀態／退出契約 | 討論 1716–1724 (AES 8/8 僅環境限定)；藍圖 §1.6 只有 10 行 Markdown | 以本 matrix schema 進 strict tool registry；缺 status/owner/oracle/exit 即 fail |
| TOOL-GAP-04 | HIGH | 原典／文獻／檢索候選被窄化且無 disposition | 討論 2355–2368、3237–3263；藍圖 126–134 只列少數 | 逐項列 CBETA/xml-p5/SuttaCentral/ctext/arXiv/OpenAlex/Crossref/Unpaywall/Zotero/Obsidian/MkDocs/LightRAG/Graphiti/Neo4j/RDFLib 等；列 rights/重疊/退出 |
| TOOL-GAP-05 | MEDIUM | 代碼索引／靜態分析／實驗管理工具未逐一列出 | 討論 2370–2386、3265–3281（LSP/Semgrep/CodeQL/DVC/MLflow/Jupyter/Papermill/Snakemake/mise/uv/pytest/GitHub Actions） | 全列矩陣與 TRC；明分 harness unittest vs 專案 pytest；指定非核心邊界 |
| TOOL-GAP-06 | MEDIUM | AIKD/ARIS/SuperARIS 等方法供體缺席 | 討論 2140–2189、2872；藍圖套件無 AIKD/ARIS 字樣 | 納入 matrix：AIKD/ARIS 方法為 ADAPT/SUPPORT_ONLY，不匯入第二 Runtime；補 license/version/Replacement Gate |
| TOOL-GAP-07 | MEDIUM | Schema/安全/provenance 標準未具名 | 12-EDD:97–106 (JSON Schema 2020-12、RFC8785 JCS)；Global:115–116 (SLSA、attestation)；HQMCF:93 (PROV-O/SHACL) | 自訂 strict subset 需寫差異表；標準逐一 status；不得以 digest 自稱簽章或合規認證 |
| TOOL-GAP-08 | HIGH | CKRS tree digest 與收據不一致 | receipt:8 `0b37a6…`；藍圖:700 `25df2984…`；SUNF v3:12 `266f35a8…` | 單一 current receipt + observed_at + prior drift；藍圖/manifest/receipt digest 一致後才解除 |

## 3. 最具體的防降級發現

1. **AES 14 能力、DOP/RCC/TRC/JIT/EDL**：來源要求逐任務考慮 14 項且「不足是全量接入不足」；E12 藍圖只有 AES 泛稱，EDL 僅在權威表出現一次（NAME_ONLY），14 能力無法盤點。矩陣對 DOP/RCC/TRC/JIT 與 PA-SBB/OIRP/CEE/OpenSpec 等均顯示 OMITTED/NAME_ONLY。
2. **PA-ASES**：藍圖有 `PA-ASES` 名稱但沒有 OIRP/SBB/CEE/OpenSpec/AMBP 四 PACK 責任；`AMBP` 在藍圖只以版本／HY FIT/GAP 字樣出現（NAME_ONLY）。
3. **AIKD/ARIS**：來源首選是重用 AIKD 已吸收 ARIS 方法，不造蒸餾框架；藍圖沒有 AIKD 或 ARIS，矩陣列 OMITTED；這是方法覆蓋缺口而非要求安裝完整 ARIS Runtime。
4. **Codex Native Host**：來源要求原生宿主承接主迴圈/Goals/MCP/CLI/SDK/app-server；E12 只在詞彙展開出現 `Codex`（NAME_ONLY），Codex Goals/CLI/SDK/app-server/MCP 均 OMITTED。
5. **科學與形式化工具**：Lean 4+mathlib4、SymPy、Z3、QuTiP、Qiskit、Hypothesis、JAX 等在藍圖技術表全無；本矩陣全部列 CANDIDATE/OMITTED，不可被抽象「數理 guard」取代。
6. **來源／檢索工具**：CBETA 在藍圖只作 private 禁公開字樣，未承接 CBETA/xml-p5 作為合法來源候選（NAME_ONLY/OMITTED）；OpenAlex/Crossref/arXiv/Zotero、LightRAG/Graphiti/Neo4j/RDFLib 等均無 disposition。
7. **狀態區分**：`SQLite+FTS5` 是設計採納（ADOPT），不是已建；`QMD` 是候選（CANDIDATE）；`GraphRAG` 是不預設（HOLD）；`Lean/Z3` 等是候選；`Temporal/NATS` 為來源明示不應先建的中央工作流（REJECT）；`PostgreSQL/OPA` 只 HOLD 候選。矩陣已把這些與 `ADOPT/PRESERVED` 分開，防止「候選→已採用」漂移。
8. **測試選型漂移**：來源為演算法/程式驗收指定 pytest、Hypothesis；E12 §1.6 選 Python unittest 僅適用零第三方 structure harness。若用 unittest 取代專案 pytest 的演算法測試，屬角色錯置；矩陣列 `pytest` OMITTED/DOWNGRADED 並建議分層。
9. **安全標準**：`strict schema subset validator` 未具名 JSON Schema 2020-12；secret scan 不等於 SLSA/attestation、不代表 host attestation。矩陣列標準為 CANDIDATE/SUPPORT_ONLY，要求差異表。
10. **未發現 OVERCLAIMED**：在抽讀範圍內，藍圖對 A0–A4、QMD、Docling/GROBID/SCIP、HY-LTK、HQMCF、SUNF Runtime 的「NOT_RUN/HOLD」文字誠實；主要問題是 **OMITTED/DOWNGRADED/NAME_ONLY** 與證據 digest 不一致，而非把 experimental 直接寫成已正式採用。此結論限本矩陣 167 項與三個目標文件，不代表沒有其他過度宣稱。

## 4. 逐組覆蓋與建議狀態

- **工程控制/宿主**：AES 1.0/AMBP、AES-CKRS、PA-ASES/FDE 主體 PRESERVED（ADOPT/ADAPT）；DOP/RCC/TRC/JIT/OIRP/SBB/CEE/OpenSpec/RCC/EDL 等需補具名（多為 OMITTED，EDL/AMBP/TRC 為 NAME_ONLY）；Codex Native Host/Goals/介面、MCP 需補契約。
- **數學/量子/形式**：全部列 CANDIDATE，D4/CRE04 接入前須 TRC；Q domain 與 R 分離；任何 Lean/證明結果不得由「有的工具」推導已證。
- **文本/文獻/ retrieval**：CBETA/xml-p5、SuttaCentral、ctext、Kanripo/DSBC/GRETIL/Dharmamitra/BDRC/84000/MITRA、arXiv/OpenAlex/Crossref/Unpaywall/Zotero 列候選/HOLD/rights；Docling/GROBID/TEI/QMD/NetworkX/GraphRAG 保留候選與邊界；LightRAG/Graphiti/Neo4j/RDFLib 不可同時全量堆疊。
- **索引/DB/格式**：SQLite+FTS5、DuckDB、Parquet、Git、QMD 保留「可重建投影」；LanceDB/Qdrant 候選；Neo4j/PostgreSQL/OPA/向量 DB 不在初期預設；不得以索引當真值。
- **OS/CI/科研工具**：Jupyter/Papermill/Snakemake/DVC/MLflow/uv/mise/pytest/GitHub Actions 多為 CANDIDATE/ADAPT，需依 TRC 與資料/成本邊界；OpenClaw/LangGraph 不作為第二控制平面（REJECT as core）。
- **方法/外部研究**：A0–A4 保持 NOT_RUN（PRESERVED）；ARIS/SuperARIS/ResearchClawBench、Lab-Games/PhysClosureBench/oversight/ReproBoundary/process adherence 等為 SUPPORT_ONLY/CANDIDATE；不得填改善率或說已驗證成熟共識。
- **領域構件**：E12-CTFE、IR0–IR4、Navigator、AFC 三元組、五 facets、append-only/stale、HY-LTK、HQMCF-QFC、QF01–08 已有名稱，但 IR4 CP/TP/TNI、typed edges、span disposition、namespace、CT01–16、MCF-L0–5、HY L01–L08 尚需具體修補（對應 `gaps.json` 與 lower_lineage）。

## 5. 修補/回歸建議與 HOLD

- canonical writer 應把本矩陣升格為獨立 strict artifact（如 `tool-selection-contract.json`），由 E12 blueprint §1.6 與 requirements 引用；每個工具至少 `name/source_locator/role/status/owner/trc_ref/exit/rollback/oracle`。
- 回歸：(1) 120+ 具名工具/構件缺列即 fail；(2) candidate 被映射成 ADOPT/QUALIFIED 即 fail；(3) tool digest/receipt mismatch 即 fail；(4) 任一科學工具無適用域/版本/不宣稱欄即 fail；(5) strict negative 不得用抽象詞補位。
- **不得把本矩陣的 ADOPT/ADAPT 解讀成已安裝**：所有實作、版本 probe、License/SBOM/CVE/TRC 與實際操作均未在本 lane 執行；產品 qualification 不成立。

## 6. 輸出

- `REPORT.md`（本檔）
- `tool_selection_matrix.json`（167 rows，含 named/status/anti_downgrade 與 summary）
- `gaps.json`（8 gaps；5 HIGH/3 MEDIUM）
