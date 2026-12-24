# 02｜需求、痛點與目標

## 1. 需求層次

| 層次 | 核心需求 | 成功判準 |
|---|---|---|
| 來源治理 | 固定原文、版本、權利、定位、hash、非文字投影可重建 | 沒有來源即沒有規範；每筆 record 可反查原件 |
| 領域編譯 | 11+1 Profile 隔離；雙階段 D0–D7；IR0–IR4 一套 | 非每句都生函數；可輸出 NOT_APPLICABLE/AMBIGUOUS/REJECT |
| 知識資產 | 一套 Registry、五類邏輯資產、typed lineage/staleness | 同 ID 同版異內容 quarantine；撤銷可傳播下游 |
| 研究證據 | CKRS 四軸分開、來源可定位、反證保留 | 不把覆蓋率當真值；不以 AI 共識代替證據 |
| 工程施工 | Goal/Plan/Grant/Receipt；單一 Writer；scope 隔離 | 執行前核驗 grant；local 只 TEST_ENV_ONLY |
| Runtime | 唯一 SUNF；24 不變量、16 契約、硬性 AND 准入 | EffectReceipt/readback；UNKNOWN 先對帳；TQAEP 獨立驗收 |
| 可控演化 | 有界 RSI/蒸餾、D06/D07、版本與 rollback | 自批／無反饋/改 Oracle 一律拒 |
| 人本維運 | 單 Owner、薄整合、成熟輪子、最小充分 | 不以堆服務換取架構聲勢 |

完整 17 條需求、來源、負面案例見 `contracts/intent-goals-requirements.json`。

## 2. 痛點樹

1. **研究不複利**：無本地原文、無持久資產、反覆重建上下文 → 引入本地 corpus、Wiki、Registry、混合檢索。證據：E12 L3034–3055、L3129–3176。
2. **語義及型別塌縮**：詞面、隱喻、本體、推論、代碼不分 → 候選 sense、context、typed relation、IR、proof class 分層。證據：全域藍圖 L177–199；E12 L420–450。
3. **工程權威重複**：AES、Runtime、CTFE、KAF、Profile 都想當最終權威 → 權威矩陣與 typed handoff。證據：SUNF L14637–14669。
4. **安全與效果失焦**：只看任務完成或分數 → 24 不變量、硬性 AND、EffectReceipt、獨立驗收。證據：SUNF L14523–14575、L14752–14818。
5. **維護與供應鏈失控**：五套 DB、多個 Agent 框架、大量未證工具 → 單 Registry、local-first、成熟輪子與候選狀態。證據：E12 L2981–3000、L3233–3298、L3369–3388。

## 3. 目標與可反駁成果

- G-01 **來源到證據閉環**：所有記錄可追溯、可重算；不接受「AI 摘要即原文」。
- G-02 **可重用資產**：優先 REUSE，無適用才 ADAPT/COMPOSE/EXTEND/RESEARCH/REJECT。
- G-03 **三閉環分離**：研究閉環、工程交付閉環、Runtime 生效閉環不得混算。
- G-04 **受治理演化**：每輪有範圍、預算、停止條件、效果反饋、獨立審查與回退。
- G-05 **單 Owner 可運行**：先做最小垂直切片與 local harness，再擴域與評測。
- G-06 **成熟度誠實**：plan/schema 只證結構，不證語義真值或 production。
