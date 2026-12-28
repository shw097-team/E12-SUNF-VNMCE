# G0-B GAPS — 門檻表 vNext 的殘餘（Gen1 實測／Owner 整表接受）

> 範圍：本檔只列 **紙面 proposal** 已做／未做／仍需實測的界線。  
> 本 lane 未施工、未寫正式帳本、未改原件／憑證；唯一寫入為 `Gen0/lanes/G0-B/`。  
> `threshold-validation.json` 的 `PASS` 只表示 **文件與格式檢核通過**（55 列、六欄 330/330 非空、重複 ID 0、原 37 列全覆蓋、15 組衝突全對帳）；**不表示任何 runtime 門檻已達標**。

## 0. 一句話狀態

**`PAPER_SPEC_COMPLETE_PENDING_OWNER_ACCEPTANCE`；`RUNTIME_NOT_CLAIMED`；`CONDITIONAL_HOLD_ON_P0`。**

- 門檻表六欄（N/D/J/S/T/F）與衝突解在紙面已補齊。
- 所有列目前仍是 `PROPOSED_GEN0_PAPER`（0 列冒稱 `OWNER_FIXED`）；Owner 一次接受前不得當正式門檻。
- P0 未結案前，不得報可進 Gen1，也不得把本表當施工授權。

## 1. 仍需 Owner 一次接受的項目（不是逐項裁決）

Owner 只需對 `THRESHOLD-TABLE-VNEXT.tsv` 整表（55 列）＋`THRESHOLD-TABLE-VNEXT.md` §3 的 15 組衝突解做一次接受／拒絕：

1. 原 37 列（M01–M37）的主題保留與 vNext 六欄補齊方式。
2. 新增 2 列預設：
   - `SCOPE-01`：首版四新建 PAVE/IOEL/CAME/SPFR＋LAFE 第一席由既有 Codex+AES harness 承接；五面、只四新建；常駐總≤4、一期只稱規劃 3。
   - `MAKER-ID`：MAKER 預設薄 compiler（非 OS 級 ARTIFICIAL）；OS 級需 Owner 明文另案。
3. 4+1 GATE 拆成 16 列（`GATE-G1`、`GATE-G2`、`GATE-G3`、`GATE-G4`、`GATE-REG`、`GATE-BAD`、`GATE-HOLD`、`GATE-CHK`、`GATE-G4C`、`GATE-G4A`、`GATE-COST`、`GATE-CAL`、`GATE-PRE`、`GATE-PLUS1`、`GATE-AUTO`、`GATE-REENTRY`）與 `M36` 總門的組合。
4. 以下生成預設與理由（TSV `value` 欄均已明寫）：
   - `M07`：checker 處置中位≤15 分鐘；pilot n≥10、正式 n≥20；false alarm 只列參考。
   - `M10`：RTO≤4 小時、RPO≤24 小時（Gen1 首月實測校準）。
   - `M25`：核心 K0/K1 100% 過驗且不得降級；全體至少 8/12 格過驗；其餘型別化降級／延後觸發。
   - `M34`：提取五段 elapsed 預設 E0≤7d／E1≤7d／E2≤10d／E3≤7d／E4≤5d，總≤36d；E0 後只准下修；提取納入 M12 trial 池，不再另開 20% 池。
   - `M09`：整夜窗暫以本地時區 00:00–06:00 計。
   - `M04/M32`：假完成一律注入≥10、10/10 全攔、漏 1 硬門停派+RCA。
   - `M11/M30`：pilot vs 正式升格分層；E1 B 臂≥10/12（83.3%），9/12 僅歷史不同臂 smoke 不算通過。
   - `M06/M30/M32`：生產誤擋正式認證用 Wilson 95% CI 上限≤5%（0 失敗 n≥74）；E1/E3 lab false-block 只記 count/CI，不硬判。
   - `M12`：單一 monthly-plan-ledger；E1–E3＋提取＋RSI 共用 trial 池；週≤15%、三個月累計≤30% 月額，較低者為準。
   - `M35`：封閉五類例外（意圖矛盾／不可逆／預算超限／對外發布花費／Owner-only 權限門）。
   - `GATE-COST`：某重連續 20 件殺率=0 或≥95% 觸發該重判準檢討；G4 搜尋成本起始計入軌二配額，首批實測校準。
   - `GATE-CAL`：+1 失敗件 100% 歸因三類；每 30 天或每 20 件先到者校準 judge/checker。
   - `GATE-CHK`：checker 誤放正式認證需 Wilson 95% CI 上限≤5%（0 誤放 n≥74）；未達 UNKNOWN，不得單獨放行。
5. 接受後才可把 `owner_acceptance_state` 由 `PROPOSED_GEN0_PAPER` 批次改為 `OWNER_FIXED`。

## 2. 仍需 Gen1 實測／校準（不得假稱已達標）

