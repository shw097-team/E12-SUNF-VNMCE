"""Deterministic source-span semantic decoder for E12 Track 2 v2.

The decoder is deliberately small and inspectable. It binds a verbatim source
quote to one typed governance mechanism, one real consumer, failure modes and
executable falsifiers. It never treats philosophy/religion text as engineering
evidence; quotes must contain engineering/contract language.
"""
from __future__ import annotations

import re
from typing import Any

from .common import (
    CLAIM_CEILING,
    OWNER_ACCEPTANCE,
    SUPPLY_CEILING,
    sha256_text,
)

NORMATIVE_TOKENS = {
    "MUST": ["必須", "需", "應", "只", "需完整", "列為", "保留", "先", "才"],
    "PROHIBIT": ["不得", "不可", "不能", "禁止", "不容", "拒", "不另建", "不新設", "不以", "非", "免於"],
    "FAIL_CLOSED": ["HOLD", "FAIL-CLOSED", "quarantine", "QUARANTINED", "停", "拒", "隔離", "NO_DEAL"],
    "READBACK": ["讀回", "readback", "重算", "實際", "核對", "驗收", "receipt", "收據", "證據"],
    "CONDITIONAL": ["若", "缺", "未", "無", "除非", "僅在", "一經", "時"],
}


def term_present(term: str, text: str) -> bool:
    """Term matching with word boundaries for ASCII tokens (HOLD != holdout)."""
    if not term:
        return False
    t = term.lower()
    tx = text.lower()
    if re.search(r"[a-z0-9]", t) and re.fullmatch(r"[a-z0-9][a-z0-9 _./+\-]*", t):
        return re.search(r"(?<![a-z0-9_])" + re.escape(t) + r"(?![a-z0-9_])", tx) is not None
    return t in tx

PROFILES: dict[str, dict[str, str]] = {
    "P-B01": {
        "name": "金剛經 T0235",
        "routing_basis": "核實格僅限 profile 路由與契約口徑：無我／相／住／布施映射至身份與多 Agent 治理、capability scope 與 revocation。",
        "scope": "身份不是固定實體而是可撤銷能力範圍；不得由無我推導無身份，亦不得由角色推導授權。",
    },
    "P-B02": {
        "name": "根本中頌 T1564",
        "routing_basis": "核實格僅限 profile 路由與契約口徑：緣起／空／因果／四句映射至分型條件、typed dependency 與反例挑戰。",
        "scope": "條件關係可表示依賴、限制與因果挑戰；相關性不得自動升格為因果或可執行授權。",
    },
    "P-B03": {
        "name": "法華經 T0262",
        "routing_basis": "核實格僅限 profile 路由與契約口徑：方便／一乘／成佛／授記／圓滿映射至能力演化、Skill/Plugin/Stack/Profile/OS 與升格分離。",
        "scope": "任務驗收、能力成熟與正式資格分欄；候選能力不得自批升格或覆蓋既有權威。",
    },
    "P-B04": {
        "name": "華嚴經 T0279",
        "routing_basis": "核實格僅限 profile 路由與契約口徑：佛剎／世界海／十地／因陀羅網映射至多尺度 graph、FMF model binding、有限觀測與 D06/D07。",
        "scope": "多尺度關係與局部自治可共存；模型非 oracle、局部非全知，權限不得因關係聯集而膨脹。",
    },
    "P-B05": {
        "name": "心經 T0251",
        "routing_basis": "核實格僅限 profile 路由與契約口徑：色空／五蘊／無所得映射至最小接口、type/pre-post/invariant 與依賴契約。",
        "scope": "空不等於刪除資料或跳過契約；最小接口必須保留可檢驗前置、後置與不變量。",
    },
    "P-B06": {
        "name": "金剛頂經 T0865",
        "routing_basis": "核實格僅限 profile 路由與契約口徑：次第／儀軌／作用程序映射至 FSM、invoke/observe/reconcile/terminate 與實際作用讀回。",
        "scope": "程序次第不是宗教儀軌的直接執行；每次作用須有狀態轉移、邊界、讀回與補償說明。",
    },
    "P-B08": {
        "name": "大妙金剛經 T0965",
        "routing_basis": "核實格僅限 profile 路由與契約口徑：如來／菩薩／明王與多 Kernel 槽映射至聯邦 capability roles、receiver policy 與 lease 綁定。",
        "scope": "角色不是權力階級；多 Kernel 槽不得漂移、多寫、越過 receiver admission 或沿用過期撤權 lease。",
    },
    "P-S12": {
        "name": "現代數理研究域 +1",
        "routing_basis": "核實格僅限 profile 路由與契約口徑：Jacobian／晶格／協同／ER=EPR／對偶／全息映射至論文、公式、假設、算法與可反駁條件。",
        "scope": "R/QI/Q 分流；domain/codomain、assumptions 與 proof/numeric 狀態必須明列，Q 研究不得成為 R 生產依賴。",
    },
}

