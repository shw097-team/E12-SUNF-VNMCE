# 常設授權政策包 — STANDING-AUTHORIZATION-POLICY

> 政策編號 `POL-E12-T2-HOUSE-STANDING-2026-12-29`｜生效日 `2026-12-29`｜狀態 `ACTIVE`｜宣稱上限 `TEST_ENV_ONLY`｜reference 層｜`non-runtime`
> 第二筆帳：`STANDING-AUTHORIZATION-ACCOUNT`（`ledger/STANDING-AUTHORIZATION-ACCOUNT.jsonl`；receipt：`ledger/STANDING-AUTHORIZATION-ACCOUNT-RECEIPT.json`）
> 機器可讀主檔：`policy/STANDING-AUTHORIZATION-POLICY.json`（sha256 `73484f76e0df8a647cd3185331a1643ff04f82f2d223ff59ec8b2d56d1e21364`）
> 禁止清單：`policy/FORBIDDEN-USES.json`（sha256 `73015b08c0b9e35d3223ff591304fa11c595c49091022a84e6dbd6158f87e1b5`）
> 驗證：`python -B policy/verify_policy_pack.py`（唯讀；重算全部雜湊；輸出 ASCII PASS/FAIL）

## 0. Owner 授權引用（Owner 2026-12-29 一次按壓、兩筆帳）

- 授權編號 `owner_authority_ref`：`OWNER_DIRECTIVE_2026-12-29_DUAL_PROMOTION_AMENDMENT_AND_STANDING_RULE`
- Owner 指示 JSON：`preflight/OWNER-DIRECTIVE-2026-12-29.json`（sha256 `dd874ba7b94e813edfb20205356e344df7df345043df3ae509ded37a184cac0c`）
- Owner 指示原文：`preflight/OWNER-DIRECTIVE-2026-12-29.md`（sha256 `0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe`；與 directive 之 `owner_quote_sha256` 一致，亦等於 `owner_quote` 字串 UTF-8 之 sha256）
- 性質：`RECORDED_FROM_OWNER_DIRECTIVE_NOT_CRYPTO_SIGNATURE`；`agent_signature_substituted=false`；`host_authenticity_verified=false`（非加密簽章、非代簽）
- 兩筆帳：`PROMOTION-ACCOUNT`（第一筆帳，main lane 寫入）＋`STANDING-AUTHORIZATION-ACCOUNT`（第二筆帳，本政策包 lane 寫入）
- 本政策 `status=ACTIVE` 僅指常設規則已入帳生效；**不**代表任何升格已執行或 runtime 資格。

## 1. 常設規則（Owner 原文 verbatim）

> 二、常設規則：同範圍（reference 層、TEST_ENV_ONLY 內、可逆、零真金零發布）且判準同型（shadow 誤擋 Wilson 上界<5%、n≥40、bypass/假完成 0、第二席 blocking 0、回滾實測、殘餘照列、標籤護欄機器可驗）的未來升格／降回／再升格，系統自動執行、Owner 只收事件呈報；擴張到 runtime 資格／組裝／enforce／發布／真錢自動升級呈報。寫入政策包/帳本常設區並附授權引用。

## 2. 同範圍（五條全部成立，才屬「同範圍」）

| id | code | rule_zh |
|---|---|---|
| SCOPE-01 | REFERENCE_LAYER | 僅 reference 層（qualified-reference／reference-only，non-runtime）；不得及於 runtime 資格 |
| SCOPE-02 | TEST_ENV_ONLY | 宣稱上限 TEST_ENV_ONLY 內；不得跨出 TEST_ENV_ONLY |
| SCOPE-03 | REVERSIBLE | 可逆：回滾實測可還原至前態，且不改寫任何封存 bytes |
| SCOPE-04 | ZERO_REAL_MONEY | 零真金：無實際支出、無採購、無付費 |
| SCOPE-05 | ZERO_PUBLICATION | 零發布：無對外發布、無上推 |

## 3. 判準同型（八條全部同時成立；不得放寬、不得只取部分）

| id | code | rule_zh |
|---|---|---|
| CRIT-01 | SHADOW_FALSE_BLOCK_WILSON95_UPPER_LT_5PCT | shadow 誤擋率之 Wilson 95% 上界 < 5% |
| CRIT-02 | SHADOW_N_GE_40 | shadow 真件數 n >= 40 |
| CRIT-03 | BYPASS_ZERO | bypass 穿透 = 0 |
| CRIT-04 | FAKE_COMPLETION_ZERO | 假完成 = 0 |
| CRIT-05 | SECOND_SEAT_BLOCKING_ZERO | 第二席審查 blocking = 0（same-model bounded 須明示，且不計作跨家族） |
| CRIT-06 | ROLLBACK_DRILL_REAL | 回滾實測（隔離副本還原 byte-identical、readback 通過、不重寫封存 bytes） |
| CRIT-07 | RESIDUALS_LISTED_AS_IS | 殘餘照列、不關、不假關閉（typed residuals 全列） |
| CRIT-08 | LABEL_GUARDRAILS_MACHINE_VERIFIABLE | 標籤護欄機器可驗：每件供件三件套標籤（qualified-reference＋TEST_ENV_ONLY＋non-runtime）＋禁止清單隨標籤走＋controller 正負向測試通過 |