| 項目 | 對應列 | 目前狀態 | 需要什麼才能判 |
|---|---|---|---|
| P0 結案硬門 | M26、M27、M24 | 依輸入快照（07/01）為 ACTIVE／NOT_CLOSED；本 lane 未重跑 P0 | 雙 signed ACCEPT＋validate `--require-review` exit 0＋封存＋推送＋readback 5/5 |
| 宿主三硬測 | M22 | 未跑 | 無人登入照跑、全鏈零 UAC、Orca 全關照跑，各出可重播 log/hash/時間戳 |
| 碰觸實值 | M01–M03 | 未量測 | Gen1 事件帳、月度彙總、每工單結案數 |
| 假完成注入稽核 | M04、M05、M32 | 未注入／未跑 | 月注入≥10、10/10 全攔；記憶繞過與重複生效全量事件 0 |
| 誤擋／checker | M06、M07、M08、M23、M24 | 無樣本 | 生產月 n≥40 alarm；認證累積樣本（0 失敗 n≥74 或 Wilson 達標）；checker 中位與週佔比；shadow n≥40 |
| 心跳／備份 | M09、M10 | 未部署實測 | active mission 心跳窗；月≥1 次可驗證還原；首月校準 RTO/RPO |
| MAKER 與 E1–E3 | M11、M14、M15、M30–M33 | 無 pilot／無 epoch | MAKER pilot n≥10；正式同型 n≥20；E1 12 組、E2 12 組、E3 21 天；累積 CI |
| 額度帳 | M12、M13、M29、M34 | 無實測帳 | monthly-plan-ledger 實際 token／成本等值；常駐白名單實測；單席 baseline 與 spawn 裝載費；提取批數與 elapsed |
| 提取分母與完整性 | M18、M19 | E0 尚未執行 | L0=7,190 現況快照；L1 範圍全量；L2 收斂 0；L3 與衝突全量；抽樣只作 QA |
| 基線漂移引用閘 | M20 | lint 工具未實作／未跑 | 五數全量週報；任一非零 lint 阻擋 |
| SUNF 初步組裝前置 | M25 | 0 格過驗 | K0/K1 100% 過驗且不降級；至少 8/12 格過驗 |
| 4+1 GATE 實跑 | M36 與 16 列 `GATE-*` | 無候選件、無 GATE 版、無 +1 實驗 | 四重全 PASS、known-bad/holdout 初集、G4 搜尋收據、+1 A 實驗＋獨立驗收 |
| GATE 校準與成本 | GATE-COST、GATE-CAL、GATE-CHK | 無首批資料 | 每重成本／殺率；+1 失敗歸因；judge/checker 一致率、誤放、誤殺；G4 搜尋成本上限實測 |

## 3. 4+1 GATE 專屬殘餘（Gen0 已定紙面，Gen1 才能填實）

1. **各冊分母（冊數／概念數）**：待 E0 盤點凍結；M36 的 D 已寫「候選件總數（各冊分母待 E0 凍結）」，不假造分母。
2. **known-bad 與 holdout 初始集**：目前尚未有首批衝突登記，因此 GATE-BAD／GATE-HOLD 的內容物仍待 Gen1 首次建集；規則與失敗動作已寫死。
3. **G4 搜尋成本上限**：起始計入軌二 monthly-plan-ledger；實際上限待首批 G4 查詢實測校準（GATE-COST）。
4. **逐重自動化實作（表＋CEL/lint）**：GATE-AUTO 已定逐層標級，但實際 CEL/lint/validator 尚未施工；不得宣稱全自動。
5. **GATE 篩選力 UNVERIFIED**：尚無候選件過門資料，過門率、每重殺率、+1 失敗歸因分佈皆為 0 樣本；記 UNKNOWN，不得填假數字。
6. **checker 隔離／模型家族／校準實作**：規則寫在 J/S/F 欄，但 identity、隔離環境與校準紀錄待 Gen1 建置；未校準 checker 不得單獨放行。
7. **候選前置包／typed fail 再入場實作**：GATE-REG／GATE-REENTRY 已有欄位與狀態機規則，但尚未有實際候選件跑過。
8. **+1 獨立驗收人／席位**：規則要求非產出者，但實際人／模型配置與成本待 Gen1 指定，不能用 Owner 簽名冒充零裁決。

## 4. 本 lane 明確沒有做（防過度宣稱）

- 沒有施工五件（PAVE／IOEL／CAME／SPFR／LAFE）、沒有接線、沒有安裝引擎、沒有跑真實派工。
- 沒有寫正式帳本、沒有寫入任何憑證、沒有改 PC 原件或研究包 01–40。
- 沒有重跑 P0、沒有把 Gen0 報成出口、沒有把 vNext 報成 Owner 已接受。
- 沒有宣稱任何門檻在 runtime 已達標；所有 Gen1/E0 未跑資料在表中均為規則與預設，不是實測值。
- 沒有修改 `00_索引.md`、其他 lane 或 README；本 lane 僅交付自己的五個交付檔案（含 `threshold-validation.json`）。

## 5. 重跑檢核

使用系統指定 Python：

```text
C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe threshold-check.py
```

目前預期輸出：

```text
RESULT=PASS rows=55 six_empty=0 duplicate_id=0 original37=37/37 conflicts=15/15 gate_topics=16/16
```

此 PASS 只代表文件完整性與對帳通過；runtime 殘餘如上，不得據此宣告 Gen1 可開工或門檻已證明。
