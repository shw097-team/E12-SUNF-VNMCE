# L1 範圍凍結清單 — E0 提案（G0-D）

> **狀態：`PROPOSED_GEN0_PAPER` / `SCOPE_FREEZE_CANDIDATE`**
> **Owner 接受狀態：`PENDING_OWNER_ACCEPTANCE`（尚待 Owner 一次接受；本文件不宣稱 Owner 已接受，也不是正式門檻）**
> 規則集：`L1-SCOPE-FREEZE-CANDIDATE-v1`
> 快照時間：`2026-12-28T17:21:15+08:00`
> 對應：`G0-02`（E0 全量盤點＋範圍分母凍結候選）；本檔僅為 E0/L1 提案。

## 1. 決策規則（path-only，依序 first-match，100% 唯一處置）

1. **掃描邊界 `資料庫`**：為 DB 根目錄，是掃描邊界，不列為 L0 item，也不在 `L1-SCOPE.tsv` 另開一列。理由是實測後代 descendant files+dirs = 7,190，與 Owner 起點基準完全相符；若把根自身也當一列則為 7,191（+1）。本提案採「根不計入分母」，並在 `L0-MANIFEST.json` 的 `root_metadata` 單獨記錄根。
2. **`SWNF資料庫`（精確等於此路徑的目錄）**：`scope_decision=CONTAINER`，`reason_code=L1_CONTAINER_DB_PARTITION_ALL_CHILDREN_IN_SCOPE`；其子項 SWNF、SWOF 全為 IN_SCOPE，因此它是純結構容器，不是 corpus 內容項。
3. **`AI教程_1208` 及其整個子樹**：`scope_decision=OUT_OF_SCOPE`，`reason_code=L1_OUT_TUTORIAL_TRAINING_NOT_PROJECT_CORPUS`。
4. **`SWNF資料庫/SWNF` 及其整個子樹**：`scope_decision=IN_SCOPE`，`reason_code=L1_IN_PROJECT_HISTORY_TREE_SWNF`。
5. **`SWNF資料庫/SWOF` 及其整個子樹**：`scope_decision=IN_SCOPE`，`reason_code=L1_IN_PROJECT_HISTORY_TREE_SWOF`。
6. **其他任何未列路徑**：fail-closed 為 `scope_decision=OUT_OF_SCOPE`，`reason_code=L1_OUT_UNCLASSIFIED_FAIL_CLOSED`；本快照未出現（0 項）。

`subreason` 只是結構桶（例如 `PARTITION_ROOT`、`BRANCH:<partition 下第一層目錄>`、`DIRECT_FILE`、`WRAPPER_ROOT`），由路徑推導，不是語意分類，也沒有做任何 L2 去重、概念提取或衝突裁決。

## 2. L1 範圍統計（分母 = L0 全量 7,190 items）

### 2.1 決策加總

| scope_decision | items | files | dirs | bytes |
|---|---:|---:|---:|---:|
| `IN_SCOPE` | 6,918 | 5,985 | 933 | 757,694,770 |
| `OUT_OF_SCOPE` | 271 | 242 | 29 | 4,120,921 |
| `CONTAINER` | 1 | 0 | 1 | 0 |
| **合計** | **7,190** | **6,227** | **963** | **761,815,691** |

### 2.2 Reason code 加總

| reason_code | scope_decision | items | files | dirs | bytes |
|---|---|---|---:|---:|---:|---:|
| `L1_IN_PROJECT_HISTORY_TREE_SWNF` | `IN_SCOPE` | 2,521 | 2,214 | 307 | 347,502,546 |
| `L1_IN_PROJECT_HISTORY_TREE_SWOF` | `IN_SCOPE` | 4,397 | 3,771 | 626 | 410,192,224 |
| `L1_OUT_TUTORIAL_TRAINING_NOT_PROJECT_CORPUS` | `OUT_OF_SCOPE` | 271 | 242 | 29 | 4,120,921 |
| `L1_CONTAINER_DB_PARTITION_ALL_CHILDREN_IN_SCOPE` | `CONTAINER` | 1 | 0 | 1 | 0 |
| `L1_OUT_UNCLASSIFIED_FAIL_CLOSED` | `OUT_OF_SCOPE` | 0 | 0 | 0 | 0 |

### 2.3 處置完整率

- items 總數：7,190
- 有合法 `scope_decision`：7,190（100%）
- 有非空 `reason_code`：7,190（100%）
- fallback fail-closed 未分類：0（0 為預期）
- 決策與理由皆非空的列數：7,190

## 3. 納入範圍的根、容器與排除的根

### 3.1 納入範圍（IN_SCOPE）

- 根 1：`SWNF資料庫/SWNF` — 整個 SWNF 子樹（含 SWNF／GENIE MAKER 等相關歷史設計礦），reason `L1_IN_PROJECT_HISTORY_TREE_SWNF`。
- 根 2：`SWNF資料庫/SWOF` — 整個 SWOF 子樹（含 SWOF、SWOF-F、SWOF／GENIE 等相關歷史設計礦），reason `L1_IN_PROJECT_HISTORY_TREE_SWOF`。
- 範圍內容：`IN_SCOPE` = 6,918 items = 5,985 files + 933 dirs；757,694,770 bytes。

### 3.2 容器（CONTAINER，非 corpus 內容項）

- `SWNF資料庫`：1 個目錄（其下為 SWNF 與 SWOF），`reason_code=L1_CONTAINER_DB_PARTITION_ALL_CHILDREN_IN_SCOPE`。
- 若要表達整個 `SWNF資料庫` 子樹邊界（IN_SCOPE + CONTAINER）：6,919 items = 5,985 files + 934 dirs；757,694,770 bytes。