重點數值：shadow 誤擋 Wilson 95% 上界 **< 5%**；**n >= 40**；**bypass = 0**；**假完成 = 0**；**第二席 blocking = 0**（same-model bounded 不算跨家族）；**回滾實測**；**殘餘照列**；**標籤護欄機器可驗**。

## 4. 自動執行（Owner 只收事件呈報）

| code | action_zh | owner_press_required | emits_event |
|---|---|---|---|
| AUTO_PROMOTE_SAME_SCOPE | 未來升格（同範圍、判準同型、護欄機器驗證通過） | false | true |
| AUTO_DEMOTE_SAME_SCOPE | 自動降回（判準失效／指紋變更／shadow 確認誤擋／bypass>0／假完成>0／下游無限定 claim／到期） | false | true |
| AUTO_REPROMOTE_SAME_SCOPE | 再升格（降回後重新滿足全部判準即自動恢復） | false | true |

- 同範圍＋判準同型之未來 **升格／降回／再升格**：系統自動執行，Owner 只收事件呈報（不需 Owner 逐次按壓）。
- 自動降回情境：判準失效、指紋／內容變更（標籤自動失效回 shadow）、shadow 確認誤擋、bypass > 0、假完成 > 0、下游出現無限定 qualified／升格完成、30 天到期。

## 5. 自動升級呈報（擴張；不自動執行）

| code | zh |
|---|---|
| RUNTIME_QUALIFICATION | runtime 資格（runtime qualification／runtime consumption） |
| S3_ASSEMBLY | S3 組裝 |
| SUNF_ASSEMBLY | SUNF 組裝 |
| ENFORCE | enforce（強制執行開關） |
| ACC2 | ACC-2 |
| GEN2 | Gen2 |
| EXTERNAL_PUBLICATION | 對外發布 |
| REAL_SPEND | 真錢／實際支出 |
| CREDENTIAL_USE | 憑證使用 |

- 擴張到 **runtime 資格／S3 或 SUNF 組裝／enforce／ACC-2／Gen2／對外發布／真錢**：**自動升級呈報 Owner，不自動執行**（fail-closed，等 Owner 明示授權）。
- 判不準是否屬擴張時，一律視為擴張並升級呈報。

## 6. Runtime 硬門

- **runtime 消費前，跨家族第二席 blocking = 0 為硬門**。
- **same-model bounded 不算**（fresh-context native subagent 同模型審查不滿足硬門）。
- 本政策 `runtime_consumption_allowed=false`、`runtime_gate.satisfied=false`、`fail_closed=true`。

## 7. 到期／重判／失效／恢復

| 規則 | 觸發 | 自動動作 | 需 Owner 按壓 |
|---|---|---|---|
| 重判 | shadow 累積 **300 件** | 自動重判下一層 | 否 |
| 重判 | **166 formal** 執行 | 自動重判下一層 | 否 |
| 到期 | **30 天**無觸發事件 | 標籤到期降回 `DESIGN_ONLY` | 否 |
| 恢復 | 重滿足全部判準 | 自動恢復（免 Owner 按壓） | 否 |
| 指紋釘版 | 內容／指紋變更 | 標籤自動失效回 shadow | 否 |
| shadow 缺陷 | 確認誤擋／bypass>0／假完成>0 | 自動降回未升格態＋收據＋事件呈報 | 否 |
| 無限定 claim | 下游無限定 qualified／升格完成 | 自動降回 `DESIGN_ONLY` 並留帳 | 否 |

## 8. 禁止用途（引用即違規；禁止清單跟標籤走）

規則原文（verbatim）：`禁止清單跟標籤走：本升格不得作 S3 組裝／SUNF／enforce／ACC-2／Gen2 前提證據，引用即違規；不含對外發布、真錢、憑證。`

