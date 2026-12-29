# policy/ — 常設授權政策包（白話版）

**一句話**：Owner 在 2026-12-29 按了一次「接受雙升格修正＋常設規則」。這包把「常設規則」寫成機器可讀政策＋白話說明，並開好第二筆帳 `STANDING-AUTHORIZATION-ACCOUNT`。它本身**不會**升格任何東西、**不是** runtime 資格、**沒有**碰錢／發布／憑證／網路。

## Owner 授權引用

- 授權編號：`OWNER_DIRECTIVE_2026-12-29_DUAL_PROMOTION_AMENDMENT_AND_STANDING_RULE`
- 原文：`preflight/OWNER-DIRECTIVE-2026-12-29.md`（sha256 `0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe`，等於 directive JSON 的 `owner_quote_sha256`）
- Owner 指示 JSON：`preflight/OWNER-DIRECTIVE-2026-12-29.json`（sha256 `dd874ba7b94e813edfb20205356e344df7df345043df3ae509ded37a184cac0c`）
- 性質：Owner 明確指示的紀錄，不是加密簽章、不是 agent 代簽（`agent_signature_substituted=false`、`host_authenticity_verified=false`）。

## 白話摘要

1. **同範圍、同判準 → 系統自己動，Owner 只收通知。**
   未來只要還是：reference 層、`TEST_ENV_ONLY` 內、可逆、零真金、零發布；而且判準一模一樣：shadow 誤擋 Wilson 95% 上界 < 5%、n >= 40、bypass／假完成 = 0、第二席 blocking = 0、回滾實測、殘餘照列、標籤護欄機器可驗——那這樣的升格／降回／再升格，系統自動執行，Owner 只收事件呈報，不必每次按壓。
2. **想跨出去 → 自動升級呈報，不會自己動手。**
   只要碰到：runtime 資格、S3 組裝、SUNF 組裝、enforce、ACC-2、Gen2、對外發布、真錢（以及憑證），就停下來升級呈報 Owner，等 Owner 明示授權，不自動執行。
3. **runtime 硬門。**
   任何 runtime 消費之前，必須有「跨家族第二席、blocking = 0」；同模型 fresh-context（same-model bounded）不算。
4. **到期與重判。**
   shadow 累積 300 件、或 166 件 formal 真的執行時 → 自動重判下一層。30 天沒有任何觸發事件 → 標籤到期，降回 `DESIGN_ONLY`。降回後只要重新滿足全部判準，自動恢復，不用 Owner 再按。
5. **出問題自動降回。**
   內容／指紋一變 → 標籤自動失效回 shadow。shadow 確認誤擋、bypass > 0、假完成 > 0 → 自動降回未升格態，附收據＋事件呈報。下游若出現沒有加限定的「qualified」或「升格完成」講法 → 自動降回 `DESIGN_ONLY` 並留帳。
6. **紅線（引用即違規）。**
   這份升格／這包政策不得被拿來當 S3 組裝、SUNF、enforce、ACC-2、Gen2 的前提證據——引用即違規；也不含對外發布、真錢、憑證。八個代碼見 `FORBIDDEN-USES.json`：`S3_ASSEMBLY_PREMISE`, `SUNF_ASSEMBLY_PREMISE`, `ENFORCE_PREMISE`, `ACC2_PREMISE`, `GEN2_PREMISE`, `EXTERNAL_PUBLICATION`, `REAL_SPEND`, `CREDENTIAL_USE`。

## 這個包「不是」什麼

- 不是 runtime 資格，不是升格完成宣告，不是 enforcer，不是 S3/SUNF 組裝，不是 ACC-2/Gen2。
- 不花錢、不連網、不發布、不碰憑證、不改寫任何封存 bytes。
- 不 append 共用收據帳（`shared_receipt_append_done=false`，由 main 於 P07 執行）。
- `status=ACTIVE` 只表示「常設規則已入帳生效」；實際狀態變更仍由 `guardrails/controller.py` 依判準 fail-closed 執行，護欄未驗證通過前不得升格。
- G4 仍是 2/4（`delegation_decay`、`evolution_eligibility` 僅 reference-only metadata-reviewed, not implementation-proven；`permit_interception`、`effect_reconciliation` 維持 `DESIGN_ONLY`）；殘餘全照帳不關。

## 檔案與交付指紋（寫入時 sha256）

| 檔案 | 角色 | sha256 |
|---|---|---|
| `policy/STANDING-AUTHORIZATION-POLICY.json` | 政策主檔（機器可讀） | `73484f76e0df8a647cd3185331a1643ff04f82f2d223ff59ec8b2d56d1e21364` |
| `policy/FORBIDDEN-USES.json` | 結構化禁止用途（8 碼；引用即違規；綁 policy sha） | `73015b08c0b9e35d3223ff591304fa11c595c49091022a84e6dbd6158f87e1b5` |
| `policy/STANDING-AUTHORIZATION-POLICY.md` | 政策本文（人讀；含 Owner 原文 verbatim） | `4ea2cc07eaa6bfe0baf048ef97edd7539ac6eef29810686edc886440cf1344f8` |
| `ledger/STANDING-AUTHORIZATION-ACCOUNT.jsonl` | 第二筆帳（canonical JSON event ×1） | `96188ff8e9b811dc2bd3b8d44d220d1e8aaea706a91c221d40559f7dadf9ed2f` |
| `ledger/STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json` | 帳本收據（head digest、policy sha、receipt 自驗方式） | `0ed43aedf32da452a6c5e5f0933ce2f68877e4a49001756eedc07b37dcb507cc` |
| `policy/verify_policy_pack.py` | 唯讀驗證器 | （工具檔，不列入政策綁定） |
| `policy/VERIFY-RESULT.json` | 驗證器輸出 | （驗證後產生，不列入政策綁定） |

## 怎麼驗

```
python -B policy/verify_policy_pack.py
```

（用本機 python 即可；唯讀、不連網。全部 PASS 會印 `RESULT: OK`。逐項檢項：JSON 解析、policy sha256 重算與三處綁定一致、directive quote sha、verbatim 摘錄、欄位完整性、event digest 重算、receipt 自驗 sha、`shared_receipt_append_done=false`。）

## 邊界（誰可以改什麼）

- 本 lane 只寫 `policy/` 與 `ledger/STANDING-AUTHORIZATION-ACCOUNT*`；其他一律唯讀。
- 共用收據帳 append、promotion 套用、標籤 active 切換、封存，全部屬 main／guardrail lane；本包不代勞。
