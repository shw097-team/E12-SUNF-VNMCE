# PACK03 · 架構、契約與宿主（sunf-vnmce-v2-hmgf-ambp-20261226）

## 組件

- **Owner**：唯一最終升格、scope、K0、Frozen Oracle、rights 與 release 權威
- **AES 1.1.0 / AMBP r18**：唯一工程控制與保證核心；承接 EAG/IAG、grant/lease、RRR/ABAR/FSAR 與 loop audit
- **AES-CKRS 0.8.0**：唯一研究與證據服務；JIT O0–O8、來源定位、四軸證據；不授予執行權
- **PA-ASES Blueprint Compiler 0.6.0**：六成員 AMBP bundle 編譯、discovery、四 PACK、DAG 與 digest 驗證
- **PA-ASES FDE Stack 0.5.0**：施工、RCA、SBB、保證與 InstallLKG 的執行接縫；不取代 SUNF Runtime
- **SUNF-VNMCE V2.0-HMGF Runtime**：唯一目標產品 Runtime 與 typed domain authority；目前 HOLD 未建
- **E12-KAF Registry**：單一知識 Registry／血緣／索引投影；不可雙寫 SUNF canonical state
- **RoundGuard / Effect Ledger**：控制 effect state machine 與對帳；actual provider effect 需 RUNTIME_EFFECT scope
- **LKG / Restore / Rollback**：不可變 snapshot、checkpoint、readback、restore drill；InstallLKG≠RuntimeLKG

## 契約

- `SingleRuntime`：SUNF-VNMCE only; no second runtime/ECP/TQAEP
- `SingleControlCore`：AES 1.1.0 is the only engineering control/assurance core
- `HandoffEnvelopeV3`：strict typed request; authority_granted=false; no grant/lease
- `EffectReadback`：UNKNOWN reconcile only; NOT_APPLIED once; APPLIED requires readback
- `IndependentAssurance`：EAG/IAG hard AND, exact-set, fresh context, four axes separate
- `LKGRevokeStale`：immutable snapshot; rollback/restore drill; InstallLKG != RuntimeLKG
- `FullScopePhasedLoop`：P0-P7 phases within one loop; no scope reduction
- `OpenHoldPreservation`：all 12 OPEN_HOLD preserved and never auto-closed

## 宿主角色

- Owner：最終治理與 release 權威（ACTIVE_AUTHORITY）
- AES 1.1.0：工程控制/保證（LOCALLY_VERIFIED_TEST_ENV_ONLY）
- AES-CKRS 0.8.0：研究與證據（LOCALLY_VERIFIED_TEST_ENV_ONLY）
- Blueprint Compiler 0.6.0：AMBP 六成員 bundle 編譯（LOCALLY_VERIFIED_TEST_ENV_ONLY）
- FDE Stack 0.5.0：施工/保證/InstallLKG 接縫（LOCALLY_VERIFIED_TEST_ENV_ONLY）
- SUNF product Runtime：目標 Runtime 與 provider effect/readback（HOLD_NOT_IMPLEMENTED）
- E12-KAF product Registry：單一 Registry/store/typed edges/migration（HOLD_NOT_IMPLEMENTED）
