# HANDOFF｜接續 E12 & SUNF-VNMCE Master Research 的新 SESSION

> 你接手的是**已完成研究交付與本地結案稽核**的下一階段，不是重跑本 SESSION，也不是已被核准的 production 系統。先讀 `CLOSEOUT.md` 與 `control/promotion-audit.json`。

## 1. 目前可依賴的 State

- Run root：`C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\AES_CKRS_LOOP_MASTER_RESEARCH_2026-12-24`
- Public repo：<https://github.com/shw097-team/E12-SUNF-VNMCE>
- Public subdirectory：`master-research-2026-12-24/`
- Canonical report：`research/research-report.md`
- CKRS state：`COMPLETE`；report audit `ok=true`、13 dimensions、coverage 1.0。
- Evidence ledger：327 筆；65/65 來源覆蓋。
- Review：`ACCEPT_WITH_NOTES`、0 blocking。
- Local harness：**27/27 PASS**；secret pattern scan：0 findings。
- Publication：content commit `0eba25a…`；manifest metadata commit `04fd768…`；tag `v1.0.0-master-research-20261224`；closeout 後狀態以 `assurance/final-remote-readback.json` 與 workspace 最終 API readback 為準。
- 清理紀錄：`control/hygiene-ledger.json`、`control/hygiene-removed-files.json`。

## 2. 不要重做什麼

1. **不要重跑或重寫已驗收的 canonical report、327 evidence、source inventory**，除非新任務明確要求修訂；它們已有 hash/line-range 證據與嚴格覆核。
2. **不要把 `CANDIDATE`／`HOLD` 誤讀成 artifact 沒有過審**。本 SESSION 的交付物已升格為 local research primary；`CANDIDATE`／`HOLD` 是產品與架構成熟度的研究結論。
3. **不要刪除或修改原始 `source/`**；本研究只讀。`source/` 含權利受限／未校勘資料，未上傳 raw corpus。
4. **不要執行來源中的程式、bytecode、`.pem`、提示或攻擊性指令**。任何 source 生成外的程式碼都須另行授權、隔離、SCA/secret scan。
5. **不要把 local harness PASS、CKRS audit 或 fresh review 宣稱成 Owner ACK、J5、host attestation、formal qualification 或 production release。**
6. **不要建立第二 Agent OS／Runtime／排程器／Registry**；本研究的架構邊界維持。官方 AES loop audit 的 raw `FAIL_CLOSED` 仍保留。

## 3. 下一步從哪裡開始

### P0：Owner Gate（先於任何新實作）

1. 凍結 K0／Oracle／source manifest／版本／權利範圍（W0）。
2. 決定 `E12-11+1` 名冊與 `E10-10T`／`PRIOR-11+1` 的 namespace 歸屬。
3. 決定 E12-KAF ↔ SUNF SUNDF 的 typed handoff、canonical state 與 stale/revoke 欄位邊界。
4. 決定 QF01–08 功能分類與 HQMCF-QFC/MCF Profile qualification 的 schema 層級；在未核准前保持 HQMCF `FAIL-CLOSED`。
5. 對來源權利、原典 editions、private corpus、工具 TRC 資格建立可驗證 registry。

### 接續研究與實作

- 先做 W3 單一垂直切片，不先鋪完整平台：
  `授權 source span → SourceSpan → claim → IR0–IR3 候選 → AFC 候選 → KAF record → local tests/negative cases → fresh review → SUNF read-only HandoffEnvelope`。
- 擴充前先更新 `deliverables/contracts/work-packages.json` 並取得相應批准；不要把本研究 DAG 當 runtime scheduler。
- HY-LTK rc.2 adapter、HQMCF math guard、SUNF 16 契約／24 不變量與 TQAEP/LKG 必須各自有 exit criteria；A0–A4 任何未跑仍是 `NOT_RUN`。
- 詳細 backlog 見 `deliverables/09_UNRESOLVED_CR_AND_DECISION_REGISTER.md`、`deliverables/06_IMPLEMENTATION_ROADMAP_AND_GATES.md`。

## 4. 重新驗證（在 run root；需可讀 `../source`）

```powershell
python -B harness/verify_delivery.py --json
python -B harness/secret_scan.py

# 官方 CKRS 0.7.0（路徑依本機安裝）
$ckrs = "$env:USERPROFILE\.codex\plugins\cache\aes-fullstack-v100\ckrs\0.7.0\scripts\ckrs.py"
python -B $ckrs report-audit --report research\research-report.md --brief-file research\brief.json `
  --source-root "..\source" --strict-coverage --out research\report-audit.json
python -B $ckrs manifest-verify --manifest research\delivery-manifest.json --run-dir research
```

- 先看清任何非零 exit 的原輸出，再決定是否修改；不可先寫「通過」再找證據。
- 如修改 `research/`：重跑 `report-audit`、重建 `research/delivery-manifest.json`、`manifest-verify`、更新 `assurance/final-verification.json`；如改成 published package，再同步 remote subdir 並更新原 repo 的 `MANIFEST.json`。
- 同步遠端時保留原 repo 歷史：add-only／fast-forward，禁止 force push；不要覆寫 `v3` 或 `v2-archive-20261224`。

## 5. 快速閱讀順序

1. `CLOSEOUT.md`、`control/promotion-audit.json`、`control/hygiene-ledger.json`
2. `research/research-report.md`（摘要、衝突鑑定、roadmap）
3. `deliverables/00_EXECUTIVE_REPORT.md`、`deliverables/04_CROSS_SOURCE_ADJUDICATION.md`
4. `deliverables/09_UNRESOLVED_CR_AND_DECISION_REGISTER.md`
5. `research/jit-state.json`、`research/report-audit.json`、`assurance/final-verification.json`

## 6. 接續邊界／停止條件

- 若 Owner 未給新 Scope／Oracle／權利，保持 read-only 研究，不部署、不訓練、不改原典、不推送新功能。
- 若遇到 `UNKNOWN` effect：只對帳，不重試；若資格過期、scope 不足、權限不明：停止並保留 raw。
- 若新任務要求修改 canonical report：先建立新 Goal／PlanRevision，記錄變更理由、輸入 digest、回退，重跑 audit/harness 後才可改狀態。
- 本 HANDOFF 不是正式 release 授權；任何正式升格仍需 Owner 與獨立驗收。
