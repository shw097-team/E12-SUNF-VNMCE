# E12 & SUNF-VNMCE｜AES × AES-CKRS LOOP 研究與交付

> **研究狀態**：候選架構整合報告與本地驗證包；**不是**正式產品、Owner 核准、J5 或 production release。  
> **Claim ceiling**：`TEST_ENV_ONLY` / `LOCAL_RESEARCH_NOT_HOST_ATTESTATION`  
> **研究日期**：2026-12-24（Asia/Taipei）  
> **Publication**：<https://github.com/shw097-team/E12-SUNF-VNMCE>（原已存在 public repo；依使用者 2026-12-24 明確授權推送原本的 repo，**不建立新 repo**）。本交付位於該 repo 的 [`master-research-2026-12-24/`](https://github.com/shw097-team/E12-SUNF-VNMCE/tree/main/master-research-2026-12-24) 子目錄；不覆寫既有 v3 主文、manifest 或分支。完整主題名仍為「E12 & SUNF-VNMCE」。

## 這是什麼

本 repo 是「**AES、AES-CKRS LOOP**」研究任務的完整交付：以 AES 1.0.0（AMBP r14）與 AES-CKRS 0.7.0 工具鏈，透過動態 DAG、多子代理並行與 append-only 計畫修訂，整合：

- v2.0-upgraded《CANONICAL PLAN｜E12-CRE V2.0 × E12-KAF × SUNF-VNMCE V2.0-HMGF》；
- 《SUNF-VNMCE V2.0-HMGF_討論》與《E12-CRE V2.0 x E12-KAF_討論》；
- `source/` 全部 **65 個實體檔案／36,542,820 bytes**（64 個唯一 SHA，1 組同檔鏡像）。

## 最重要結論

1. **採用方向**：SUNF-VNMCE V2.0-HMGF 為唯一 Runtime／作用治理；E12-CRE 為科研引擎；E12-CTFE 為 D0–D7 雙階段候選編譯；E12-KAF 為單一 append-only Registry（五類邏輯資產）；AES 是工程施工控制；AES-CKRS 是研究證據面。
2. **11+1 不是十二經**：B01–B08＋D09–D11 是十一部典籍，S12 是現代數理／科學研究域。E10、E12、PRIOR namespace 隔離。
3. **HY-LTK 與 HQMCF 都只作從屬候選 Profile**：不是第二 Runtime、第二 compiler、第九 QF 或第七 Kernel；正式狀態仍 FAIL-CLOSED。
4. **治理硬不變量**：能力≠權限；候選≠ACTIVE；預測≠效果；局部一致≠事實；硬性 AND 不得以價值分數補償；UNKNOWN 先對帳；RSI 不得自驗或改 Oracle。
5. **成熟度保守**：目前是候選架構＋本地研究／結構收據；沒有產品部署、A0–A4 效率實測或 Owner 正式核准。下一步是 W0 基線凍結與 W3 單一垂直切片。

## 先讀哪個

## 結案與移交（2026-12-24 closeout）

- [`CLOSEOUT.md`](CLOSEOUT.md) — 升格／歸位稽核、工程衛生、完整驗證與 公開出版狀態。
- [`HANDOFF.md`](HANDOFF.md) — 新 SESSION 的可執行接班入口、未完 CR 與不可越界事項。
- [`control/promotion-audit.json`](control/promotion-audit.json) — 過審項目的主用／候選／可棄層判定。
- [`control/hygiene-ledger.json`](control/hygiene-ledger.json) — 本次清理、保留與不動範圍。

1. [`research/research-report.md`](research/research-report.md) — 單一 canonical 研究報告（13 維度、全量來源覆蓋）。
2. [`deliverables/00_EXECUTIVE_REPORT.md`](deliverables/00_EXECUTIVE_REPORT.md) — 一頁總裁決。
3. [`deliverables/04_CROSS_SOURCE_ADJUDICATION.md`](deliverables/04_CROSS_SOURCE_ADJUDICATION.md) — 衝突裁決、KAF↔SUNDF、狀態 mapping、legacy 邊界。
4. [`deliverables/09_UNRESOLVED_CR_AND_DECISION_REGISTER.md`](deliverables/09_UNRESOLVED_CR_AND_DECISION_REGISTER.md) — 未決 CR／HOLD。
5. [`deliverables/10_QUICKSTART_FOR_EXTERNAL_AI_AND_ENGINEERS.md`](deliverables/10_QUICKSTART_FOR_EXTERNAL_AI_AND_ENGINEERS.md) — 給下一位 AI／工程師的接班指南。

