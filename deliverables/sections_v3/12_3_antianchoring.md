### 12.3 Deterministic Guard × Bounded Recovery

v3 保留必要功能，但不讓舊名重新成為架構中心：

- **Deterministic Guard**：只驗可重算事實（SHA、bytes、lines、schema、digest、DAG、strict bool、exact-set、reviewer≠maker、JIT/verify receipts）；輸出 `TEST_ENV_ONLY`／`STRUCTURAL_PASS_ONLY`，不得冒充產品 qualification。
- **Bounded Recovery**：只對真 gap／fail 回讀或修補；同根因最多 2 策略、3 回合；第三回合未解 `BLOCKED／SAFE_HOLD`；effect 重試只依 AES RoundGuard `NOT_APPLIED` 一次；`UNKNOWN` 禁止重試。
- **歸屬**：Deterministic Guard 屬 AES/ PA-ASES canonical gate；Bounded Recovery 屬 MHC 的局部 bounded recovery 剖面與 AES RoundGuard；不再稱「中央 Harness」或「Loop 架構」。
- **原則**：功能保留，本體降格；舊 `HARNESS`／`LOOP` 只可在 Appendix B legacy mapping 或歷史證據引用，不得作 schema 名稱、命令、primary responsibility 或 future AI 的設計入口。

### 12.4 Ontology-first anti-anchoring 規格（v3 新增）

#### 12.4.1 為何需要

若文件一邊說「上位被場／勢取代」，一邊又用 `HARNESS／LOOP／AGENT` 作一級章節、角色、schema 與 review gate，後續 AI 會以舊詞作推理錨點，將新本體降成外掛並重建中央控制。為避免此問題，v3 採 **clean-room primary ontology**，必要安全功能保留，但用新本體名稱表達。

#### 12.4.2 一級法位（必須先於 legacy 詞出現）

1. `L0 VNMCE invariants / Owner scope / effect boundary`
2. `MHC / Cell / Holon / RoleProjection`
3. `RPDF / RPS / RPD / RPF / RPEP`（關係、勢態、動力學、原生作用語義）
4. `VAGF / MGC / QSRF / FGCC / BGCC`（價值、共同可行性、前進／逆向目標）
5. `SUNDF / SUNMF / FMF`（正式狀態、模型、能力）
6. `Semantic Topology JIT / Dynamic Holarchy`
7. `AES Execution Admission / RoundGuard Effect / Independent Assurance / LKG`
8. `EffectIntent / Readback / EffectReceipt / Reconcile`
9. `BoundaryContract / Local Bounded Recovery / Native Effect Boundary`

#### 12.4.3 禁則與相容邊界

| Legacy 詞 | 允許位置 | 一級本體中的替代 | 禁止 |
|---|---|---|---|
| Agent／Sub-Agent／Swarm | Appendix B、角色綁定或歷史證據 | `MHC/Cell/Holon + RoleProjection` | 不作 primary actor／schema 主體／控制中心 |
| Harness | Appendix B／遷移適配器 | `BoundaryContract + Deterministic Guard + AES verify-grant` | 不作 core architecture layer／title／schema authority |
| Loop | Appendix B／歷史證據 | `Event-driven projection → propensity → joint feasibility → Native effect → Reconcile`；局部為 `Bounded Recovery` | 不作中央控制循環／primary control mechanism |
| ECP／Native PEP | Appendix B／功能 alias | `AES Execution Admission + RoundGuard Effect + FDE/Native Host boundary` | 不新建第二 admission gate／grant／lease |
| TQAEP | Appendix B／功能 alias | `AES RRR/ABAR/FSAR + orchestrator.verify_accept + final_gate + PA assure` | 不新建第二 signer／terminal writer |

#### 12.4.4 兩份規格分離

- **GEN2 Native Spec**：只用新本體一級詞；回答「這個系統如何由關係場、勢態、共同可行、MHC/Holon、JIT 拓撲、實際作用與證據生成」。
- **Legacy Compatibility Adapter**：只負責把舊詞、舊 Agent/Harness/Loop 介面、舊 ECP/TQAEP 名稱轉成 canonical AES/Gen2 IDs；不得承載新功能或新增 authority。
- 文件、schema、CLI、DAG、審查 gate、prompt 模板皆依此兩份分離；任何 legacy 詞出現在 primary schema/heading 即 `LEGACY_PRIMARY_ONTOLOGY_REJECTED`。

#### 12.4.5 Anti-anchoring acceptance tests（AAT）

| ID | 檢查 | 通過條件 |
|---|---|---|
| AAT-01 | primary headings/schema names | 不出現 Agent/Harness/Loop/ECP/TQAEP 作一級 authority |
| AAT-02 | legacy terms | 只出現在 Appendix B／adapter／history evidence |
| AAT-03 | authority map | 一個功能只有 AES canonical owner；無 parallel_authority=true |
| AAT-04 | old ECP/TQAEP alias | 查詢時必映射到 AES execution/RoundGuard/FSAR/verify_accept，不得生成獨立 grant |
| AAT-05 | new schema field names | 以 MHC/Holon/RPDF/RPEP/VAGF/SemanticTopology/EffectIntent/Readback 為主 |
| AAT-06 | prompt/review guide | 不把「Harness」「Loop」「Agent」列為核心設計選項 |
| AAT-07 | clean-room generation | fresh AI 只讀 GEN2 Native section，能產出不含 legacy primary terms 的設計草案 |
| AAT-08 | migration adapter | 讀 legacy doc 後輸出 canonical IDs，不以舊名新增 authority |
| AAT-09 | safety retention | 新本體仍具 effect admission、UNKNOWN reconcile、exact-set review、LKG rollback |
| AAT-10 | evidence/claims | 提到「效率」必為實測或明示 `NOT_RUN`，不得以詞彙重構宣稱效能提升 |

> **執行邊界（v1 fresh review B-02 修正）**：v3 只實跑一般文件／標題／schema／legacy-alias gate 靜態檢查與 AAT 定義存在檢查；**AAT-01..10 作為編號行為驗收案例均未執行**，其中 AAT-07 fresh-AI clean-room 生成與 AAT-08 migration adapter 尚無實作／`NOT_RUN`。不得稱 AAT-01..10 已全部通過。

#### 12.4.6 效率與成熟度邊界

Ontology-first 設計的目的是降低概念錨定與責任重複，**不先宣稱必然高效率**；任何效能／成本改善必須經 A0–A4 等預算實測、holdout 與獨立評估。v3 只宣稱：移除 legacy primary 名稱後，責任與 schema 邊界更清楚，並列有 AAT 客觀判準（行為驗收另需執行）。

