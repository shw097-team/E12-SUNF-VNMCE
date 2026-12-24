## 8. 上位契約 V｜LKG、Revoke、STALE 與 Rollback（AES／PA canonical）

### 8.1 定義與 v3 LKGManifest

v3 的 LKG 是 **Owner／AES release authority 控制的不可變 accepted baseline**；SUNF 域只可持有綁定相同 `manifest_digest` 的域快照投影，不得擁有第二回滾權。LKG 不是 agent，也不是可以自行決策的服務。

`LKGManifest` v3 必要欄位：`schema_version=3`、`kind=LKGManifest`、`lkg_id`、`subject_digest`、`scope_digest`、`snapshot_ref`、`manifest_digest`、`version_pointer`、`aes_release_pin_ref`、`aes_delivery_manifest_ref`、`install_readback_ref`、`restore_tested`、`restore_readback_ref`、`restore_readback_digest`、`restore_observed_at`、`rollback_receipt_ref`、`effect_ledger_ref`、`preserved_history_ref`、`status ∈ {LKG,CANDIDATE,HOLD,REVOKED}`、`verified_at`。

- **canonical implementation**：PA-ASES `delivery_v1`／AES delivery flow 建置、安裝、readback、LKG rollback、reinstall；`core/release-pin.json`、`DELIVERY-MANIFEST.json`、`evidence/v1/delivery/` 作為 local receipt；SUNF target 以相同 digest 綁定 domain snapshot。
- **嚴禁**：只有備份檔／manifest rollback_ref 卻無真 readback、無 effect ledger／history、或未經 PA/AES 流程即自行宣稱 `restore_tested=true`。

### 8.2 升格為 LKG 的條件（v3）

1. candidate 已走完 AES `execute`＋`PA-ASES assure` exact-set＋fresh FSAR review＋`AES final_gate`＋`orchestrator.verify_accept(MISSION)`（scope 正確）。
2. Owner ACK 綁 `subject_digest`／`scope_digest`；所有 blocking CR 關閉；`host_authenticity_verified` 誠實記錄，不能假造 host attestation。
3. 產生不可變 `snapshot_ref`＋`manifest_digest`；擷取 `effect_ledger_ref` 與 `preserved_history_ref`；記 `aes_release_pin_ref`／`aes_delivery_manifest_ref`。
4. 執行 PA delivery build→install→readback→rollback→reinstall，保存 `install_readback_ref`、`rollback_receipt_ref`、`restore_readback_ref/digest/observed_at`。
5. CAS／fencing 原子切換版本指標；同一時刻只有一個 ACTIVE version；任何一步缺 → `HOLD`。

### 8.3 Rollback 標準程序（AES/PA + SUNF 域投影）

```text
1. STOP_NEW_EFFECTS：AES revoke/expire active grant/lease/tickets；發新 fencing
2. CHECKPOINT：保存 RoundGuard effects ledger、in-flight attempts、receipts、failure raw
3. RECONCILE_UNKNOWN：所有 UNKNOWN 先 effect_reconcile(evidence)，未結保持 SAFE_HOLD
4. SELECT_LKG：選 subject/scope/schema 相容、restore_tested 的 immutable snapshot
5. RESTORE_ISOLATED：PA delivery / domain sandbox 還原，不覆寫 active/history
6. VERIFY_DIGEST：重算 manifest/snapshot/dependency digest；比對 release pin
7. READBACK_MIN：唯讀入口／最小查詢；保存 readback_ref/digest/observed_at
8. ATOMIC_POINTER：CAS/fence 原子切回舊版；保留失敗版 raw 與原因
9. SMOKE_AND_RECONCILE：smoke、effect ledger、stale、資源對帳；寫 rollback receipt
10. INDEPENDENT_REVIEW：FSAR/AES final gate 核對；任何失敗回 SAFE_HOLD，不自動重送
```

### 8.4 STALE／Revoke 傳播（AES canonical + typed graph）

- AES plan revision／source revision／oracle／ACL／policy／capability revocation 時，依 typed edges 遞迴標 `STALE`：EvidenceClaim → DecodingRecord → AfcAsset → test／qualification → handoff → acceptance；AES plan revision 同日撤 tickets/grants/leases、review/acceptance 標 stale，保留 applied effects 與 UNKNOWN。
- 舊 accepted／qualified receipt 保留為歷史，但不得跨版本支持新 ACTIVE；重新驗證／重簽。
- 衍生索引（Wiki／FTS／圖／DuckDB／QMD）輸入 digest 改變即 stale；重建不改 canonical digest。
- SUNF 域 snapshot 若綁舊 manifest_digest → `STALE`；不得以此聲稱 LKG 已更新。
- 證據：`AES/AMBP/openspec/changes/build-aes/specs/aes/spec.md:302,356,359`；`AES/src/aes/orchestrator.py:232-260,409-423,951-1003`；`round_guard.py:464-522`。

### 8.5 目前 LKG 狀態（v3 誠實邊界）

- **已本地測試**：AES v1.0.0 loop1／AMBP r14 記載 local build/install/readback/LKG rollback/reinstall 與 manifest verify；範圍 `TEST_ENV_ONLY`、`host_authenticity_verified=false`、FSAR `LOCAL_INDEPENDENCE_NOT_HOST_ATTESTED`。
- **未成立**：SUNF 產品域 production LKG、真實 host attestation、SUNF 域 restore drill、A0–A4 淨效益、Owner ACK。
- 因此 `LKGManifest` v3 只是契約與 local receipt 綁定；不得把 local fixture 或文件宣告為 production LKG／正式 release。

**v2→v3 修正**：v2 寫「未有 LKG 實作」已不夠精確；正確是「AES/PA 具 local LKG rollback/readback implementation and receipt；SUNF 域 production LKG 尚未成立」。v3 明確把 LKG 綁到 AES/PA，不另立 OR-pipeline。