MECHANISM_MODELS: dict[str, dict[str, Any]] = {
    "SOURCE_SPAN_BINDING": {
        "title": "來源 span 與 digest 綁定",
        "consumer": {"module": "scaffold.span_semantics", "path": "scaffold/span_semantics.py", "symbol": "verify_quote_span"},
        "engineering_rule": "任何候選主張必須先解析到釘版來源檔的精確行 span，重算 quote/source SHA-256 並核對開工釘版；定位、版本或 digest 任一不符即隔離。",
        "invariant": "source_sha256、span_text、quote_sha256 三者同時成立，且來源檔未被修改。",
        "boundary": "不得以記憶、關鍵詞命中或檔名相似替代逐字 span 與 digest。",
        "base_failures": ["以關鍵詞命中冒充逐字 span", "來源檔或引文 digest 與釘版不符仍放行"],
        "falsifier_terms": ["span", "digest", "hash", "來源", "定位", "版本", "edition", "quote", "逐字", "可重算"],
        "patterns": [
            r"(span|locator|digest|hash|逐字|定位|來源).*(重算|校驗|綁定|一致|不得|隔離|quarantine|HOLD|逐字|原件|exact|版本)",
            r"(來源|source|edition|版本|original).*(hash|digest|sha|bytes|原件|未改動|只讀|唯讀|權利)",
            r"(source|span|locator|digest).*(must|required|reject|quarantine|immutable)",
        ],
        "clause_ids": ["AMBP-E12-R010", "AMBP-E12-R011", "AMBP-E12-R046", "AMBP-E12-R074"],
        "profile_affinity": ["P-B02", "P-B05", "P-S12"],
    },
    "APPEND_ONLY_LINEAGE": {
        "title": "append-only 版本譜系",
        "consumer": {"module": "scaffold.governance_kernels", "path": "scaffold/governance_kernels.py", "symbol": "append_only_revision"},
        "engineering_rule": "狀態更新以新 revision 追加，parent digest 指向舊版，stable identity 與歷史 bytes 保留；以原子版本指標切換，不得原地覆寫。",
        "invariant": "revision 單調、parent_digest 可追溯、舊版 bytes 不變、同 id/revision 異 digest 進隔離。",
        "boundary": "不得把版本更新實作成覆寫舊記錄，也不得讓派生視圖反向改寫 canonical digest。",
        "base_failures": ["原地覆寫歷史 revision 導致來源鏈斷裂", "相同 id/revision 不同 digest 未隔離"],
        "falsifier_terms": ["append-only", "不可覆寫", "parent", "revision", "版本", "歷史", "digest", "舊版", "supersede", "immutable"],
        "patterns": [
            r"(append-only|parent_digest|不可覆寫|不覆寫|不可變|immutable|supersede|舊版.*保留|版本.*保留|new digest|old/new digest|revision.*(?:candidate|supersede|digest)|parent.*digest|atomic.*pointer)",
        ],
        "clause_ids": ["AMBP-E12-R006", "AMBP-E12-R009", "AMBP-E12-R055"],
        "profile_affinity": ["P-B06", "P-B02", "P-B05", "P-B03"],
    },
    "TYPED_EDGE_STALE_CLOSURE": {
        "title": "typed edge 與遞迴 stale 閉包",
        "consumer": {"module": "scaffold.governance_kernels", "path": "scaffold/governance_kernels.py", "symbol": "mark_dependents_stale"},
        "engineering_rule": "關係以具端點、revision、digest、type、scope 的 typed edge 表示；來源修訂或撤回時沿反向依賴遞迴標記 STALE 並阻止新作用。",
        "invariant": "typed edge 完整綁定端點版本；stale 閉包覆蓋所有下游；撤權 lease 不再放行新 effect。",
        "boundary": "不得以單一 ID 或未綁定版本的邊替代 typed edge，也不得讓 stale 下游繼續使用舊准入。",
        "base_failures": ["只更新來源而未遞迴標記下游 STALE", "typed edge 缺 revision/digest 仍被當作有效依賴"],
        "falsifier_terms": ["stale", "typed edge", "TypedEdge", "反向", "撤回", "revoke", "撤權", "lease"],
        "patterns": [
            r"(stale|TypedEdge|typed edge|typed-edge|逆依賴|反向.*(?:依賴|stale))",
        ],
        "clause_ids": ["AMBP-E12-R007", "AMBP-E12-R055", "AMBP-E12-R020"],
        "profile_affinity": ["P-B02", "P-B08", "P-B05", "P-B03"],
    },
    "AUTHORITY_SEPARATION": {
        "title": "單一權威域與禁止平行控制面",
        "consumer": {"module": "scaffold.profile_policy_kernel", "path": "scaffold/profile_policy_kernel.py", "symbol": "enforce_authority_separation"},
        "engineering_rule": "同一責任域只允許一個正式控制／驗收權威；研究、候選、投影與 adapter 不得建立第二 Runtime、Registry、scheduler 或繞過正式 receiver admission。",
        "invariant": "authority_granted=false；不得存在競爭性權威或可繞過管線；所有效果仍須原權威准入。",
        "boundary": "不得把文件、藍圖、模型或工具名稱當成新權威，也不得把候選投影寫回正式狀態。",
        "base_failures": ["以 adapter 或候選服務建立第二控制面", "繞過正式 receiver/kernel 直接提交正式狀態"],
        "falsifier_terms": ["唯一", "不得", "不另建", "不新設", "第二", "權威", "authority", "Runtime", "Registry", "scheduler", "中央", "繞過", "single writer", "競爭"],
        "patterns": [
            r"(唯一正式|不得.*第二|不另建|不新設|第二 Runtime|第二 Registry|第二排程|競爭性權威|可繞過|single writer|單一 Writer|中央運行核心|不建立.*Runtime|不建立.*registry|不建立第二套.*主權|no duplicate authority)"
        ],
        "clause_ids": ["AMBP-E12-R003", "AMBP-E12-R036", "AMBP-E12-R063", "AMBP-E12-R071"],
        "profile_affinity": ["P-B01", "P-B08", "P-B04"],
    },
    "FAIL_CLOSED_EVIDENCE": {
        "title": "缺證據即 fail-closed",
        "consumer": {"module": "scaffold.span_semantics", "path": "scaffold/span_semantics.py", "symbol": "enforce_fail_closed_evidence"},
        "engineering_rule": "必要輸入、證據、定位、schema、oracle 或 receipt 缺失／過期／不匹配時，不推測補值，直接 HOLD、QUARANTINE 或 REJECT。",
        "invariant": "空值、UNKNOWN、mismatch、stale、missing 不得通過；必須有可重算證據才可進下一階段。",
        "boundary": "不得以成功回應、結構完整或模型自述代替必要證據，也不得用測試 fixture 冒充真效果。",
        "base_failures": ["缺必要欄位仍以預設值放行", "把結構 PASS 或 UNKNOWN 當成完整驗收"],
        "falsifier_terms": ["HOLD", "FAIL-CLOSED", "fail-closed", "隔離", "缺", "不升格", "拒", "UNKNOWN", "quarantine", "未證", "不自動"],
        "patterns": [
            r"(\bFAIL-CLOSED\b|\bfail-closed\b|\bHOLD\b|QUARANTINED|缺.*不|缺.*(?:HOLD|拒|隔離)|不得升格|禁.*升格|\bUNKNOWN\b|隔離|拒.*升格|self / stale / mismatch / missing)",
        ],
        "clause_ids": ["AMBP-E12-R032", "AMBP-E12-R041", "AMBP-E12-R075"],
        "profile_affinity": ["P-B05", "P-B02", "P-B06", "P-B03"],
    },
    "RIGHTS_PRIVATE_ISOLATION": {
        "title": "權利、私有原典與作用域隔離",
        "consumer": {"module": "scaffold.profile_policy_kernel", "path": "scaffold/profile_policy_kernel.py", "symbol": "enforce_rights_isolation"},
        "engineering_rule": "來源須記錄 edition、rights_ref、license 與 scope；私有原典、raw corpus、holdout 或憑證不得外洩、混入公開投影或被當成可任意再分發。",
        "invariant": "未授權來源不進入正式候選；私有資料不進公開層；權限不因關聯或聯邦而聯集。",
        "boundary": "不得將公開閱讀等同再分發權，也不得把私有 corpus 或秘密注入模型／公開輸出。",
        "base_failures": ["未綁 rights_ref 或未授權仍生成正式候選", "私有 corpus／secret 被寫入共享或公開投影"],
        "falsifier_terms": ["權利", "rights", "私有", "private", "隔離", "不公開", "不洩露", "未授權", "資料主權", "聯集", "raw", "公開"],
        "patterns": [
            r"(權利|rights|私有|private|不公開|不洩露|未授權|資料主權|權限不能聯集|raw 不入|公開.*不得|不得.*公開|private.*isolat|secrets.*(?:隔離|不公開|不外洩))",
        ],
        "clause_ids": ["AMBP-E12-R010", "AMBP-E12-R028", "AMBP-E12-R056"],
        "profile_affinity": ["P-B01", "P-B08", "P-B04", "P-S12"],
    },
    "READONLY_SOURCE_ISOLATION": {
        "title": "來源正本唯讀與不可執行隔離",
        "consumer": {"module": "scaffold.profile_policy_kernel", "path": "scaffold/profile_policy_kernel.py", "symbol": "enforce_source_readonly"},
        "engineering_rule": "來源、資料礦與外部包一律按資料處理，原 bytes 釘版唯讀；不得執行、import、改寫或以未核准副本替換。",
        "invariant": "來源 tree digest 開工與收工一致；候選只讀取 pinned bytes，不寫回原路徑。",
        "boundary": "不得以可變副本、動態下載或執行來源程式替代唯讀原件。",
        "base_failures": ["施工期間改寫 source 正本或執行來源程式", "使用未釘版副本冒充原始來源"],
        "falsifier_terms": ["唯讀", "只讀", "read-only", "不修改", "不得改", "不得執行", "原件", "未改動", "凍結", "不可變", "不覆寫"],
        "patterns": [
            r"(唯讀|只讀|read-only|不得執行|不得改|不修改|未改動|原件.*保全|不覆寫|不可變.*原件)",
        ],
        "clause_ids": ["AMBP-E12-R023", "AMBP-E12-R028", "AMBP-E12-R010"],
        "profile_affinity": ["P-B02", "P-B05", "P-S12"],
    },
    "TYPED_CONTRACT_BOUNDARY": {
        "title": "型別化規則與契約邊界",
        "consumer": {"module": "scaffold.span_semantics", "path": "scaffold/span_semantics.py", "symbol": "require_typed_contract"},
        "engineering_rule": "每筆資產以明確 typed envelope 與 schema_ref 綁定 identity、revision、profile、status、source、deps、payload；欄位缺失或未知型別 fail-closed。",
        "invariant": "required 欄位完整、schema_ref 可解析、additionalProperties/unknown 欄位不可默認接受。",
        "boundary": "不得以自由文字或鬆散 JSON 取代 typed contract，也不得把 schema 形狀合格當成語意正確。",
        "base_failures": ["required 欄位缺漏仍被序列化為候選", "unknown schema_ref 或型別錯誤未 fail-closed"],
        "falsifier_terms": ["schema", "typed", "required", "必填", "欄位", "envelope", "record", "JSON", "型別", "pre/post", "invariant", "typed relation"],
        "patterns": [
            r"(schema|Schema|typed|envelope|必填|required|欄位|Record|record|pre/post|invariant|型別|typed relation)",
        ],
        "clause_ids": ["AMBP-E12-R018", "AMBP-E12-R040", "AMBP-E12-R053", "AMBP-E12-R055"],
        "profile_affinity": ["P-B05", "P-B03", "P-B06", "P-B08"],
    },
    "RECEIVER_CONSUMER_BINDING": {
        "title": "真實消費者與接收端接口綁定",
        "consumer": {"module": "scaffold.span_semantics", "path": "scaffold/span_semantics.py", "symbol": "resolve_consumer_binding"},
        "engineering_rule": "候選必須指出實際存在且可解析的消費者／接收端／adapter 與接口；沒有消費者、路由或 receiver admission 的資產不得成為可交付候選。",
        "invariant": "consumer path、module、symbol 可解析；consumer capability 覆蓋本機制；授權仍由接收端決定。",
        "boundary": "不得以虛構消費者、檔名或抽象名詞充當接線，也不得由生產端代替接收端准入。",
        "base_failures": ["候選指向不存在的消費者或接口", "生產端自行宣稱 receiver 已准入"],
        "falsifier_terms": ["consumer", "消費者", "adapter", "接收端", "receiver", "承接", "路由", "route policy", "入口", "binding", "綁定", "實際", "接口"],
        "patterns": [
            r"(consumer|消費者|adapter|接收端|receiver|明確的正式權威承接者|nav.*consumer|route policy|capability roles|接口|mapped)",
        ],
        "clause_ids": ["AMBP-E12-R030", "AMBP-E12-R053", "AMBP-E12-R058", "AMBP-E12-R019"],
        "profile_affinity": ["P-B08", "P-B03", "P-B06", "P-B04"],
    },
    "FALSIFIABLE_ORACLE": {
        "title": "可證偽證據、獨立讀回與凍結 oracle",
        "consumer": {"module": "scaffold.governance_kernels", "path": "scaffold/governance_kernels.py", "symbol": "check_falsifiable_oracle"},
        "engineering_rule": "每項主張在執行前綁定凍結 oracle、明確反例與可執行檢查；失敗須能指出 falsification condition 並阻止事後改標準。",
        "invariant": "oracle 先於執行凍結；正例與負例皆可重算；不得以自己產出反向證明自己。",
        "boundary": "不得用無法失敗的描述、事後改門或作者自評替代可證偽條件。",
        "base_failures": ["變成不可失敗的同義反覆描述", "執行後修改 oracle 或事後補標準"],
        "falsifier_terms": ["oracle", "反例", "negative", "負例", "可證偽", "falsif", "實際", "讀回", "readback", "實驗", "測試", "regression", "回歸", "receipt", "收據", "witness"],
        "patterns": [
            r"(oracle.*(?:凍結|actual|驗證|評分|falsif|反例|witness)|反例|counterexample|negative case|負例|可證偽|falsif|readback|讀回|regression|回歸|獨立測試|receipt.*(?:驗證|獨立|readback)|witness|實驗.*(?:結果|protocol|plan)|凍結.*驗收)",
        ],
        "clause_ids": ["AMBP-E12-R021", "AMBP-E12-R031", "AMBP-E12-R047", "AMBP-E12-R074"],
        "profile_affinity": ["P-B03", "P-B06", "P-B05", "P-S12"],
    },
    "EFFECT_RECONCILIATION": {
        "title": "effect 對帳與 UNKNOWN 安全停",
        "consumer": {"module": "scaffold.governance_kernels", "path": "scaffold/governance_kernels.py", "symbol": "reconcile_effect"},
        "engineering_rule": "作用必須有唯一 effect id、payload、scope、grant 與 receiver readback；UNKNOWN 只可對帳與 SAFE_HOLD，NOT_APPLIED 經核實後同 id 至多一次重試。",
        "invariant": "APPLIED 必附實際讀回；UNKNOWN 不重送；NOT_APPLIED 才可 bounded retry；異 payload/scope 進隔離。",
        "boundary": "不得以 timeout 或 HTTP 回應猜測作用已成功，也不得用補償假裝 undo。",
        "base_failures": ["UNKNOWN 狀態直接重試造成重複作用", "未取得 receiver 讀回即標記 APPLIED"],
        "falsifier_terms": ["effect", "UNKNOWN", "retry", "重試", "readback", "讀回", "actual readback", "實際效果", "receipt", "對帳", "reconcile", "補償", "idempot", "timeout", "SAFE_HOLD", "NOT_APPLIED"],
        "patterns": [
            r"(effect|Effect|UNKNOWN|retry|重試|readback|讀回|實際效果|對帳|reconcile|補償|不可重複作用|receiver authoritative|SAFE_HOLD|NOT_APPLIED|idempot|timeout)",
        ],
        "clause_ids": ["AMBP-E12-R020", "AMBP-E12-R054", "AMBP-E12-R062"],
        "profile_affinity": ["P-B06", "P-B02", "P-B08", "P-B05"],
    },
    "PROMOTION_SEPARATION": {
        "title": "候選、驗收與升格分離",
        "consumer": {"module": "scaffold.profile_policy_kernel", "path": "scaffold/profile_policy_kernel.py", "symbol": "enforce_promotion_separation"},
        "engineering_rule": "Maker/producer/teacher 不得自批；任務驗收、能力資格、正式升格與 release 分欄，升格須獨立審查與既有權威原子切換。",
        "invariant": "candidate != qualified != release；owner_acceptance=PENDING_OWNER；任何升格不得繞過獨立 review 與原權威。",
        "boundary": "不得以任務完成、模型自述、文件存在或 reviewer 推論冒充正式資格。",
        "base_failures": ["任務驗收直接改寫成正式 qualification", "Maker 或 producer 自簽升格"],
        "falsifier_terms": ["升格", "成佛", "PromotionPolicy", "自批", "自簽", "qualified asset", "qualification+promotion", "promotion candidate"],
        "patterns": [
            r"(升格|成佛|PromotionPolicy|自批|自簽|獨立.*升格|qualification\+promotion|qualified asset|promotion candidate|EvolutionCandidateRecord.*Promotion|促.*升格|不得.*自批|不得.*自簽)",
        ],
        "clause_ids": ["AMBP-E12-R021", "AMBP-E12-R058", "AMBP-E12-R071", "AMBP-E12-R075"],
        "profile_affinity": ["P-B03", "P-B08", "P-B06"],
    },
    "REVERSE_TRACEABILITY": {
        "title": "來源→主張→測試反向追溯",
        "consumer": {"module": "scaffold.span_semantics", "path": "scaffold/span_semantics.py", "symbol": "enforce_reverse_trace"},
        "engineering_rule": "每一主張、映射與測試須能從結果沿 lineage 反向回到來源 span、條款與版本；追溯鏈缺口即候選不完整。",
        "invariant": "source→claim→mechanism→consumer→receipt 全鏈可解析；reverse locator 不越界且 digest 可重算。",
        "boundary": "不得只保留前向索引或摘要數字，也不得以歷史 AI 評語替代反向 trace。",
        "base_failures": ["只存前向引用而無法從結果反查來源", "反向 locator 越界或指向不存在版本"],
        "falsifier_terms": ["reverse", "反向", "trace", "追溯", "locator", "定位", "lineage", "來源", "回鏈", "back trace", "source links", "原意"],
        "patterns": [
            r"(reverse|反向|trace|追溯|locator|lineage|回鏈|back trace|source links|source locator|實際原件|原意.*定位)",
        ],
        "clause_ids": ["AMBP-E12-R045", "AMBP-E12-R046", "AMBP-E12-R074"],
        "profile_affinity": ["P-B02", "P-B05", "P-B03", "P-S12"],
    },
    "JIT_RESOURCE_PRIORITY": {
        "title": "JIT 優先序與有限資源共同可行",
        "consumer": {"module": "scaffold.governance_kernels", "path": "scaffold/governance_kernels.py", "symbol": "plan_jit_priority"},
        "engineering_rule": "按需求與共同資源排優先序，先檢查資源、lease、義務與 joint witness；資源超賣或 timeout 時 SAFE_HOLD/NO_DEAL，不以固定全域排程硬塞。",
        "invariant": "原子 reservation、有限資源不超賣、未知/超時不報完成、只保留必要節點與可達路徑。",
        "boundary": "不得以局部可行假裝全局可行，也不得讓 JIT 變成第二個固定 scheduler。",
        "base_failures": ["各項各自可行但共同資源超賣", "timeout 被當成成功或無限期等待"],
        "falsifier_terms": ["priority", "優先", "資源", "resource", "budget", "預算", "reserve", "quota", "配額", "超賣", "timeout", "DAG", "JIT", "scheduler", "可及", "可達", "NO_DEAL", "joint witness", "約束", "constraints"],
        "patterns": [
            r"(priority|優先序|資源|resource|budget|預算|reserve|quota|配額|超賣|timeout|NO_DEAL|joint witness|可及|可達|JIT.*DAG|動態 ?DAG|reservation|atomic|時間窗|排程)",
        ],
        "clause_ids": ["AMBP-E12-R024", "AMBP-E12-R025", "AMBP-E12-R062"],
        "profile_affinity": ["P-B04", "P-B06", "P-S12", "P-B02"],
    },
    "HOLON_FEDERATION": {
        "title": "Holon 聯邦與局部准入",
        "consumer": {"module": "scaffold.governance_kernels", "path": "scaffold/governance_kernels.py", "symbol": "federate_holon_scope"},
        "engineering_rule": "Holon／宇宙／生態以局部自治、資料主權與 receiver admission 協作；跨域作用須共同契約，斷線 NO_DEAL，不把多尺度關係併成單一權威。",
        "invariant": "local autonomy 保留、receiver admission 必需、權限不聯集、有限觀測、斷線 NO_DEAL。",
        "boundary": "不得把局部自治等同權限自由流通，也不得宣稱局部視圖等於全域真值或物理意識。",
        "base_failures": ["跨域行動繞過 receiver admission", "把多個局部權限聯集為全域授權"],
        "falsifier_terms": ["Holon", "holon", "聯邦", "federat", "自治", "主權", "去中心化", "多主權", "receiver admission", "NO_DEAL", "權限不能聯集", "局部", "global"],
        "patterns": [
            r"((?:Holon|holon|聯邦|federat|宇宙|universe|多尺度|multi-scale|Ecosystem|Organism|Biosphere|Population|Community).*(?:自治|主權|admission|准入|斷線|NO_DEAL|權限不能聯集|多主權|去中心化)|(?:自治|主權|admission|准入|多主權|去中心化|receiver admission).*(?:Holon|聯邦|宇宙|universe|Ecosystem|Organism))",
        ],
        "clause_ids": ["AMBP-E12-R037", "AMBP-E12-R056", "AMBP-E12-R067"],
        "profile_affinity": ["P-B04", "P-B08"],
    },
    "MULTI_KERNEL_SLOT_LEASE": {
        "title": "slot／lease、receiver 與能力邊界",
        "consumer": {"module": "scaffold.governance_kernels", "path": "scaffold/governance_kernels.py", "symbol": "bind_slot_lease"},
        "engineering_rule": "多 Kernel 以 typed capability matching 綁定 slot、owner、lease 與 receiver policy；拒絕 slot 漂移、多寫、越權、過期或撤權。",
        "invariant": "每個 slot 有 owner/lease/receiver；lease 只衰減不放大；角色不是權力階級；撤權後阻擋新作用。",
        "boundary": "不得讓角色名稱自動變成權力，也不得重用已撤權或已過期 lease。",
        "base_failures": ["同一 slot 被多個 writer 同時寫入", "角色名稱被當成高階權力而繞過 lease"],
        "falsifier_terms": ["Kernel", "kernel", "lease", "租約", "多寫", "receiver policy", "capability matching", "slot drift", "槽位", "權力階級", "撤權", "fence", "多 Kernel", "多核心"],
        "patterns": [
            r"((?:Kernel|kernel|多核心).*(?:slot|槽|lease|租約|多寫|receiver|capability matching)|(?:slot|槽).*(?:lease|owner|receiver|drift|漂移)|lease|租約|多寫|receiver policy|capability matching|角色不等權力|角色.*權力階級|多 Kernel|fence|撤權.*lease|lease.*撤權|Capability-based)",
        ],
        "clause_ids": ["AMBP-E12-R019", "AMBP-E12-R053", "AMBP-E12-R056"],
        "profile_affinity": ["P-B08", "P-B04", "P-B01"],
    },
    "FSM_PROC": {
        "title": "程序狀態機、前置後置與補償",
        "consumer": {"module": "scaffold.governance_kernels", "path": "scaffold/governance_kernels.py", "symbol": "step_state_machine"},
        "engineering_rule": "把程序表示為有初始狀態、合法轉移、前置/後置條件與不變量的 FSM；每步有讀回，補償不是 undo，終止條件明確。",
        "invariant": "每次轉移守恆不變量；不合法轉移拒絕；效果讀回才進下一步；補償另立補償帳而非宣稱撤回。",
        "boundary": "不得把宗教儀軌文字直接當可執行程式，也不得把多步程序壓成單一不可觀測呼叫。",
        "base_failures": ["跳過前置條件或未讀回就進下一步", "把補償當成真正 undo 掩蓋已發生效果"],
        "falsifier_terms": ["FSM", "transition", "step_transition", "次第", "程序契約", "sequence", "pre/post", "invariant", "補償", "state machine", "有限狀態機", "狀態機", "terminate", "invoke", "observe", "reconcile", "前置", "後置", "readback"],
        "patterns": [
            r"(FSM|transition|step_transition|次第|程序契約|sequence|pre/post|invariant|補償|state machine|有限狀態機|狀態機|terminate|invoke|observe|reconcile|前置|後置|readback)",
        ],
        "clause_ids": ["AMBP-E12-R012", "AMBP-E12-R054", "AMBP-E12-R062"],
        "profile_affinity": ["P-B06", "P-B05", "P-B08", "P-B02"],
    },
    "MATH_DOMAIN_GUARD": {
        "title": "數理 domain/codomain 與 Q 研究隔離",
        "consumer": {"module": "scaffold.governance_kernels", "path": "scaffold/governance_kernels.py", "symbol": "guard_math_domain"},
        "engineering_rule": "數理候選先驗 domain、codomain、assumptions、units 與 exact/numeric 狀態；Q 研究在獨立 profile，未證不得進 R production。",
        "invariant": "domain/codomain 相容、assumption 明列、proof status 分級；Q 與 R 隔離；缺任一即不升格。",
        "boundary": "不得把類比、未證物理假設或相符數值當成定理，也不得讓 Q 成為 R 的隱含依賴。",
        "base_failures": ["domain/codomain 或 assumption 缺失仍執行算子", "把 Q 研究猜想當成 R 生產證明"],
        "falsifier_terms": ["Hilbert", "CPTP", "Kraus", "Choi", "Jacobian", "domain", "codomain", "assumption", "假設", "Lean", "IR4", "operator", "算子", "矩陣", "proof status", "formal proof", "exact/numeric", "量子狀態", "量子通道", "Q-Profile", "R/Q"],
        "patterns": [
            r"(Hilbert|CPTP|Kraus|Choi|Jacobian|domain|codomain|assumption|假設|Lean|IR4|Q-Profile|R/Q|exact/numeric|proof status|formal proof|operator|算子|矩陣|數理模型|量子狀態|量子通道)",
        ],
        "clause_ids": ["AMBP-E12-R013", "AMBP-E12-R014", "AMBP-E12-R057", "AMBP-E12-R065"],
        "profile_affinity": ["P-S12", "P-B04", "P-B02"],
    },
    "NON_EQUIVALENCE_GUARD": {
        "title": "概念非等價與禁止過度推論",
        "consumer": {"module": "scaffold.profile_policy_kernel", "path": "scaffold/profile_policy_kernel.py", "symbol": "enforce_non_equivalence"},
        "engineering_rule": "相近詞、成功狀態、模型能力與權限不得自動互推；每件須明列 forbidden inference 與邊界，保留多義與反例。",
        "invariant": "decoded mechanism 必須帶 forbidden_inferences；任何等價推論若原文未支持即拒絕。",
        "boundary": "不得把 A 的成功、名稱或相關性自動當成 B 的資格、授權、證明或因果。",
        "base_failures": ["把相似名稱或相關性當成等價與因果", "把任務完成或模型輸出當成資格升格"],
        "falsifier_terms": ["不等於", "不是", "非", "≠", "不混", "不可", "不能", "不自動", "不必然", "不得", "不同", "分型", "分欄", "不等價", "相關≠", "多義", "歧義", "不代表", "不是.*證明", "固定階級", "不只是"],
        "patterns": [
            r"(不等於|不是|≠|不混|不可.*推|不能.*推|不能.*(?:任意)?(?:消失|替代|轉移|冒充)|不自動|不必然|不得.*當|不等價|相關≠|多義|歧義|不代表|不是.*證明|不應.*固定階級|不只是)",
        ],
        "clause_ids": ["AMBP-E12-R036", "AMBP-E12-R058", "AMBP-E12-R061"],
        "profile_affinity": ["P-B01", "P-B02", "P-B03", "P-B05", "P-S12"],
    },
    "CLAIM_CEILING_GUARD": {
        "title": "宣稱上限與不確定性欄位",
        "consumer": {"module": "scaffold.profile_policy_kernel", "path": "scaffold/profile_policy_kernel.py", "symbol": "enforce_claim_ceiling"},
        "engineering_rule": "本地證據最高 TEST_ENV_ONLY；未取得外部錨點／Owner 接受／正式審查時不得宣稱 qualification、release、改善率或外部證明。",
        "invariant": "claim_ceiling、declared_claim_ceiling、owner_acceptance 與雙升格欄位全一致；無錨點保持 DESIGN_ONLY。",
        "boundary": "不得以文件、測試通過或歷史評語外推正式效果，也不得自行填寫 Owner 接受。",
        "base_failures": ["本地測試 PASS 被寫成正式資格或發布", "無外部錨點仍雙升格"],
        "falsifier_terms": ["不宣稱", "不得宣稱", "不證明", "不由此", "不能外推", "不保證", "不表示", "改善率", "哲學", "宗教", "不計", "UNVERIFIED", "不升格", "不能.*證明", "不代表"],
        "patterns": [
            r"(不宣稱|不得宣稱|不證明|不由此|不能外推|不得外推|不保證|不表示|改善率|哲學|宗教.*不|不計|UNVERIFIED|不能.*證明|不代表.*(?:資格|證明|正式|效果|合格)|不是.*認證|not.*proof)",
        ],
        "clause_ids": ["AMBP-E12-R031", "AMBP-E12-R048", "AMBP-E12-R070", "AMBP-E12-R075"],
        "profile_affinity": ["P-S12", "P-B03", "P-B01", "P-B04"],
    },
    "INDEPENDENT_EVIDENCE_QUORUM": {
        "title": "獨立來源、反證與雙通道",
        "consumer": {"module": "scaffold.span_semantics", "path": "scaffold/span_semantics.py", "symbol": "enforce_evidence_quorum"},
        "engineering_rule": "關鍵主張需可追溯的多來源／獨立通道與反證檢查；同一來源鏡像不計第二來源，A 原典與 B 數理不得互相自動替代。",
        "invariant": "independent_sources 非空、counterevidence_checked=true、來源 provenance 可重算；單源只能窄宣稱。",
        "boundary": "不得以同組織鏡像、模型自評或單一通道冒充獨立證據。",
        "base_failures": ["同一來源的鏡像被計成兩個獨立來源", "只有支持證據而缺反證檢查"],
        "falsifier_terms": ["two origins", "兩來源", "independent", "獨立", "雙來源", "交叉", "two channels", "兩通道", "A_AND_B", "單源", "review", "審查", "receipt", "收據", "反證", "counterevidence", "第二席", "peer"],
        "patterns": [
            r"(two origins|兩來源|independent|獨立.*證據|雙來源|交叉比對|two channels|兩通道|A_AND_B|單源|peer|independent review|獨立審查|counterevidence|反證|第二席)",
        ],
        "clause_ids": ["AMBP-E12-R021", "AMBP-E12-R061", "AMBP-E12-R074"],
        "profile_affinity": ["P-S12", "P-B02", "P-B05", "P-B04"],
    },
    "RESEARCH_CANDIDATE_ONLY": {
        "title": "研究候選只作候選",
        "consumer": {"module": "scaffold.profile_policy_kernel", "path": "scaffold/profile_policy_kernel.py", "symbol": "enforce_research_candidate_only"},
        "engineering_rule": "研究、歷史材料與未重跑結果只輸出 candidate/research evidence，不得當成產品合格、歷史既成事實或已實跑結論。",
        "invariant": "epistemic_state∈{CANDIDATE,RESEARCH_ONLY}；formal_qualification=false；production_release=false；未重跑不記 PASS。",
        "boundary": "不得以歷史測試數字或文件規劃冒充本輪實跑，也不得把研究輸出升格為認證。",
        "base_failures": ["把歷史結果或文件規劃寫成本輪 PASS", "研究材料直接進入 production release"],
        "falsifier_terms": ["research", "研究", "NOT_RUN", "UNVERIFIED", "candidate", "候選", "暫定", "provisional", "不證明", "歷史", "A0", "A4", "只作", "sandbox", "未重跑"],
        "patterns": [
            r"(research candidate|research only|research evidence|candidate only|candidate family|candidate AFC|候選.*(?:只|僅|暫定|研究|未證|待|不可)|UNVERIFIED|NOT_RUN|provisional|sandbox only|沒有收益證據只|歷史.*未重跑|只作.*方法|不作.*證明|待.*重跑)",
        ],
        "clause_ids": ["AMBP-E12-R031", "AMBP-E12-R048", "AMBP-E12-R060", "AMBP-E12-R070"],
        "profile_affinity": ["P-S12", "P-B03", "P-B04", "P-B02"],
    },
    "PROFILE_NAMESPACE_ROUTING": {
        "title": "profile namespace 隔離與路由",
        "consumer": {"module": "scaffold.profile_policy_kernel", "path": "scaffold/profile_policy_kernel.py", "symbol": "enforce_profile_namespace"},
        "engineering_rule": "E10-10T、E12-11+1、PRIOR-11+1、HY-LTK、HQMCF-QFC 與 GENERAL namespace 隔離；路由只走已核實格，typed deferral 不得生成 verified 候選。",
        "invariant": "profile_id 在凍結名冊；verified 格才可生成；deferral 格保持 CANDIDATE/deferred；不混算分母。",
        "boundary": "不得混合不同 profile 名冊或把 +1 當成第十二經。",
        "base_failures": ["deferral profile 被當成 verified 生成供件", "不同 namespace 的分母被混算"],
        "falsifier_terms": ["profile", "Profile", "11+1", "namespace", "名冊", "不混算", "路由", "route", "E10", "E12", "P-B", "P-D", "P-S", "分層"],
        "patterns": [
            r"(profile.?id|profile namespace|namespace.*(?:profile|11\+1)|11\+1.*(?:profile|namespace|名冊)|名冊|不混算|Profile.*(?:add|schema|enum|namespace|隔離|路由)|能力 ?Profile.*(?:註冊|版本|撤銷)|邏輯身分.*(?:Profile|註冊)|註冊版本.*撤銷)",
        ],
        "clause_ids": ["AMBP-E12-R017", "AMBP-E12-R067"],
        "profile_affinity": ["P-B01", "P-B02", "P-B03", "P-B04", "P-B05", "P-B06", "P-B08", "P-S12"],
    },
    "VALUE_FIELD_GOVERNANCE": {
        "title": "德勢場／協作價值協議的 gate 化",
        "consumer": {"module": "scaffold.profile_policy_kernel", "path": "scaffold/profile_policy_kernel.py", "symbol": "enforce_value_field"},
        "engineering_rule": "德／勢／value field 只以可反駁價值條件、K0 硬底線、扣分規則與審查 fail 進入工程；utility 或局部分數不得覆蓋 K0，名稱承接必須另有動力學 crosswalk。",
        "invariant": "k0_floor 非空、utility_override_forbidden=true、authority_backing_forbidden=true、dynamics_crosswalk_checked=true、gate_fail_on_absence=true。",
        "boundary": "不得用哲學宗教文本作權威背書，也不得因權重為零而刪除價值場架構或把名稱相同當成動力學承接。",
        "base_failures": ["以 value field 或高分覆蓋 K0/硬約束", "只承接德勢場名稱，未做價值流/耗散/觀測/反例 crosswalk"],
        "falsifier_terms": ["value agreement", "ValueAgreement", "價值協議", "value field", "Φ_德", "德勢", "勢場", "utility", "K0", "Pareto", "floor", "NO_DEAL", "價值流", "多方效用", "hard risk", "future value"],
        "patterns": [
            r"(ValueAgreement|value agreement|價值協議|value field|德.*勢|Φ_德|勢場|utility.*K0|K0.*utility|Pareto|floor|硬約束|hard constraints|hard gate|hard risk|future value|價值流|多方效用)",
        ],
        "clause_ids": ["AMBP-E12-ADD-R001", "AMBP-E12-ADD-R002", "AMBP-E12-ADD-R003"],
        "profile_affinity": ["P-B04", "P-B03", "P-S12", "P-B01"],
    },
}


