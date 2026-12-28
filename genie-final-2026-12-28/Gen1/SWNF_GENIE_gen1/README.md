# SWNF GENIE / GENIE MAKER — Gen1 私人標準收斂交付

> 狀態：`Gen1 私人標準收斂交付`（`TEST_ENV_ONLY`；`host_authenticity_verified=false`）
> Owner acceptance：`PENDING_OWNER`（未代簽）；technical pass 與 owner acceptance 分欄。

## 交付入口

- `AMBP-1.md` — 正式化 AMBP-1：C01–C16、U-01/U-02 關閉、U-03–U-06 映射。
- `HANDOFF.md` — 交接：Gen1 交付內容、五件薄核用法、ACC-0 狀態、P1 delta、ACC-1/Gen2 前置與限制（同步於 MAKER gen1）。
- `evidence/threshold-adjudication.tsv` — 55 列門檻逐列判定（N/D/J/S/T/F + 實測 + PASS/FAIL/UNKNOWN）。
- `evidence/gap-closure-gen1.tsv` — 60 列缺口銷帳（19 列 DEFERRED_TO_GEN1 全量更新）。
- `evidence/verification.json` — 35 項整票機器檢查 + pytest 145（SWNF GENIE）+ 40（MAKER）全綠。
- `evidence/host-gate.json` — M22 三硬測（headless/no-input、medium-only zero-UAC、Orca-closed）3/3，含 literal logoff 限制。
- `evidence/extraction/baseline-v1.json` + `baseline-v1/` — L0 7,190 / L1 6,918 基線 v1 候選與完整性門。
- `evidence/gate-real/` — checker 名冊、校準 n=80、known-bad 21／holdout 10、G4 真 raw hash 收據與離線限制。
- `evidence/e12/` + `artifacts/e12/` — 5 件真實候選、4+1 5/5、+1 5/5、ACC-0 登記（只登記不攔截，ACC-1/2 未開）。
- `evidence/workorder/result.json` + `artifacts/workorder/WO-GEN1-REAL-001/` — 真工單全鏈（PAVE→AES→IOEL→CAME→SPFR），Owner acceptance 待簽。
- `evidence/workorder/fake-completion-injections.json` — 假完成注入 12/12 攔截、0 漏。
- `evidence/residual-ledger.json` / `ledger/residuals.json` — 全域殘餘帳（P0 R-01..R-14 carryover 14 + Gen1 新增 9）。
- `evidence/loop-log.json` — 6 輪實際 LOOP/RCA（含 1 項誠實完整性事件與修復）。
- `evidence/p1-delta.json`、`evidence/seal/` — 出口 P1 delta 重驗、封存／本地 bare remote 推送／讀回／還原演練。
- `EXIT-REPORT.md` — 最終白話報告（封存後外部收據，非 seal commit 內檔案）。

## 重跑（於本目錄）

```powershell
$py = '<bundled python 3.12>'
$env:PYTHONDONTWRITEBYTECODE='1'; $env:PYTHONUTF8='1'
& $py -B scripts\preflight.py
& $py -B scripts\run_host_gate.py
& $py -B scripts\build_baseline.py
& $py -B scripts\build_gate_real.py
& $py -B scripts\run_e12_acc0.py
& $py -B scripts\run_workorder.py
& $py -B scripts\build_ambp1.py
& $py -B scripts\build_residuals.py
& $py -B scripts\build_loop_log.py
& $py -B scripts\build_adjudication.py
& $py -B scripts\backup_restore_drill.py
& $py -B scripts\verify_all.py
& $py -B scripts\seal_and_readback.py
```

任何元件皆不寫 `AES_Workspace`、`資料庫`、`source` 或研究包 28/39/40 原件。