### 3.3 排除（OUT_OF_SCOPE）

- 根：`AI教程_1208` — 整個 `AI教程_1208` 子樹（教程／訓練教材，不是專案 corpus），reason `L1_OUT_TUTORIAL_TRAINING_NOT_PROJECT_CORPUS`。
- 排除量：271 items = 242 files + 29 dirs；4,120,921 bytes。
- fallback 未分類：0 項（fail-closed，若未來 >0 必須人工複核）。

### 3.4 起點基準與 delta

- Owner 定案起點：7,190 items（6,227 files + 963 dirs）。
- 本次實測（L0 子項，根不計）：7,190 items（6,227 files + 963 dirs）；delta items = +0、delta files = +0、delta dirs = +0。
- 若把掃描根 `資料庫` 自身也當 item 計入：7,191 items（差異 +1，僅是計數慣例差異）。

## 4. 結構桶覆蓋（不做語意分類；僅確認 SWNF／SWOF 全子樹涵蓋）

以下為各 partition 第一層目錄桶的純路徑統計；完整逐項明細見 `L1-SCOPE.tsv`，機器可讀摘要見 `L0-MANIFEST.json`。

#### SWNF

| 結構桶（partition 下第一層目錄） | items | files | dirs | bytes |
|---|---:|---:|---:|---:|
| <PARTITION_ROOT> | 1 | 0 | 1 | 0 |
| SWNF VAGF／QSRF | 3 | 2 | 1 | 1,705,998 |
| SWNF／GENIE MAKER | 34 | 30 | 4 | 2,049,629 |
| 【1】SWOF-F_SWOF-GENIE_All-IW_Pre-Dev_Multi-Packages(0918) | 37 | 34 | 3 | 32,686,435 |
| 【2】討論／設計原意 | 1,492 | 1,266 | 226 | 87,998,166 |
| 【3】規劃合輯 | 140 | 130 | 10 | 88,976,539 |
| 【4】專業技術文檔 | 814 | 752 | 62 | 134,085,779 |

#### SWOF

| 結構桶（partition 下第一層目錄） | items | files | dirs | bytes |
|---|---:|---:|---:|---:|
| <PARTITION_ROOT> | 1 | 0 | 1 | 0 |
| AI精靈(0820) | 23 | 21 | 2 | 644,391 |
| ESM&ESMM(0820) | 8 | 6 | 2 | 295,043 |
| FABRIC_vNext(0815) | 28 | 25 | 3 | 1,086,308 |
| LOGO | 17 | 16 | 1 | 12,193,468 |
| S2E_Stack_ECP_Execution(0820) | 13 | 11 | 2 | 477,386 |
| SWOF & FABRIC討論&原意(0820更新) | 131 | 116 | 15 | 4,776,857 |
| SWOF (Semantic World OS Fabric)(0818) | 31 | 28 | 3 | 1,774,387 |
| SWOF Canonical Taxonomy vNext：7 Primary Kinds(0905) | 8 | 6 | 2 | 762,144 |
| SWOF-F_SWOF-GENIE_All-IW_Pre-Dev_Multi-Packages(0918) | 45 | 40 | 5 | 33,009,702 |
| SWOF-F／SWOF／SWOF GENIE | 984 | 852 | 132 | 23,930,962 |
| SWOF-SWNMF(0909) | 71 | 59 | 12 | 2,651,330 |
| SWOF_全生命週期自舉開發(0904) | 12 | 10 | 2 | 663,248 |
| SWOF_升級規劃(0903更新) | 30 | 21 | 9 | 2,822,380 |
| SWOF／GENIE | 2,006 | 1,651 | 355 | 98,145,465 |
| 專業技術文檔 | 849 | 779 | 70 | 137,982,614 |
| 規劃合輯 | 140 | 130 | 10 | 88,976,539 |

#### AI教程_1208

| 結構桶（partition 下第一層目錄） | items | files | dirs | bytes |
|---|---:|---:|---:|---:|
| <PARTITION_ROOT> | 1 | 0 | 1 | 0 |
| 【1】FDE | 43 | 36 | 7 | 478,915 |
| 【2】开发方法 | 92 | 83 | 9 | 1,190,139 |
| 【3】AI知識庫 | 88 | 79 | 9 | 1,410,956 |
| 【4】AGENT开发 | 47 | 44 | 3 | 1,040,911 |

#### SWNF資料庫 (CONTAINER)

| 結構桶（partition 下第一層目錄） | items | files | dirs | bytes |
|---|---:|---:|---:|---:|
| <WRAPPER_ROOT> | 1 | 0 | 1 | 0 |

## 5. Owner 接受與後續邊界

- **Owner acceptance：`PENDING_OWNER_ACCEPTANCE`**。本清單是 **`PROPOSED_GEN0_PAPER` / `SCOPE_FREEZE_CANDIDATE`**，不是 Owner 已接受，也不得當成正式門檻或 Gen0 exit。
- 依 G0-02/G0-07：L1 範圍分母凍結需 Owner 一次接受；接受前只能作候選。
- **E1+ 不在本交付**：不做 E1、E2、E3、E4；不做 L2 去重、概念提取、衝突裁決、語意抽取、向量化、embedding 或任何下游帳本效果。本檔只給 E0 的 L0 盤點與 L1 範圍提案。
- 本清單沒有執行 DB 內任何程式、沒有 import、沒有解析內容、沒有修改原件；SHA-256 只讀原始 bytes 作完整性。
- 重現：在 `lanes/G0-D` 以 `python -B scan_e0.py` 重跑（或 `python -B scan_e0.py --validate-only` 只重讀已產出檔做檢查）。掃描耗時約 2.745s（僅供參考，非門檻）。