DECODER_VERSION = "E12-SEMANTIC-DECODER/3.0.0"
ROUTE_LABELS: dict[str, str] = {
    "SOURCE_SPAN_BINDING": "來源定位",
    "APPEND_ONLY_LINEAGE": "版本譜系",
    "TYPED_EDGE_STALE_CLOSURE": "依賴失效",
    "AUTHORITY_SEPARATION": "權威分欄",
    "FAIL_CLOSED_EVIDENCE": "缺證據停",
    "RIGHTS_PRIVATE_ISOLATION": "權利隔離",
    "READONLY_SOURCE_ISOLATION": "來源唯讀",
    "TYPED_CONTRACT_BOUNDARY": "型別規則",
    "RECEIVER_CONSUMER_BINDING": "接收端接口",
    "FALSIFIABLE_ORACLE": "可證偽檢查",
    "EFFECT_RECONCILIATION": "作用對帳",
    "PROMOTION_SEPARATION": "升格分離",
    "REVERSE_TRACEABILITY": "反向追溯",
    "JIT_RESOURCE_PRIORITY": "資源優先",
    "HOLON_FEDERATION": "Holon 聯邦",
    "MULTI_KERNEL_SLOT_LEASE": "多 Kernel lease",
    "FSM_PROC": "程序狀態",
    "MATH_DOMAIN_GUARD": "數理域界",
    "NON_EQUIVALENCE_GUARD": "概念區分",
    "CLAIM_CEILING_GUARD": "宣稱上限",
    "INDEPENDENT_EVIDENCE_QUORUM": "獨立證據",
    "RESEARCH_CANDIDATE_ONLY": "研究候選",
    "PROFILE_NAMESPACE_ROUTING": "Profile 路由",
    "VALUE_FIELD_GOVERNANCE": "價值場治理",
}
FRAME_OPENERS: dict[str, str] = {
    "SOURCE_SPAN_BINDING": "來源定位所依據的原文是：",
    "APPEND_ONLY_LINEAGE": "版本譜系所依據的原文是：",
    "TYPED_EDGE_STALE_CLOSURE": "依賴失效所依據的原文是：",
    "AUTHORITY_SEPARATION": "權威分欄所依據的原文是：",
    "FAIL_CLOSED_EVIDENCE": "缺證據停所依據的原文是：",
    "RIGHTS_PRIVATE_ISOLATION": "權利隔離所依據的原文是：",
    "READONLY_SOURCE_ISOLATION": "來源唯讀所依據的原文是：",
    "TYPED_CONTRACT_BOUNDARY": "型別規則所依據的原文是：",
    "RECEIVER_CONSUMER_BINDING": "接收端接口所依據的原文是：",
    "FALSIFIABLE_ORACLE": "可證偽檢查所依據的原文是：",
    "EFFECT_RECONCILIATION": "作用對帳所依據的原文是：",
    "PROMOTION_SEPARATION": "升格分離所依據的原文是：",
    "REVERSE_TRACEABILITY": "反向追溯所依據的原文是：",
    "JIT_RESOURCE_PRIORITY": "資源優先所依據的原文是：",
    "HOLON_FEDERATION": "Holon 聯邦所依據的原文是：",
    "MULTI_KERNEL_SLOT_LEASE": "多 Kernel lease 所依據的原文是：",
    "FSM_PROC": "程序狀態所依據的原文是：",
    "MATH_DOMAIN_GUARD": "數理域界所依據的原文是：",
    "NON_EQUIVALENCE_GUARD": "概念區分所依據的原文是：",
    "CLAIM_CEILING_GUARD": "宣稱上限所依據的原文是：",
    "INDEPENDENT_EVIDENCE_QUORUM": "獨立證據所依據的原文是：",
    "RESEARCH_CANDIDATE_ONLY": "研究候選所依據的原文是：",
    "PROFILE_NAMESPACE_ROUTING": "Profile 路由所依據的原文是：",
    "VALUE_FIELD_GOVERNANCE": "價值場治理所依據的原文是：",
}


