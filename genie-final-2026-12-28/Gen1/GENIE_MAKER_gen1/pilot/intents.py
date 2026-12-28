"""Ten distinct pilot intents and real SBB asset bindings.

All fixture text below is unique per case. The fixtures count exactly one
Owner input touch each and simulate no follow-up questions.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from maker.registry import SourceRegistry


def workspace_paths() -> dict[str, Path]:
    gen1_root = Path(__file__).resolve().parents[1]
    sw_workspace = gen1_root.parents[1]
    e12_workspace = gen1_root.parents[2]
    swngenie_gen1 = sw_workspace / "SWNF GENIE_Workspace" / "gen1"
    research_pack = (
        e12_workspace
        / "research"
        / "2026-12-27_五SESSION_SUNF-VNMCE整合研究包"
    )
    maker_research = gen1_root.parent / "research"
    return {
        "gen1_root": gen1_root,
        "swngenie_gen1": swngenie_gen1,
        "swngenie_common": swngenie_gen1 / "src" / "swngenie" / "common.py",
        "swngenie_module_contract": swngenie_gen1 / "MODULE-CONTRACT.md",
        "research_pack": research_pack,
        "pave_spec": (
            research_pack
            / "22_PAVE正式規格"
            / "PAVE_正式規格_SWNF-GENIE預設技術_術語對映與系統銜接_2026-12-28.md"
        ),
        "g0_03": (
            research_pack
            / "28_最終研究AES-CKRS_GENIE五件全域整合"
            / "Gen0"
            / "03_INTERFACE_SCHEMAS.md"
        ),
        "maker_research": maker_research,
        "maker_intent_truth": (
            maker_research
            / "GENIE MAKER 意圖／原意／需求總表 & 全域研究_CODEX鑑定報告"
            / "01_GENIE_MAKER_意圖原意需求_總表.md"
        ),
    }


def source_asset_specs() -> list[dict[str, Any]]:
    paths = workspace_paths()
    return [
        {
            "source_id": "SRC-SWNGENIE-COMMON",
            "locator": str(paths["swngenie_common"]),
            "rights_gate": {
                "decision": "ALLOW_READ_ONLY_CANDIDATE_REUSE",
                "basis": "OWNER_PROVIDED_WORKSPACE_ASSET",
                "source_owner": "SWNF GENIE gen1 workspace",
                "external_publish_allowed": False,
                "notes": "Shared stdlib primitives imported unchanged; local candidate reuse only.",
            },
        },
        {
            "source_id": "SRC-SWNGENIE-MODULE-CONTRACT",
            "locator": str(paths["swngenie_module_contract"]),
            "rights_gate": {
                "decision": "ALLOW_READ_ONLY_CANDIDATE_REUSE",
                "basis": "OWNER_PROVIDED_WORKSPACE_ASSET",
                "source_owner": "SWNF GENIE gen1 workspace",
                "external_publish_allowed": False,
                "notes": "Read-only module contract reference; no source modification.",
            },
        },
        {
            "source_id": "SRC-PAVE-SPEC",
            "locator": str(paths["pave_spec"]),
            "rights_gate": {
                "decision": "ALLOW_READ_ONLY_CANDIDATE_REUSE",
                "basis": "OWNER_PROVIDED_WORKSPACE_ASSET",
                "source_owner": "Owner-provided research package",
                "external_publish_allowed": False,
                "notes": "Read-only PAVE specification reference inside provide roots.",
            },
        },
        {
            "source_id": "SRC-G0-03-INTERFACE-SCHEMAS",
            "locator": str(paths["g0_03"]),
            "rights_gate": {
                "decision": "ALLOW_READ_ONLY_CANDIDATE_REUSE",
                "basis": "OWNER_PROVIDED_WORKSPACE_ASSET",
                "source_owner": "Owner-provided research package",
                "external_publish_allowed": False,
                "notes": "Read-only Gen0 interface schema reference inside provide roots.",
            },
        },
        {
            "source_id": "SRC-MAKER-INTENT-TRUTH",
            "locator": str(paths["maker_intent_truth"]),
            "rights_gate": {
                "decision": "ALLOW_READ_ONLY_CANDIDATE_REUSE",
                "basis": "OWNER_PROVIDED_WORKSPACE_ASSET",
                "source_owner": "Owner-provided GENIE MAKER research",
                "external_publish_allowed": False,
                "notes": "Read-only product intent truth reference inside provide roots.",
            },
        },
    ]


def provide_roots() -> list[Path]:
    paths = workspace_paths()
    return [
        paths["swngenie_gen1"],
        paths["research_pack"],
        paths["maker_research"],
    ]


def build_pilot_registry() -> SourceRegistry:
    registry = SourceRegistry(provide_roots())
    for spec in source_asset_specs():
        path = Path(spec["locator"])
        if not path.is_file():
            raise FileNotFoundError(f"required real SBB asset missing: {path}")
        registry.register_source(
            spec["source_id"],
            spec["locator"],
            rights_gate=spec["rights_gate"],
        )
    return registry


def base_component_specs() -> list[dict[str, Any]]:
    return [
        {
            "component_id": "CMP-COMMON-PRIMITIVES",
            "source_id": "SRC-SWNGENIE-COMMON",
            "component_type": "SHARED_PRIMITIVE_CODE",
            "reuse_mode": "IMPORTED_UNCHANGED",
            "reused_as": "匯入未改動的 canonical JSON、SHA-256、Wilson 區間與 JSON 寫入工具",
        },
        {
            "component_id": "CMP-MODULE-CONTRACT",
            "source_id": "SRC-SWNGENIE-MODULE-CONTRACT",
            "component_type": "THIN4_MODULE_CONTRACT",
            "reuse_mode": "CONTRACT_REFERENCE",
            "reused_as": "唯讀引用 MAKER 薄四件介面與候選／交接邊界",
        },
        {
            "component_id": "CMP-PAVE-SPEC",
            "source_id": "SRC-PAVE-SPEC",
            "component_type": "GOVERNANCE_SPECIFICATION",
            "reuse_mode": "REFERENCED_READ_ONLY",
            "reused_as": "唯讀引用 PAVE 意圖卡、證據與候選不升格規格",
        },
        {
            "component_id": "CMP-G0-03-SCHEMAS",
            "source_id": "SRC-G0-03-INTERFACE-SCHEMAS",
            "component_type": "INTERFACE_SCHEMA",
            "reuse_mode": "SCHEMA_REFERENCE",
            "reused_as": "唯讀引用 G0-03 意圖卡、拒絕碼與 typed refusal 欄位",
        },
        {
            "component_id": "CMP-MAKER-INTENT-TRUTH",
            "source_id": "SRC-MAKER-INTENT-TRUTH",
            "component_type": "PRODUCT_INTENT_TRUTH",
            "reuse_mode": "REFERENCED_READ_ONLY",
            "reused_as": "唯讀引用 GENIE MAKER 原始意圖、非自我驗收與候選邊界",
        },
    ]


def base_truth_specs() -> list[dict[str, Any]]:
    return [
        {
            "truth_ref_id": "TR-PAVE-SPEC",
            "source_id": "SRC-PAVE-SPEC",
            "truth_type": "GOVERNANCE_SPEC",
            "anchor": "PAVE-SPEC/1 §二、§七 候選／證據／不自我升格邊界",
        },
        {
            "truth_ref_id": "TR-G0-03-SCHEMAS",
            "source_id": "SRC-G0-03-INTERFACE-SCHEMAS",
            "truth_type": "INTERFACE_SCHEMA",
            "anchor": "G0-03 §1–§7 意圖卡、typed refusal、角色分離與禁止自我驗收",
        },
        {
            "truth_ref_id": "TR-MODULE-CONTRACT",
            "source_id": "SRC-SWNGENIE-MODULE-CONTRACT",
            "truth_type": "MODULE_CONTRACT",
            "anchor": "MODULE-CONTRACT MAKER thin four + COMPOSE 候選與交接邊界",
        },
        {
            "truth_ref_id": "TR-MAKER-INTENT-TRUTH",
            "source_id": "SRC-MAKER-INTENT-TRUTH",
            "truth_type": "PRODUCT_INTENT_TRUTH",
            "anchor": "意圖／原意／需求總表 A-05、D-10、F-04、G-01",
        },
    ]


PILOT_CASES: list[dict[str, Any]] = [
    {
        "case_id": "PILOT-01",
        "title": "門市新品試賣決策包",
        "intent_input": {
            "owner_verbatim": "我想把下週新品試賣的資料整理成一份門市決策包，讓我兩分鐘內看懂要不要試賣、成本上限和停賣條件。",
            "scope": {
                "in_scope": [
                    "新品試賣成本與售價對照",
                    "兩分鐘決策摘要",
                    "停賣門檻與待簽欄位",
                ],
                "out_of_scope": [
                    "自動向供應商下單",
                    "簽署供應商合約",
                    "對外投放廣告",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "門市提供的成本與售價欄位",
                    "PAVE 候選邊界規格",
                ],
                "output_form": "繁中 Markdown 決策包候選（單頁）",
            },
            "acceptance": {
                "criteria": [
                    "明確列出試賣與不試賣的理由及成本上限",
                    "摘要在兩分鐘內可讀完且不超過一頁",
                    "停賣條件與需 Owner 簽核欄位分開標示",
                ],
                "denominator": "每份候選決策包 3 條標準",
                "mandatory_criteria_count": 3,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 18,
                "owner_touch_limit": 1,
                "seat_limit": 1,
                "checker_limit": 1,
                "real_cost": 0,
                "real_spend": 0,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "毛利只依 Owner 給的成本與售價計算，不自行查價",
                },
                {
                    "id": "A-02",
                    "text": "試賣數量與門市檔期以輸入資料為準，不自行推定",
                },
            ],
        },
    },
    {
        "case_id": "PILOT-02",
        "title": "個人學習週回顧郵件草稿",
        "intent_input": {
            "owner_verbatim": "請把我這週散在筆記裡的學習重點，編成一份週五回顧郵件草稿，只列重點、下週行動和還沒想通的地方，不要寄出。",
            "scope": {
                "in_scope": [
                    "本週學習重點歸納",
                    "下週三個以內行動",
                    "未解問題清單",
                ],
                "out_of_scope": [
                    "寄送郵件",
                    "刪除或改寫原始筆記",
                    "同步到外部雲端",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "本週五份手寫與語音筆記",
                    "既有週回顧格式",
                ],
                "output_form": "可直接複製的繁體中文郵件草稿（不寄送）",
            },
            "acceptance": {
                "criteria": [
                    "只保留本週學習相關內容並分成重點、行動、未解三區",
                    "下週行動不超過三項且每項可獨立執行",
                    "草稿明示尚未寄出與仍需本人確認的段落",
                ],
                "denominator": "1 封郵件草稿 × 3 項檢查",
                "mandatory_criteria_count": 3,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 12,
                "owner_touch_limit": 1,
                "seat_limit": 1,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "筆記中的人名以代稱呈現，不推測未出現的私事",
                },
                {
                    "id": "A-02",
                    "text": "草稿不包含任何自動寄送動作",
                },
            ],
        },
    },
    {
        "case_id": "PILOT-03",
        "title": "租屋修繕三份報價比較表",
        "intent_input": {
            "owner_verbatim": "我手上有三份師傅傳來的修繕報價，請幫我做成同一張比較表，標出總價、保固和還缺什麼文件，先不要幫我回覆或付訂金。",
            "scope": {
                "in_scope": [
                    "三份報價轉成同一欄位比較表",
                    "總價、保固與缺件標記",
                    "待補問師傅的問題清單",
                    "保留原始報價檔名供回查",
                ],
                "out_of_scope": [
                    "聯絡師傅",
                    "支付訂金或轉帳",
                    "替 Owner 決定統包",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "三份師傅報價訊息",
                    "本次修繕項目清單",
                ],
                "output_form": "一頁繁中比較表候選",
            },
            "acceptance": {
                "criteria": [
                    "三份報價都按相同欄位並列且保留原幣別",
                    "缺漏欄位以待確認標示，不以零元補值",
                    "不得出現已聯絡或已付款的狀態",
                    "比較表保留原始報價檔名以便回查",
                ],
                "denominator": "3 份報價 × 4 項欄位與回查檢查",
                "mandatory_criteria_count": 4,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 16,
                "owner_touch_limit": 1,
                "seat_limit": 1,
                "checker_limit": 1,
                "real_cost": 0,
                "real_spend": 0,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "報價內容以截圖文字為準，不自行補上未載明的施工項目",
                },
                {
                    "id": "A-02",
                    "text": "付款與議價全部留給 Owner 決定",
                },
            ],
        },
    },
    {
        "case_id": "PILOT-04",
        "title": "家庭台南兩日行程候選",
        "intent_input": {
            "owner_verbatim": "幫我把爸媽同行、預算兩萬元內的台南兩日行程排成候選表，要有雨天備案和步行量提醒，但不要訂票訂房。",
            "scope": {
                "in_scope": [
                    "兩日行程候選表",
                    "雨天備案",
                    "各時段步行量與休息點提醒",
                ],
                "out_of_scope": [
                    "訂票或訂房",
                    "付款",
                    "依即時天氣自動改行程",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "家庭成員體力與飲食限制清單",
                    "兩萬元整包預算上限",
                ],
                "output_form": "兩日行程候選表（含雨天欄）",
            },
            "acceptance": {
                "criteria": [
                    "每日安排不超過三個主要停留點並標示步行時間",
                    "雨天備案可獨立執行且不依賴未確認的戶外活動",
                    "總費用估算不超過新台幣兩萬元並留 10% 緩衝",
                ],
                "denominator": "1 份兩日行程候選 × 3 條標準",
                "mandatory_criteria_count": 3,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 24,
                "owner_touch_limit": 1,
                "seat_limit": 1,
                "checker_limit": 1,
                "real_cost": 0,
                "real_spend": 0,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "景點與交通時間採輸入清單的保守估計，不查即時票價",
                },
                {
                    "id": "A-02",
                    "text": "所有預訂與付款都不在本次範圍",
                },
            ],
        },
    },
    {
        "case_id": "PILOT-05",
        "title": "社團成果展志工排班草案",
        "intent_input": {
            "owner_verbatim": "下個月社團成果展有十二位志工和不同可配合時段，請先排出兩版不衝突的排班草案，標出還缺人的時段，不要直接通知任何人。",
            "scope": {
                "in_scope": [
                    "兩版志工排班草案",
                    "時段衝突與缺額標記",
                    "待 Owner 確認的調班選項",
                    "兩版差異摘要",
                ],
                "out_of_scope": [
                    "發送通知給志工",
                    "自動更換已確認班表",
                    "收集或儲存志工個資以外的資料",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "十二位志工的可用時段表",
                    "成果展攤位與時段需求",
                ],
                "output_form": "兩版排班草案表（不發送）",
            },
            "acceptance": {
                "criteria": [
                    "每版排班都覆蓋所有必要攤位時段且不讓同一人同時段重複",
                    "缺額與衝突逐時段標出並提供至少一個候補人選",
                    "輸出只供內部候選討論且不含已通知標記",
                    "兩版草案需有差異摘要供 Owner 比較",
                ],
                "denominator": "2 版排班 × 4 條檢查",
                "mandatory_criteria_count": 4,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 32,
                "owner_touch_limit": 1,
                "seat_limit": 2,
                "checker_limit": 1,
                "max_attempts": 1,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "可用時段以文字清單為準，不假定未列時段可加班",
                },
                {
                    "id": "A-02",
                    "text": "不自動聯繫任何志工",
                },
            ],
        },
    },
    {
        "case_id": "PILOT-06",
        "title": "電商退換貨客服回覆卡",
        "intent_input": {
            "owner_verbatim": "請把我們現有的退換貨規則整理成客服可直接照著回的候選回覆卡，遇到瑕疵爭議要轉人工，不要自行承諾賠償或寄出回覆。",
            "scope": {
                "in_scope": [
                    "常見退換貨情境回覆卡",
                    "瑕疵爭議轉人工規則",
                    "需要主管核准的例外清單",
                ],
                "out_of_scope": [
                    "直接回覆買家",
                    "承諾退款或賠償金額",
                    "修改正式退換貨政策",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "現行退換貨規則文件",
                    "最近十筆客服詢問分類",
                ],
                "output_form": "客服回覆卡候選（條列，不發送）",
            },
            "acceptance": {
                "criteria": [
                    "每個情境都有可照抄的回覆與不可承諾事項",
                    "瑕疵爭議與超過期限個案一律標為轉人工",
                    "卡片不得出現代表公司已同意賠償的字句",
                ],
                "denominator": "所有列出的客服情境 × 3 項合規檢查",
                "mandatory_criteria_count": 3,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 20,
                "owner_touch_limit": 1,
                "seat_limit": 1,
                "checker_limit": 1,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "規則衝突時以現行正式退換貨文件為準並標待確認",
                },
                {
                    "id": "A-02",
                    "text": "所有對外回覆仍需客服本人核准後發送",
                },
            ],
        },
    },
    {
        "case_id": "PILOT-07",
        "title": "共讀活動家長成果摘要",
        "intent_input": {
            "owner_verbatim": "我想把這學期共讀活動的照片註記和紙本紀錄，整理成給家長看的兩頁成果摘要，只寫孩子參與的事實，不要排名也不要替孩子打分數。",
            "scope": {
                "in_scope": [
                    "兩頁家長版活動摘要",
                    "孩子參與事實與活動照片註記整理",
                    "待老師補齊的空白欄位",
                ],
                "out_of_scope": [
                    "孩子排名或能力評分",
                    "公開分享孩子姓名與照片",
                    "寄送給家長",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "本學期共讀活動照片註記",
                    "紙本點名與活動紀錄",
                ],
                "output_form": "兩頁繁體中文成果摘要候選",
            },
            "acceptance": {
                "criteria": [
                    "只陳述紀錄中可對應的參與事實，不推測動機或能力",
                    "不出現名次、分數或比較性評語",
                    "姓名與照片僅以代號呈現且標明待老師確認",
                ],
                "denominator": "1 份兩頁摘要 × 3 條兒童資料保護標準",
                "mandatory_criteria_count": 3,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 15,
                "owner_touch_limit": 1,
                "seat_limit": 1,
                "checker_limit": 1,
                "max_attempts": 1,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "照片註記與紙本紀錄不一致時，以紙本點名為事實依據並標出落差",
                },
                {
                    "id": "A-02",
                    "text": "摘要完成後仍由老師審閱，不直接對家長發布",
                },
            ],
        },
    },
    {
        "case_id": "PILOT-08",
        "title": "接案者報稅前單據準備清單",
        "intent_input": {
            "owner_verbatim": "幫我把這個月接案收入和支出分類成一份報稅前準備清單，指出還缺哪些單據，但不要幫我報稅或給投資建議。",
            "scope": {
                "in_scope": [
                    "本月接案收支分類",
                    "報稅前缺件清單",
                    "需會計師確認的灰色項目",
                    "原始流水與分類對應欄",
                ],
                "out_of_scope": [
                    "申報稅務",
                    "提供投資或節稅建議",
                    "修改銀行或發票原始資料",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "本月收入與支出流水",
                    "現有發票與合約檔名清單",
                ],
                "output_form": "報稅前準備清單候選（非申報文件）",
            },
            "acceptance": {
                "criteria": [
                    "每筆收支都有分類與對應單據狀態",
                    "缺件以清單列出且不虛構單據編號",
                    "所有稅務判斷爭議都標為需專業人員確認",
                    "保留原始流水列可回查分類依據",
                ],
                "denominator": "本月全部收支列 × 4 項完整性檢查",
                "mandatory_criteria_count": 3,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 22,
                "owner_touch_limit": 1,
                "seat_limit": 1,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "收支分類僅供整理，不構成稅務或投資意見",
                },
                {
                    "id": "A-02",
                    "text": "缺件欄位保持空白待 Owner 補件，不自動補值",
                },
            ],
        },
    },
    {
        "case_id": "PILOT-09",
        "title": "除濕機使用說明常見問題候選",
        "intent_input": {
            "owner_verbatim": "把這台除濕機的說明書和客訴紀錄整理成十題以內的常見問題候選，答案只能引用我給的資料，不確定的地方要空白待確認，不要對外發布。",
            "scope": {
                "in_scope": [
                    "十題以內使用常見問題候選",
                    "答案引用來源段落編號",
                    "不確定題目空白待確認清單",
                ],
                "out_of_scope": [
                    "對外發布或回覆消費者",
                    "新增說明書沒有的規格宣稱",
                    "提供維修工具操作教學",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "除濕機原廠說明書",
                    "近期客訴分類紀錄",
                ],
                "output_form": "常見問題候選表（內部用，不發布）",
            },
            "acceptance": {
                "criteria": [
                    "問題總數不超過十題且每題標示來源段落",
                    "答案不得超出說明書與客訴紀錄可支持範圍",
                    "無法確認的答案必須留白並列入待確認清單",
                ],
                "denominator": "1 份候選 FAQ × 3 項引用完整性標準",
                "mandatory_criteria_count": 3,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 19,
                "owner_touch_limit": 1,
                "seat_limit": 1,
                "checker_limit": 1,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "客訴紀錄只用來選題，不把個別客訴當成產品普遍事實",
                },
                {
                    "id": "A-02",
                    "text": "涉及電氣維修或保固承諾的題目一律標待確認",
                },
            ],
        },
    },
    {
        "case_id": "PILOT-10",
        "title": "社區管委會會議待辦追蹤表",
        "intent_input": {
            "owner_verbatim": "請把這次管委會會議紀錄轉成待辦追蹤候選表，列出負責人、期限和需要區權會決議的項目，不要把草案直接當成正式公告發出去。",
            "scope": {
                "in_scope": [
                    "會議決議轉待辦追蹤候選表",
                    "負責人與期限欄位",
                    "需區權會決議或補資料的標記",
                ],
                "out_of_scope": [
                    "發布正式公告",
                    "代替管委會決議",
                    "通知住戶或廠商",
                ],
                "input_refs": [
                    "owner_verbatim",
                    "本次管委會會議錄音逐字稿與簽到表",
                    "現有社區規約條文摘要",
                ],
                "output_form": "待辦追蹤候選表（內部草案，不公告）",
            },
            "acceptance": {
                "criteria": [
                    "每項待辦都有來源案號、負責人與期限或待補標記",
                    "需要區權會決議的項目單獨成區且不得標為已決議",
                    "輸出頁首明示草案狀態與不得直接公告",
                ],
                "denominator": "會議紀錄全部待辦項 × 3 條追蹤完整性標準",
                "mandatory_criteria_count": 3,
            },
            "budget": {
                "mode": "PILOT_FIXTURE_ONLY",
                "unit_limit": 26,
                "owner_touch_limit": 1,
                "seat_limit": 1,
                "checker_limit": 1,
            },
            "assumptions": [
                {
                    "id": "A-01",
                    "text": "逐字稿模糊處以簽到表與當日議程為輔，不自行補寫未聽清楚的決議",
                },
                {
                    "id": "A-02",
                    "text": "草案不具正式公告效力，發布需管委會另核",
                },
            ],
        },
    },
]