## Repository Map

```text
README.md
research/
  research-report.md              # canonical report
  brief.json / jit-state.json     # CKRS adaptive brief + dynamic O0-O8 DAG
  source-inventory.json           # 65-file hash/bytes/lines inventory
  source-dedup.json               # 64 unique hashes + duplicate group
  report-audit.json               # strict coverage audit
  delivery-manifest.json          # CKRS manifest for research/
  lane_sunf/                      # native subagent A outputs
  lane_blueprints/                # native subagent B outputs + gap-closure
  lane_legacy/                    # native subagent C outputs
deliverables/
  00–11_*.md                      # executive, intent, requirements, architecture, roadmap...
  contracts/                      # machine-readable registers + 327-evidence ledger
control/
  G0_GOAL_CARD.json / GOAL_BINDING.json
  PLAN_REVISION_R1.json / _R2.json
  activation-R1.json / -R2.json
  aes-state.db
assurance/
  aes-version.json / ckrs-version.json / aes-doctor.json
  aes-loop-audit.json             # raw FAIL_CLOSED runtime audit (kept honestly)
  fresh-review.md / final-verification.json / secret-scan.json
harness/
  verify_delivery.py              # deterministic local checks
evidence/                         # toolchain run outputs / raw receipts
```

## 如何重跑

```powershell
# 從 repo root
python -B harness/verify_delivery.py
python -B harness/verify_delivery.py --json
```

Harness 會重算：

- `source/` 65 檔 hash/bytes/lines（只讀，要求來源位於父目錄 `../source`）；
- 327 條 evidence 的逐字引文是否位於指定行範圍；
- 65/65 檔案是否被證據覆蓋；
- CKRS strict audit、JIT COMPLETE、dynamic O1b/O3b、delivery manifest；
- AES Goal/Plan R2、T09 gap task、activation R2、claim ceiling；
- secret-scan 與必要交付是否存在。

> 此 repo **不包含**原始 `source/` 全文（含權利受限與私人材料），只公開研究報告、hash/manifest、短逐字引文與定位。要重跑來源 hash，需把 repo 放在原 `E12 & SUNF-VNMCE_Workspace/` 之下，讓 `../source` 可讀。

## 證據與方法摘要

- AES 1.0.0 / AMBP 2026.12.23-r14；CKRS 0.7.0；`doctor` `ckrs_live_binding=VERIFIED_READBACK`。
- CKRS brief：adaptive；13 requested dimensions；strict report-audit：0 missing，source coverage 1.0。
- 三條 native subagent lane：62＋145＋120＝327 條證據（325 條嚴格字元子串；2 條僅行尾空白正規化後命中），所有 quote 以程式重驗。
- AES append-only PlanRevision R1（8 tasks）→ O4 gap detection → R2（新增 T09，T05 加依賴）→ M2 activation R2；舊 activation stale。
- O4 gap closure：65 physical / 64 unique SHA、legacy 測試分母差異、AIF 上位狀態（見 `research/lane_blueprints/gap-closure.md`）。

## Claim Boundary

- `AES`／`AES-CKRS` receipts are local structural observations; not formal qualification, J5, host attestation, or Owner approval.
- CKRS strict coverage is a deterministic heuristic, not semantic truth; manual reading and quoted evidence are recorded separately.
- `AES loop audit` raw result is `ok=false / FAIL_CLOSED` because the plugin runtime itself lacks top-level EDL/TRC/JIT/trust evidence; it is retained in `evidence/aes-loop-audit.json`, not hidden or rewritten.
- No claim of physical theorem, historical proof, consciousness transfer, AGI, quantum advantage, financial benefit, or production readiness.

## 授權與再利用

本 repo 的 markdown／JSON 研究內容可作後續開發參考，但引用來源原文的權利仍歸原權利人；不得將本 repo 的短引用當作原典全文授權。任何 downstream 公開發布、訓練或商業利用，須先完成權利審查。