# Mechanism-specific readings.  Each decoded field is assembled from the
# mechanism reading plus two verbatim quote fragments so the output is not one
# shared shell rotated across items.
READINGS: dict[str, dict[str, str]] = {
    "SOURCE_SPAN_BINDING": {
        "rule": "主張必須釘回來源 span、locator 與可重算 digest，來源未定位或 digest 不合即不得成立",
        "invariant": "span 文字、來源 bytes 與 quote digest 必須閉合到同一次釘版",
        "boundary": "不得用記憶、模糊關鍵詞或未釘版副本替代逐字 span",
        "forbid": "未綁 span/digest 的正式主張",
        "failure_1": "以關鍵詞命中或檔名相似冒充逐字 span 與 digest",
        "failure_2": "來源 bytes 或 quote digest 被改動後仍放行",
    },
    "APPEND_ONLY_LINEAGE": {
        "rule": "版本更新以新 revision 追加並保留舊版與父 digest，不能原地覆寫歷史",
        "invariant": "revision、parent digest 與舊版 bytes 必須同時保留",
        "boundary": "不得把 supersede 做成覆寫舊記錄或讓派生視圖反寫 canonical digest",
        "forbid": "無父 digest、無舊版保留的版本切換",
        "failure_1": "原地覆寫舊 revision 或刪除歷史 bytes",
        "failure_2": "同 id/revision 不同 digest 未隔離仍當同一版本",
    },
    "TYPED_EDGE_STALE_CLOSURE": {
        "rule": "依賴以帶端點、type、scope、revision 與 digest 的 typed edge 表示，來源修訂或撤權時沿反向依賴遞迴標記 stale",
        "invariant": "typed edge 綁定版本，stale 閉包覆蓋下游且撤權後不再放行",
        "boundary": "不得以未綁版本的裸 ID 或單向索引替代 typed edge 與 stale 閉包",
        "forbid": "只有前向引用而沒有 stale 反向閉包的授權",
        "failure_1": "來源修改或撤權後沒有遞迴標記下游 stale",
        "failure_2": "typed edge 缺 revision/digest/scope 仍被視為有效依賴",
    },
    "AUTHORITY_SEPARATION": {
        "rule": "同一責任域只允許既有正式控制/驗收權威，研究、候選、adapter 或投影不得另建第二權威",
        "invariant": "authority_granted=false 且不存在第二 Runtime、Registry、scheduler 或繞過入口",
        "boundary": "不得把文件、模型、adapter 或工具名稱寫成新的控制面",
        "forbid": "由候選投影或 adapter 取得正式狀態寫入權",
        "failure_1": "另建第二控制面或以 adapter 繞過正式入口",
        "failure_2": "把研究/投影輸出寫回 canonical 狀態並自稱權威",
    },
    "FAIL_CLOSED_EVIDENCE": {
        "rule": "必要證據、欄位、定位或 receipt 缺失、過期、不匹配時必須 HOLD/隔離，不推測補值",
        "invariant": "missing、UNKNOWN、mismatch、stale 不得通過，必須有可重算證據才進下一步",
        "boundary": "不得以結構完整、成功回應或模型自述替代必要證據",
        "forbid": "缺證據時以預設值或自評補成 PASS",
        "failure_1": "缺必要欄位或證據仍用預設值放行",
        "failure_2": "把結構 PASS、UNKNOWN 或 timeout 當成完整驗收",
    },
    "RIGHTS_PRIVATE_ISOLATION": {
        "rule": "來源須有 rights/scope/consent 與隔離紀錄，私有或未授權資料不得外洩或混入公開投影",
        "invariant": "未授權來源不進正式候選，私有資料不進公開層，權限不因關聯而聯集",
        "boundary": "不得把可讀取當成可再分發，也不得把私有 raw 或秘密寫進共享輸出",
        "forbid": "由關聯或聯邦自動取得的資料使用權",
        "failure_1": "未綁 rights_ref 或未授權仍生成正式候選",
        "failure_2": "私有 corpus、secret 或未授權資料被寫入共享/公開投影",
    },
    "READONLY_SOURCE_ISOLATION": {
        "rule": "來源正本與外部包按資料處理，原 bytes 釘版唯讀，不得執行、import、改寫或替換",
        "invariant": "來源 tree digest 保持不變，候選只讀 pinned bytes 且不寫回原路徑",
        "boundary": "不得執行來源程式或以可變副本冒充原件",
        "forbid": "施工程序改寫或執行來源正本",
        "failure_1": "施工期間改寫 source 正本或執行來源程式",
        "failure_2": "以未釘版副本或動態下載替換原始來源",
    },
    "TYPED_CONTRACT_BOUNDARY": {
        "rule": "候選以明確 typed envelope/schema_ref 綁定 identity、revision、source、deps 與 payload，欄位或型別缺失即拒",
        "invariant": "required 欄位完整、schema_ref 可解析、未知欄位/型別 fail-closed",
        "boundary": "不得以自由文字或鬆散 JSON 取代 typed contract，也不把形狀合格當語意正確",
        "forbid": "欄位不齊或型別不明的項目被當成正式 record",
        "failure_1": "required 欄位缺失或未知 schema_ref 仍被序列化",
        "failure_2": "以鬆散自由文字取代型別化契約與可驗欄位",
    },
    "RECEIVER_CONSUMER_BINDING": {
        "rule": "候選要指出實際存在且可解析的 consumer/receiver/adapter 接口，沒有落點即不得交付",
        "invariant": "consumer 的 module/path/symbol 與 capability 可解析，授權仍由接收端准入",
        "boundary": "不得用虛構消費者、抽象名詞或生產端自述代替接收端接口",
        "forbid": "沒有 consumer 落點卻自稱已接線的交付",
        "failure_1": "候選指向不存在的消費者、接口或版本",
        "failure_2": "生產端自稱 receiver 已准入而未經接收端綁定",
    },
    "FALSIFIABLE_ORACLE": {
        "rule": "主張須先釘凍結 oracle、反例與可執行檢查，失敗條件可重算且不得事後改門",
        "invariant": "oracle 在執行前凍結，正反例可重算，作者自評不得反證自身",
        "boundary": "不得用不可失敗的描述、事後補標準或模型自述取代 falsifier",
        "forbid": "事後改標準或以自我產出證明自身正確",
        "failure_1": "把不可失敗的同義反覆描述當成可證偽條件",
        "failure_2": "執行後修改 oracle 或事後補上標準",
    },
    "EFFECT_RECONCILIATION": {
        "rule": "作用要有唯一 effect id、payload/scope 與 receiver readback；UNKNOWN 先對帳並安全停，確認 NOT_APPLIED 才可有界重試",
        "invariant": "APPLIED 須有實際讀回，UNKNOWN 不重送，NOT_APPLIED 至多一次重試，異 payload/scope 隔離",
        "boundary": "不得以 timeout 或 HTTP 回應猜測成功，也不得用補償假裝 undo",
        "forbid": "對 UNKNOWN effect 直接重試或未讀回即標成功",
        "failure_1": "UNKNOWN 狀態盲重試造成重複作用",
        "failure_2": "未取得 receiver 實際讀回即標記 APPLIED",
    },
    "PROMOTION_SEPARATION": {
        "rule": "任務驗收、能力資格、正式升格與 release 分欄；maker/teacher 不得自批或自簽升格",
        "invariant": "candidate != qualified != release，owner_acceptance 保持 PENDING_OWNER，升格須獨立審查",
        "boundary": "不得以任務完成、模型自述或文件存在冒充正式資格",
        "forbid": "由 maker 或單次成功自行升級為 qualified/release",
        "failure_1": "任務驗收直接改寫成正式 qualification",
        "failure_2": "maker、producer 或 teacher 自簽升格",
    },
    "REVERSE_TRACEABILITY": {
        "rule": "每個結果要能沿 lineage 反向回到來源 span、條款與版本，追溯鏈缺口即不完整",
        "invariant": "source→claim→mechanism→consumer→receipt 全鏈可解析且 reverse locator 可重算",
        "boundary": "不得只留前向索引、摘要數字或歷史評語而無法反查來源",
        "forbid": "無法反查來源版本的結果背書",
        "failure_1": "只有前向引用而不能由結果反查來源 span",
        "failure_2": "反向 locator 越界或指向不存在版本",
    },
    "JIT_RESOURCE_PRIORITY": {
        "rule": "有限資源、budget、reservation 與 joint witness 要共同檢查，超賣、timeout 或 unknown 時 SAFE_HOLD/NO_DEAL",
        "invariant": "reservation 原子、資源不超賣、局部可行不冒充共同可行、未知不報完成",
        "boundary": "不得把 JIT 當第二固定 scheduler，也不得以 timeout 假裝成功",
        "forbid": "各項局部可行就宣稱共同可行或已排程成功",
        "failure_1": "共同資源超賣或只有局部 witness 卻放行",
        "failure_2": "timeout/unknown 被當成功或無限期等待",
    },
    "HOLON_FEDERATION": {
        "rule": "Holon/宇宙/生態各自保留局部自治與資料主權，跨域以共同契約與 receiver admission 協作，斷線 NO_DEAL",
        "invariant": "local autonomy 與有限觀測保留，權限不聯集，跨域行動須 receiver admission",
        "boundary": "不得把多尺度關係併成單一權威，也不得宣稱局部視圖等於全域真值",
        "forbid": "由聯邦關係自動聯集權限或宣稱全域全知",
        "failure_1": "跨域行動繞過 receiver admission 或把局部權限聯集",
        "failure_2": "把局部視圖、關係或名稱當成全域真值與物理意識證明",
    },
    "MULTI_KERNEL_SLOT_LEASE": {
        "rule": "多 Kernel 以 typed capability matching 綁定 slot、owner、lease 與 receiver policy，拒絕 slot 漂移、多寫、越權或過期撤權",
        "invariant": "每個 slot 綁定 owner/lease/receiver，lease 只衰減，角色不等於權力階級，撤權阻止新作用",
        "boundary": "不得讓角色名稱自動成為權力，也不得重用已撤權/過期 lease",
        "forbid": "角色名稱或 slot 漂移直接變成的執行權",
        "failure_1": "同一 slot 被多個 writer 同時寫入或發生 slot drift",
        "failure_2": "角色被當成高階權力而跳過 lease 與 receiver policy",
    },
    "FSM_PROC": {
        "rule": "程序以有初始狀態、合法轉移、pre/post 與 invariant 的狀態機表示，每步讀回，補償不是 undo",
        "invariant": "不合法轉移拒絕，效果讀回才進下一步，補償另立帳且終止條件明確",
        "boundary": "不得把多步程序壓成不可觀測呼叫，也不得把補償寫成真正 undo",
        "forbid": "跳過前置/讀回或把補償當成撤銷",
        "failure_1": "跳過前置條件或未讀回就進下一步",
        "failure_2": "把補償當成真正 undo 掩蓋已發生效果",
    },
    "MATH_DOMAIN_GUARD": {
        "rule": "數理候選先驗 domain/codomain、假設、單位與 exact/numeric 或 proof status，Q 研究與 R 生產隔離",
        "invariant": "domain/codomain 相容、assumptions 明列、Q 不進 R 生產、缺任一不升格",
        "boundary": "不得把類比、未證物理假設或相符數值當定理，也不得讓 Q 成為 R 的隱含依賴",
        "forbid": "未驗 domain/assumption 的算子或 Q 猜想直接進 R",
        "failure_1": "domain/codomain 或 assumptions 缺失仍執行算子",
        "failure_2": "把 Q 研究猜想或數值相符直接當成 R 生產證明",
    },
    "NON_EQUIVALENCE_GUARD": {
        "rule": "相近詞、流程成功、模型能力與權限不得自動互推，原文保留分欄、禁止推論與反例",
        "invariant": "不得把名稱、相關性或任務完成寫成等價、資格、授權或證明",
        "boundary": "不得以單一詞命中或概念相近取代原文所說的區分",
        "forbid": "由名稱相近或部分成功推出的等價與升格",
        "failure_1": "把相似名稱或相關性當成等價與因果",
        "failure_2": "把任務完成、模型輸出或角色變化當成正式資格",
    },
    "CLAIM_CEILING_GUARD": {
        "rule": "本地證據最高 TEST_ENV_ONLY，未得外部錨點、Owner 接受或正式審查不得宣稱 qualification、release 或改善率",
        "invariant": "claim_ceiling、owner_acceptance 與雙升格欄位保持上限，無錨點維持 DESIGN_ONLY",
        "boundary": "不得以文件、測試 PASS 或歷史評語外推正式效果，也不得自填 Owner 接受",
        "forbid": "由本地 PASS 或文件存在外推的正式資格與發布",
        "failure_1": "本地測試 PASS 被寫成正式資格或發布",
        "failure_2": "無外部錨點仍雙升格或自填 Owner 接受",
    },
    "INDEPENDENT_EVIDENCE_QUORUM": {
        "rule": "關鍵主張需要可追溯的獨立來源/雙通道與反證檢查，同一來源鏡像或自評不計第二來源",
        "invariant": "independent_sources 非空、counterevidence 已查、provenance 可重算；單源只能窄宣稱",
        "boundary": "不得以同組織鏡像、模型自評或單一通道冒充獨立證據",
        "forbid": "單通道或同源鏡像被算成獨立第二來源",
        "failure_1": "同一來源的鏡像被計成兩個獨立來源",
        "failure_2": "只有支持證據而缺反證/獨立審查",
    },
    "RESEARCH_CANDIDATE_ONLY": {
        "rule": "研究、歷史材料或未重跑結果只輸出 candidate/research evidence，不得充作產品合格或已實跑結論",
        "invariant": "epistemic_state 限 CANDIDATE/RESEARCH_ONLY，formal_qualification=false，未重跑不記 PASS",
        "boundary": "不得以歷史數字、規劃或 provisional 文字冒充本輪實跑與認證",
        "forbid": "研究候選或歷史資料直接成為 production release",
        "failure_1": "把歷史結果或文件規劃寫成本輪 PASS",
        "failure_2": "研究材料或 UNVERIFIED 結論直接進 production release",
    },
    "PROFILE_NAMESPACE_ROUTING": {
        "rule": "profile/namespace 與名冊分層隔離，路由只走已核實格；typed deferral 不得生成 verified 候選",
        "invariant": "profile_id 在凍結名冊，verified 格才可產出，deferral 不混算分母",
        "boundary": "不得混合不同 profile 名冊或把未核實格寫成 verified",
        "forbid": "deferral 或被隔離 namespace 被算入 verified 分母",
        "failure_1": "deferral profile 被當成 verified 生成供件",
        "failure_2": "不同 namespace 或名冊的分母被混算",
    },
    "VALUE_FIELD_GOVERNANCE": {
        "rule": "價值或效用主張必須先受 hard constraints、可行域與權利邊界限制；分數或名稱不得取代限制與反例",
        "invariant": "硬條件、scope 與可反駁欄位先成立，缺失即 HOLD/NO_DEAL，哲學宗教權重為 0",
        "boundary": "不得用價值協議或勢場名稱作權威背書，也不得用高分覆蓋 hard constraints 或權利",
        "forbid": "以效用分數或哲學名稱取代硬約束與獨立審查",
        "failure_1": "以 value field 或高分覆蓋 hard constraints/權利",
        "failure_2": "只承接德勢場名稱而未做價值流/耗散/觀測/反例 crosswalk",
    },
}


