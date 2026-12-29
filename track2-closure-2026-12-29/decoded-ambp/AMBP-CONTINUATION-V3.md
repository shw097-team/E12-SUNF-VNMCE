# E12 Track 2 — AMBP Continuation, Coverage v2 & D2 Scope Map

- claim_ceiling: `TEST_ENV_ONLY`; additive only; sealed library untouched.
- batches: 2; items covered: 115; all clause refs resolve: True.
- 11+1: 8 verified route-contract cells + 4 typed deferrals; unprocessed cells: 0.
- D2 scope map: mapped 8/12; NO_MAPPING 4/12 = 0.3333.
- Value-field library check: 封存條款庫無明文 Φ_德/協作價值協議/value field 的 REQ/AC；依 Owner additive 指示補新條款，不回寫封存件。

## Deferrals

- **P-B07** (楞嚴經 T0945): `TYPED_DEFERRAL` — 僅有解碼字典附錄段落，不是釘版 canonical T0945 edition bytes；缺權利參照與逐項本文 span，AFC loc=UNBOUND。 Trigger: Owner OH-05 綁定 canonical T0945 edition bytes、digest、rights_ref、逐項 span 與逐字 quote 校驗；在此之前維持 typed deferral。
- **P-D09** (太乙金華宗旨): `TYPED_DEFERRAL` — 來源版次 MISSING；本地僅有 profile 路由列與二手解碼討論，無 canonical edition、權利與 span。 Trigger: 來源版本、授權、digest 與逐字 span 綁入 rights registry 並通過核對；在此之前維持 typed deferral。
- **P-D10** (皇極經世書): `TYPED_DEFERRAL` — 來源版次 MISSING 且無 canonical edition bytes；只可保留數表結構候選，不能綁定逐字 span 或權利。 Trigger: canonical edition/digest/rights 與至少一條已核對 quote-evidence span；在此之前維持 typed deferral。
- **P-D11** (道德經): `TYPED_DEFERRAL` — 本地有 V5.5 解碼藍圖/詞表，但它是解碼藍圖非 canonical 道德經 edition，且 rights/license 與逐字本文 span 未綁定；不能冒充 edition。 Trigger: 綁定 canonical P-D11 edition bytes/digest/rights/license，並把 V5.5 暫定 crosswalk 與逐字 span 對齊；在此之前維持 typed deferral。
