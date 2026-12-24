# PLAN｜SUNF-VNMCE V2.0-HMGF 工程整合藍圖

- Goal：`G-SUNF-VNMCE-V2-HMGF-BLUEPRINT-20261224`
- Mission：`sunf-hmgf-engineering-blueprint-20261224`
- Plan：`P-SUNF-VNMCE-V2-HMGF-BLUEPRINT-R1`
- 主契約骨架：`AES_CKRS_LOOP_GLOBAL_UPGRADE_2026-12-23/deliverables/exports/CANONICAL_PLAN_E12_SUNF_V2_UPGRADED.md`
- 上位裁決：SUNF-VNMCE V2.0-HMGF ＞ E12-CRE V2.0／E12-KAF ＞ 12-EDD×HY-LTK×SUNF 全域藍圖 ＞ 12-EDD 12經字典 ＞ 道德經第一思想 ＞ HQMCF-QFC V7.0-MCF。
- 狀態邊界：研究整合報告可完成；架構選型沿用 `RECOMMENDED`；方案 `CANDIDATE`；正式產品 `HOLD`；formal release `FAIL-CLOSED`；本機收據 `TEST_ENV_ONLY`。

## 1. Outcome

交付一份可直接供工程團隊與外部 AI 使用、可審計的《SUNF-VNMCE V2.0-HMGF_工程整合藍圖》。藍圖必須以現行 CANONICAL PLAN 為骨架，吸收 E12-CRE×KAF、SUNF-HMGF 討論及下位藍圖，正式收斂以下五個上位契約章：

1. **責任邊界與權威矩陣**：Owner／AES／CKRS／12-EDD／E12-CTFE／E12-KAF／PA-ASES／FDE／SUNF-VNMCE／ONE ECP／ONE TQAEP／LKG。
2. **跨域 Handoff**：typed `HandoffEnvelope` 僅為交接申請；`requested_authority` 不是授權；版本、scope、digest、開放 CR、mapped type 缺失即拒。
3. **Effect / Readback / Reconcile**：`EffectIntent → ONE ECP／Native PEP admission → Receiver → actual readback → EffectReceipt → Reconcile`；冪等、UNKNOWN 不重送、NOT_APPLIED 有界一次重試。
4. **ONE ECP／TQAEP**：唯一正式作用准入與唯一獨立驗收法位；與 AES 工程 Grant／Lease 分域；作者不得自批；四軸與 exact-set gates 取 AND。
5. **LKG**：不可變 last-known-good 快照、版本切換、撤銷、STALE 傳播、回滾演練、復原 readback，不以「已備份」冒充「已可回滾」。

## 2. 執行波次與動態 DAG

- S00 Control：Goal/PLAN/TASKS、scope/registry、AES/CKRS 工具收據。
- S01 Inventory：六份核心來源、前 RUN 主方案、本次工作區之唯讀 hash/bytes/lines/session inventory。
- S02A–D Parallel Lanes：四位唯讀子代理分別深讀 SUNF 上位、E12 工程、下位 Profile、安全與 LKG 紅隊；各寫入 disjoint lane 目錄。
- S03 JIT Research：CKRS `brief → jit-init → O0–O8`；若 O4 有真缺口則動態加 O1b/O3b 並重讀；有低支持／高風險／決策翻轉時 O6 執行真正反查。
- S04 Blueprint：Main 單一 writer 寫成完整藍圖、研究報告、traceability matrix。
- S05 Contracts：strict schema、examples、六成員 bundle。
- S06 Harness：重算來源／bundle／DAG／JIT、跑正負 tests、loop audit；保存原始 stdout 與 exit code。
- S07 Review：fresh-context 對抗式審查；修復 blocker，保留舊版。
- S08 Publish：secret scan、delivery manifest、建立公開 GitHub repo、push、remote readback、goal 完成。

## 3. 停止與回退

- 任一必要收據缺失、schema 不合、DAG cycle、作者自簽、UNKNOWN 未對帳、LKG 未演練 → 不得宣稱 PASS；標 `HOLD`／`SAFE_HOLD`。
- 同一根因最多兩種修補策略、三輪；仍不解即保留 raw 標 `BLOCKED`。
- 任何憑證／私有原文／未授權 bytes 不進公開 repo；若 GitHub 失敗，保留本地 commit 與完整交付，不以虛假 readback 宣稱推送。