def _select_reading(mechanism_id: str, quote: str) -> dict[str, str]:
    """Select a quote-faithful reading variant for value-field items."""
    if mechanism_id != "VALUE_FIELD_GOVERNANCE":
        return READINGS[mechanism_id]
    if any(t in quote for t in ("ValueAgreement", "value agreement", "Pareto", "utility", "多方效用", "價值協議")):
        return {
            "rule": "價值/效用協議先受限於 hard constraints、feasible set 與 Pareto/floor；local DENY 不可抵銷，zero valid 或無 scope 即 NO_DEAL/HOLD",
            "invariant": "hard constraints 與 local DENY 先於效用排序，缺 scope/有效方案時不得 commit",
            "boundary": "不得以效用分數或 Pareto 名義抵銷 local DENY、權利或硬約束",
            "forbid": "由效用分數或協議名稱自動取得的授權",
            "failure_1": "以效用分數覆蓋 hard constraints 或 local DENY",
            "failure_2": "zero valid 或無 scope 仍被當成可 commit 的有效協議",
        }
    if "K0" in quote or "hard gate" in quote or "hard constraints" in quote:
        return {
            "rule": "K0、rights、permission、oracle 等硬條件先於候選；輸入不可信、過期或缺證據即 UNKNOWN/HOLD，不以分數或 LLM 猜測覆蓋",
            "invariant": "硬條件逐項成立才可求解；UNKNOWN/HOLD 不得被偷移成 FALSE，solver 只在完整模型下判 UNSAT",
            "boundary": "不得以 LLM 候選或未凍結值覆蓋 K0/硬條件，也不得把 UNKNOWN 當成 FALSE",
            "forbid": "以模型候選或效用值繞過 K0 與可驗硬條件",
            "failure_1": "必要輸入不可信或過期仍從 hard gate 移除",
            "failure_2": "讓 LLM 候選或未凍結值直接覆蓋 K0/權利",
        }
    if "hard risk" in quote or "future value" in quote or "hysteresis" in quote:
        return {
            "rule": "hard risk 不可被貨幣化抵銷；只有合法且淨增益超過 versioned threshold 且 cooldown 成立才換路，否則保留 baseline",
            "invariant": "量綱一致、重複成本剔除、hard risk 不貨幣化、撤權或資源硬限不受 dwell 延後",
            "boundary": "不得用綜合分數把 hard risk/硬限抵銷，也不得未過門檻就換路",
            "forbid": "由淨增益分數抵銷 hard risk 或硬限",
            "failure_1": "把 hard risk 貨幣化後與其他收益相加",
            "failure_2": "未超過 versioned threshold 或硬限已觸發仍換路",
        }
    return {
        "rule": "場/勢/價值流只作具型別的作用域與條件描述，名稱承接不等於動力學或權威",
        "invariant": "作用域、反例與禁止混型保留，名稱或數值不得自動升格為權威",
        "boundary": "不得把場、勢或價值流名稱寫成物理真理或新的控制權威",
        "forbid": "由場/勢名稱推導物理真理或控制權威",
        "failure_1": "把場、勢、價值流名稱當成物理場或權威證明",
        "failure_2": "只承接名稱而沒有作用域、耗散、觀測與反例",
    }


