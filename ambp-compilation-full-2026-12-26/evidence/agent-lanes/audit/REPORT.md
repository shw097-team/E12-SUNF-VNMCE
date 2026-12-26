# Audit/E2E Design Lane Report（唯讀子代理 Banach）

- agent_id: 01a2afe7-54e8-7ea0-82d0-a3952900220e
- scope: Blueprint Compiler v0.6.0 contract、strict six-member bundle、verifier、negative tests、claim ceiling
- mode: read-only; no files written by subagent
- claim ceiling: TEST_ENV_ONLY

## 必須保留的 verifier 原則

1. 以 `compiler_v1.validate_bundle_v1(require_exact_six=True, require_open=True)` 作 official strict validation；不可只用寬鬆 `bundle.validate_bundle()`。
2. 六成員必須精確：`packs/01-intent-outcomes.md`、`packs/02-domain-requirements.md`、`packs/03-architecture-contracts.md`、`packs/04-implementation-verification.md`、`dag.tsv`、`discovery.json`＋`bundle.json`。不可加入 `revision.json` 第七成員；content_digest/bundle_digest 必須按 `content_digest` 先、`bundle_digest` 後的順序重算。
3. `scope_state` 必須是 OPEN 或 HOLD；`discovery.blocked=true` 或 `missing` 非空時不可 OPEN；`HOLD` 不得施工。
4. DAG 必須：task_id 唯一、dependencies known/self-check、DFS 無 cycle、每任務都能回到 root、每個 WP 有 expected/exit、write_scope 非空、DAG ID 集合等於 WP set。
5. 需求、WP、acceptance：count 固定（SUNF 62/62、E12 50/50），ID 唯一，req↔acceptance 一對一，phase 全 P0–P7 且每 phase 有 req+WP；任何 acceptance 都不得由 NOT_RUN 升為 PASS；status 只能是 MAIN_EXECUTABLE_CONSTRUCTION_REQUIREMENT。
6. 16 contracts/24 invariants/12 events：count 固定，16 個 event writer candidate 非空且每 event 恰一個；12 種事件不必 12 個不同 writer（AES-RG 可處理多事件），但每個 event 不得無 writer。
7. Tools：167/167 具名、抗降級未改、owner_gate_required=true、summary dropped=0、兩份 AMBP 文件全量出現；`Polars` 不外插。
8. Holds：status 必須 HOLD、12 個 OH-01..12、unlock/source_gaps 非空、不得由 AMBP 關閉。
9. Gaps：98，68 closed-in-doc/schema/harness + 30 partial residual；每個 gap 的 disposition/residual_hold/regression_oracle/remediation_refs 不可空。
10. Source manifest：以實際 bytes/SHA/lines 重算；不得 traversal/symlink escape；30 個 source entries（14 authority inputs + 10 derived inputs + 6 transitive read-only sources）。
11. Intent ledger：8 個 owner atoms 必須 verbatim 且被 projections 完整覆蓋；不得 AI 推論升格為 Owner explicit。
12. Docs：必須 >50KB、含主用+可執行施工、不縮小、P0–P7、TEST_ENV_ONLY、OPEN_HOLD 與全部 requirements；不得出現 `"formal_qualification": true`/`production_release: true`。
13. 外部收據：AES 1.1.0/r18、CKRS 0.8.0、Blueprint Compiler 0.6.0、FDE 0.5.0；tool receipts 不得冒充 host attestation。
14. 結案前必要：independent fresh-context review ACCEPT 0 blocking；review subject digest 必須等於當前未變更核心交付 digest；unit tests、83+ destructive negative tests、secret scan 0、report-audit strict ok、JIT COMPLETE triggered。

## 50 類 destructive negative mutation（已實作為 83 tests）

- Source drift：改 hash/bytes/lines、刪 entry、缺檔、traversal、重複 id、totals 不符。
- Bundle：缺 manifest/member、多檔案、role 空/錯、重複 path、digest/content_digest/bundle digest 竄改、schema_version/revision 型別、scope OPEN/HOLD/blocked discovery、duplicate JSON key、mission mismatch。
- DAG/WP：cycle、unknown/self dep、duplicate task、壞 header、空 expected/scope、WP count/DAG mismatch、重疊 write_scope（含父子）、phase 缺失/空 req、optional=true scope reduction。
- Requirements/Traceability：count 錯、重複 ID、錯 prefix、phase 錯、qualification 升格、缺 locator、acceptance unmapped/mismatch/promoted/count 錯、16/24/12 降級、event writer 空。
- Tools/Holds/Gaps：tool 降級/缺名/Polars/owner_gate false/duplicate；hold 關閉/少一條/unlock/binding；gap 少一條/disposition/residual 篡改。
- Claim/Docs/Intent：CEILING 移除、claim true、owner promotion 移除、no-reduction 移除、phase 移除、req 不在文件、文件過小、intent quote/verbatim/projection/status 篡改。

所有 negative tests 必須在副本／deepcopy 上執行，保留 canonical bytes；positive control 必須先通過。