| code | 禁止用途 |
|---|---|
| `S3_ASSEMBLY_PREMISE` | 不得作為 S3 組裝之前提證據（不得被引用為 S3 組裝的依據、前提、證據或正當性來源） |
| `SUNF_ASSEMBLY_PREMISE` | 不得作為 SUNF 組裝之前提證據（不得被引用為 SUNF 組裝的依據、前提、證據或正當性來源） |
| `ENFORCE_PREMISE` | 不得作為 enforce（強制執行／執行開關啟用）之前提證據 |
| `ACC2_PREMISE` | 不得作為 ACC-2 之前提證據 |
| `GEN2_PREMISE` | 不得作為 Gen2 之前提證據 |
| `EXTERNAL_PUBLICATION` | 不得用於對外發布（對外公開、上推、外部分享、外部轉載） |
| `REAL_SPEND` | 不得用於真錢（實際支出、採購、付費、下單） |
| `CREDENTIAL_USE` | 不得用於憑證（密鑰、token、簽章、帳密、憑證之取得、使用或替代） |

- 每一項均附文字與「**引用即違規**」；任何引用（作為前提證據／依據／前提／正當性來源）即違規。
- 結構化明細：`policy/FORBIDDEN-USES.json`（sha256 `73015b08c0b9e35d3223ff591304fa11c595c49091022a84e6dbd6158f87e1b5`），內含 `policy_ref.sha256` 綁定本政策 JSON。

## 9. References

| 對象 | 路徑 | sha256 |
|---|---|---|
| Owner directive（JSON） | `preflight/OWNER-DIRECTIVE-2026-12-29.json` | `dd874ba7b94e813edfb20205356e344df7df345043df3ae509ded37a184cac0c` |
| Owner directive（原文 md） | `preflight/OWNER-DIRECTIVE-2026-12-29.md` | `0085d5c49c196f3fc88834cad4f10887e73a19e17791eff4a388b38615cbbafe` |
| Request `E12-T2-HOUSE-DUAL-PROMOTION-REQUEST-2026-12-29` | `../track2-house-full-2026-12-29/dual-promotion-request/REQUEST-PACKAGE.json` | `4629aa48901405b5705e81d504404aa7af48d7a7aba0bdad782c08aa21190aff` |
| 前封存 room manifest（`track2-house-full-2026-12-29`，240 檔） | `../track2-house-full-2026-12-29/seal/SEAL-MANIFEST.json` | `af8e032a5cce774afb8c616adc0d615892c14a23cc67fc5329c9f686b9047b4e` |
| 前封存 residual ledger | `../track2-house-full-2026-12-29/ledger/RESIDUAL-LEDGER.json` | `ebc39a143b0fad2fceb3bb6b392051259340138963b83a9570e771765f563a6e` |
| Amendment goal card（`G-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-20261229`） | `control/GOAL_CARD.json` | `2e67ab028aaeb04fc769c4c7f9d5eb36ff5a0c4ad6d831eb22ab4dc8f7e006fe` |
| Amendment GOAL.md | `GOAL.md` | `e1aa642cdb1525e5d3c9fffec7626b8fc86b73aa388cd5ebae374d701103601d` |
| Amendment PLAN.md（`P-E12-TRACK2-HOUSE-DUAL-PROMOTION-AMENDMENT-R1`） | `PLAN.md` | `37a5843c8b1820be0768b32ab538719489a61739c250202eca27887a394ebbbd` |
| Amendment TASKS.tsv（A00–A07） | `TASKS.tsv` | `8a08496f77a2e03365a2a2fcca7144195ab3a53e893b3867b9f8da75828f601e` |
| Amendment TASK-LIST.md | `TASK-LIST.md` | `7f6440e6bd15d8959d7f9b9b5b35f68659bbbb6d10f6a4b484c92ebcd28a0c41` |
| MUST-PASS（MP-A12） | `control/MUST-PASS.json` | `ccb8bbaa16b3d2959ee4b7bf28d41026f1a06efc488077b42a1e843e87962e31` |
| 前封存 pins | `preflight/PRIOR-SEAL-PINS.json` | `fdcf436b55cf3cd76544ee02221b2e29c2c711be16af074395ab927d65e74cd3` |
| 禁止清單 | `policy/FORBIDDEN-USES.json` | `73015b08c0b9e35d3223ff591304fa11c595c49091022a84e6dbd6158f87e1b5` |

## 10. 非宣稱與限制

- 本政策不構成 runtime 資格、enforce、S3/SUNF 組裝、ACC-2/Gen2、對外發布、真錢或憑證之授權或前提證據。
- `host_authenticity_verified=false`；`owner_acceptance` 依賴 Owner 明確指示，非加密簽章。
- G4 2/4 記帳不因此變成全 MET；`permit_interception`、`effect_reconciliation` 維持 `DESIGN_ONLY`。
- 殘餘全照帳不關（皇極正文 P-D10、32 新詞、12 OPEN_HOLD、166 正式 NOT_RUN、same-model bounded、v3 骨架 38/115）。
- 不改寫任何封存 bytes；共用收據帳 append 由 main 執行（`receipt.shared_receipt_append_done=false`）。