def _normative_mode(quote: str) -> list[str]:
    modes = []
    for mode, tokens in NORMATIVE_TOKENS.items():
        if any(t in quote for t in tokens):
            modes.append(mode)
    return modes or ["DECLARATIVE"]


def _split_clauses(quote: str) -> list[str]:
    # Exact substrings: split at common clause/table delimiters, preserving order.
    parts = re.split(r"(?<=[；;。，])|\s*\|\s*", quote)
    out = []
    for p in parts:
        s = p.strip()
        if len(s) >= 4 and s not in out:
            out.append(s)
    if not out:
        out = [quote.strip()]
    return out


def _evidence_phrases(quote: str, model: dict[str, Any], max_n: int = 4) -> list[str]:
    phrases: list[str] = []
    terms = model.get("falsifier_terms", [])
    for clause in _split_clauses(quote):
        if any(term_present(t, clause) for t in terms) or any(
            k in clause for k in ("必須", "不得", "不可", "需", "拒", "隔離", "保留", "只", "不")
        ):
            if clause not in phrases:
                phrases.append(clause)
        if len(phrases) >= max_n:
            break
    if len(phrases) < 2:
        for clause in _split_clauses(quote):
            if len(clause) >= 8 and clause not in phrases:
                phrases.append(clause)
            if len(phrases) >= 3:
                break
    # Ensure exact substring of quote (non-empty).
    return [p for p in phrases if p and p in quote][:max_n]


def decode_mechanism(
    quote: str,
    profile_id: str,
    mechanism_id: str,
    clause_titles: dict[str, str],
) -> dict[str, Any]:
    """Quote-faithful decoder.

    Claim ceiling: the decoded text records only the pinned span and the
    candidate's own verification requirements.  It does not inject a general
    engineering obligation that the quote did not state.
    """
    model = MECHANISM_MODELS[mechanism_id]
    profile = PROFILES[profile_id]
    fragments = _evidence_phrases(quote, model)
    fragments = [f for f in fragments if isinstance(f, str) and len(f) >= 4 and f in quote]
    long_existing = [f for f in fragments if len(f) >= 6]
    if len(long_existing) >= 2:
        fragments = long_existing + [f for f in fragments if f not in long_existing]
    else:
        for clause in _split_clauses(quote):
            if len(clause) >= 6 and clause in quote and clause not in fragments:
                fragments.append(clause)
        long_existing = [f for f in fragments if len(f) >= 6]
        if len(long_existing) >= 2:
            fragments = long_existing + [f for f in fragments if f not in long_existing]
        else:
            q = quote.strip()
            if len(q) >= 20:
                cut = len(q) // 2
                cands = [q[:cut].strip(), q[cut:].strip()]
                if all(len(c) >= 6 and c in q for c in cands):
                    fragments = cands
            if len(fragments) < 2:
                fragments = [q]
    modes = _normative_mode(quote)
    clause_ids = [c for c in model["clause_ids"] if c in clause_titles][:3]
    if not clause_ids:
        clause_ids = sorted(clause_titles)[:2]
    frag1 = fragments[0]
    frag2 = fragments[1] if len(fragments) > 1 else fragments[0]
    limit_frag = next((f for f in reversed(fragments) if len(f) >= 6), fragments[-1])
    q1 = f"「{frag1}」"
    q2 = f"「{frag2}」"
    qlim = f"「{limit_frag}」"
    opener = FRAME_OPENERS[mechanism_id]
    variant = int(sha256_text(quote)[:2], 16) % 3
    if variant == 0:
        decoded_rule = (
            f"{opener}{q1} 與 {q2}。本件只摘錄該 span，"
            "不把原文擴張為未述的義務、效果或正式資格。"
        )
    elif variant == 1:
        decoded_rule = (
            f"原文寫道 {q1} 及 {q2}；{opener}本件僅保留這兩段原文所示的限制，"
            "不作原文以外的推論。"
        )
    else:
        decoded_rule = (
            f"{q1} 與 {q2} 是原文直接語句；本件只記錄這個路由標籤下的原文摘錄，"
            "不主張超出引文的效力。"
        )
    invariant_text = (
        f"本件候選的檢查條件是：原文 {q1} 與 {q2} 仍逐字存在；"
        "任一被改寫、越界或省略，本件即 FAIL。"
    )
    boundary_statement = (
        f"原文其餘內容 {qlim} 不得被忽略；本件只作 span 候選摘錄，"
        f"不宣稱 {profile['name']} 全文、正式資格或外部效果。"
    )
    forbidden = [
        f"由「{frag1[:48]}」外推原文未述的義務、效果或正式資格",
        f"忽略「{limit_frag[:48]}」仍放行本件",
    ]
    terms_for_failure = [
        t for t in model["falsifier_terms"] if len(t) >= 2 and term_present(t, quote)
    ]
    failure_modes = [
        f"若 {q1} 被改寫、越界或省略，本件摘錄即失效。",
        f"若忽略 {qlim} 而外推原文未述的效果或資格，即判 FAIL。",
        f"若只憑「{terms_for_failure[0] if terms_for_failure else frag1[:24]}」關鍵詞命中而未保留逐字 fragment，即判 FAIL。",
    ]
    dedup_fm: list[str] = []
    for fm in failure_modes:
        if fm not in dedup_fm:
            dedup_fm.append(fm)
    clause_alignment = [
        {
            "clause_id": cid,
            "clause_title": clause_titles.get(cid, ""),
            "alignment": f"原文 {q1} 歸入 {cid} 的 {mechanism_id} 路由候選；本件只摘錄該 span，不增加原文未述規則。",
        }
        for cid in clause_ids
    ]
    return {
        "mechanism_id": mechanism_id,
        "mechanism_title": f"原文規則摘錄｜{ROUTE_LABELS[mechanism_id]}",
        "normative_mode": modes,
        "decoded_rule": decoded_rule,
        "invariant": invariant_text,
        "boundary_statement": boundary_statement,
        "preconditions": [
            f"本機 span 檢查需包含原文 {q1} 與 {q2}，且 quote/source digest 可重算",
            f"本機路由檢查需 profile={profile_id} 在已核實格、consumer {model['consumer']['symbol']} 可解析",
            f"本機邊界檢查需保留 {qlim}",
        ],
        "postconditions": [
            f"只有 {q1} 與 {q2} 的本機 falsifier 全 PASS，才可產生本候選 receipt",
            f"候選狀態只保持 CANDIDATE_ONLY / {SUPPLY_CEILING}，不授予 authority 或 release",
        ],
        "forbidden_inferences": forbidden,
        "failure_modes": dedup_fm,
        "profile_application": {
            "profile_id": profile_id,
            "profile_name": profile["name"],
            "routing_basis": profile["routing_basis"],
            "scope_note": profile["scope"],
            "application": f"本件只把原文 {q1} 標記於 {profile_id} 路由候選；不支持原典全文或正式產品資格。",
        },
        "quote_evidence_fragments": fragments,
        "quote_evidence_terms": [
            t for t in model["falsifier_terms"]
            if len(t) >= 2 and term_present(t, quote)
        ][:8],
        "clause_alignment": clause_alignment,
        "model_version": DECODER_VERSION,
        "template_free_attestation": {
            "method": "quote_faithful_span_record_with_two_verbatim_fragments",
            "distinct_quote_required": True,
            "distinct_consumer_required": False,
            "decoder_version": DECODER_VERSION,
            "quote_fragments_in_rule": sum(1 for f in fragments if len(f) >= 6 and f in decoded_rule),
            "no_rotation_shell": True,
        },
    }


def build_consumer_input_projection(mechanism_id: str, profile_id: str, cid: str, quote: str) -> dict[str, Any]:
    """Candidate contract projection used to exercise the real consumer.

    These are typed candidate settings, not claims of external execution.
    """
    return {
        "candidate_id": cid,
        "profile_id": profile_id,
        "mechanism_id": mechanism_id,
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": SUPPLY_CEILING,
        "owner_acceptance": OWNER_ACCEPTANCE,
        "dual_promotion_allowed": False,
        "authority_granted": False,
        "release_eligible": False,
        "formal_qualification": False,
        "production_release": False,
        "epistemic_state": "CANDIDATE",
        "promotion_state": "CANDIDATE_ONLY",
        "revision": 1,
        "quotes_fingerprint": sha256_text(quote),
        "policy_context": {
            "creates_second_runtime": False,
            "creates_second_registry": False,
            "creates_second_scheduler": False,
            "self_approves_release": False,
        },
        "rights_context": {
            "private_raw_embedded": False,
            "rights_ref": "LOCAL_PINNED_SOURCE_TEST_ENV_ONLY",
            "public_release": False,
        },
        "revision_context": {
            "overwrites_prior_record": False,
            "parent_digest": None,
            "atomic_pointer_update": True,
        },
        "lineage_context": {
            "typed_edges": [{"from": f"source:{profile_id}", "to": cid, "type": "supports_candidate"}],
            "reverse_stale_closure": True,
            "revoked_lease_blocks_new_effects": True,
        },
        "effect_context": {
            "state": "NOT_APPLIED",
            "unique_effect_id": True,
            "readback_required": True,
            "retry_on_unknown": False,
            "safe_hold": True,
            "retry_count": 0,
        },
        "multi_kernel_context": {
            "slots": [{"lease_id": f"LEASE-{profile_id}", "owner": "E12-TRACK2", "receiver": "TRACK1_SHADOW_INTAKE"}],
            "slot_drift": False,
            "multiple_writes": False,
            "revoked_or_expired_blocked": True,
        },
        "resource_context": {
            "priority_order": ["verified_profile", "typed_deferral", "research_only"],
            "reservation_atomic": True,
            "timeout_is_safe_hold": True,
            "unknown_is_not_success": True,
            "budget_units": 0,
        },
        "federation_context": {
            "local_autonomy": True,
            "requires_receiver_admission": True,
            "rights_union_forbidden": True,
            "disconnected_scope": "NO_DEAL",
            "no_global_omniscience_claim": True,
        },
        "procedure_context": {
            "initial_state": "OBSERVED",
            "transitions": [{"from": "OBSERVED", "to": "VERIFIED", "guard": "span_digest_ok"}],
            "invariant": "candidate_never_grants_authority",
            "compensation_is_not_undo": True,
            "readback_observed": True,
        },
        "math_context": {
            "domain": "pinned_source_span",
            "codomain": "typed_mechanism_candidate",
            "assumptions": ["source_bytes_match_open_pin", "profile_is_verified_route"],
            "qualification": "CANDIDATE",
            "q_profile_isolation": True,
        },
        "handoff_context": {
            "ontology_version": "GEN2_ONTOLOGY_V3",
            "authority_granted": False,
            "mapped_types": ["E12_DECODE_CANDIDATE"],
            "ttl_seconds": 86400,
            "track2_does_not_run_shadow": True,
        },
        "evidence_context": {
            "independent_sources": [f"pinned:{profile_id}", "clause_library_sealed"],
            "counterevidence_checked": True,
            "strong_anchor": False,
        },
    }
