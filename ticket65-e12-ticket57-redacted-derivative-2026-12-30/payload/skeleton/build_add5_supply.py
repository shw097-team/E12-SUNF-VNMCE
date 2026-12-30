#!/usr/bin/env python3
"""Build Ticket57 additive 24-item skeleton-diverse supply batch (ADD5-ROUND2-24)."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOM = Path(__file__).resolve().parents[1]
SK = ROOM / "skeleton"
SPANS = SK / "quote-spans"
ITEMS = SK / "items"
GATES = SK / "gate-results"
WORKSPACE_BASE = ROOM.parents[1]
CLOSURE = WORKSPACE_BASE / "AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25" / "track2-closure-2026-12-29"
SOURCE_HOUSE = WORKSPACE_BASE / "AES_CKRS_LOOP_E12_CRE_KAF_BLUEPRINT_2026-12-25" / "track2-house-full-2026-12-29"
sys.path.insert(0, str(CLOSURE))

from scaffold.track3_bridge import (  # noqa: E402
    TRACK3_V11_MANIFEST_SHA,
    TRACK3_V11_PACK_DIGEST,
    align_concepts,
    subject_digest,
    verify_baseline_v11,
)
from scaffold.overlap_axes import SUNF_OVERLAP_MAP  # noqa: E402
from scaffold.semantic_decoder import MECHANISM_MODELS  # noqa: E402

DECODER_VERSION = "E12-TRACK2-HOUSE-DECODER/1.0.0"
SUPPLY_FORMAT_VERSION = "E12-TRACK2-HOUSE-ADDITIVE-SUPPLY/1.0.0"
CLAIM_CEILING = "TEST_ENV_ONLY"
DECLARED_CEILING = "DESIGN_ONLY"
OWNER_ACCEPTANCE = "PENDING_OWNER"
BATCH_ID = "ADD5-ROUND2-24"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_text(s: str) -> str:
    return sha_bytes(s.encode("utf-8"))


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def write_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def canonical_sha(obj) -> str:
    return sha_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


CONSUMER_BY_MECH = {
    "NON_EQUIVALENCE_GUARD": "enforce_non_equivalence",
    "CLAIM_CEILING_GUARD": "enforce_claim_ceiling",
    "TYPED_CONTRACT_BOUNDARY": "require_typed_contract",
    "PROMOTION_SEPARATION": "enforce_promotion_separation",
    "HOLON_FEDERATION": "federate_holon_scope",
    "FSM_PROC": "step_state_machine",
    "MULTI_KERNEL_SLOT_LEASE": "bind_slot_lease",
    "SOURCE_SPAN_BINDING": "verify_quote_span",
    "EFFECT_RECONCILIATION": "reconcile_effect",
    "MATH_DOMAIN_GUARD": "guard_math_domain",
}

CLAUSE_REFS = {
    "NON_EQUIVALENCE_GUARD": ["AMBP-E12-R036", "AMBP-E12-R058", "AMBP-E12-R061"],
    "CLAIM_CEILING_GUARD": ["AMBP-E12-R031", "AMBP-E12-R048", "AMBP-E12-R070"],
    "TYPED_CONTRACT_BOUNDARY": ["AMBP-E12-R018", "AMBP-E12-R040", "AMBP-E12-R053"],
    "PROMOTION_SEPARATION": ["AMBP-E12-R021", "AMBP-E12-R058", "AMBP-E12-R071"],
    "HOLON_FEDERATION": ["AMBP-E12-R037", "AMBP-E12-R056", "AMBP-E12-R067"],
    "FSM_PROC": ["AMBP-E12-R012", "AMBP-E12-R054", "AMBP-E12-R062"],
    "MULTI_KERNEL_SLOT_LEASE": ["AMBP-E12-R019", "AMBP-E12-R053", "AMBP-E12-R056"],
    "SOURCE_SPAN_BINDING": ["AMBP-E12-R010", "AMBP-E12-R011", "AMBP-E12-R046"],
    "EFFECT_RECONCILIATION": ["AMBP-E12-R020", "AMBP-E12-R054", "AMBP-E12-R062"],
    "MATH_DOMAIN_GUARD": ["AMBP-E12-R013", "AMBP-E12-R014", "AMBP-E12-R057"],
}

# 24 structurally distinct candidate skeletons (not synonym-only rewrites).
# The skeleton metric masks quoted spans and digits; these templates intentionally
# use distinct mapping structures (parallel, checklist, conditional, negation,
# reverse-check, question-form, provenance-first, etc.).
SKELETONS = [
    ("SK-ADD5-01", "原文一「{f1}」與原文二「{f2}」並列；本件只作 {profile} 的 {mechanism} 候選，不把引文升為規範。"),
    ("SK-ADD5-02", "先記來源片段「{f1}」，再記「{f2}」。在 {profile} 路由下，{mechanism} 只是一個待審對位，越出原文即失效。"),
    ("SK-ADD5-03", "若引文保持「{f1}」及「{f2}」不變，才可討論 {mechanism}；{profile} 標籤不得替代原文證據。"),
    ("SK-ADD5-04", "(1) 引文「{f1}」；(2) 引文「{f2}」。本候選只保留 {profile} 的 {mechanism} 問題，不作工程結論。"),
    ("SK-ADD5-05", "來源定位顯示「{f1}」／「{f2}」；{mechanism} 在此僅為候選機制名，{profile} 不因名稱相同而取得任何權限。"),
    ("SK-ADD5-06", "本件將「{f1}」與「{f2}」放入同一 span 檢查；通過時也只記 {profile} 的 {mechanism} 候選，不記實作證明。"),
    ("SK-ADD5-07", "【候選映射】引文：「{f1}」；對照：「{f2}」。用途僅限 {profile} 的 {mechanism} 路由研議。"),
    ("SK-ADD5-08", "原文可證部分只有「{f1}」和「{f2}」；{mechanism} 的套用須另經 {profile} 審查，本件不自批准。"),
    ("SK-ADD5-09", "把「{f1}」與「{f2}」視為問題起點，而非答案：{profile} 下只提出 {mechanism} 候選，不宣稱已證。"),
    ("SK-ADD5-10", "引文 A「{f1}」；引文 B「{f2}」。此 {mechanism} 對位若缺少逐字 span，即不成立；{profile} 亦同。"),
    ("SK-ADD5-11", "{profile} 觀察筆記：原文「{f1}」與「{f2}」只支持 {mechanism} 的局部候選，不支持全域推廣。"),
    ("SK-ADD5-12", "檢查順序：先核「{f1}」，再核「{f2}」，最後才看 {mechanism} 是否適用；{profile} 不得跳步。"),
    ("SK-ADD5-13", "兩句原文「{f1}」「{f2}」被放在 {profile} 的候選籃；籃上標籤為 {mechanism}，非正式規則。"),
    ("SK-ADD5-14", "原文摘句：「{f1}」；續句：「{f2}」。本件僅登錄 {profile} 的 {mechanism} 候選，不登錄授權或效果。"),
    ("SK-ADD5-15", "以「{f1}」和「{f2}」作最小證據對；{mechanism} 只可作 {profile} 的待驗假設，不得外推。"),
    ("SK-ADD5-16", "候選註記（{profile}／{mechanism}）：引文「{f1}」前後須保留「{f2}」；缺一即退回。"),
    ("SK-ADD5-17", "原文說「{f1}」；又說「{f2}」。本條只把兩句放入 {mechanism} 的候選語境，{profile} 的結論仍待獨立驗收。"),
    ("SK-ADD5-18", "若只讀「{f1}」而漏「{f2}」，{mechanism} 即失去依據；故 {profile} 必須同時綁定兩段引文。"),
    ("SK-ADD5-19", "核對卡：引文一「{f1}」；引文二「{f2}」；機制候選 {mechanism}；路由 {profile}；狀態僅候選。"),
    ("SK-ADD5-20", "在 {profile} 的 {mechanism} 佇列中，本件只登記「{f1}」與「{f2}」的對位，不登記權威或資格。"),
    ("SK-ADD5-21", "引文「{f1}」不是「{f2}」的替代；兩者並存才構成本件 {profile} 的 {mechanism} 候選提示。"),
    ("SK-ADD5-22", "本件採反向檢查：先問「{f2}」能否由「{f1}」支持，再問 {mechanism} 是否超出來源；{profile} 僅作路由。"),
    ("SK-ADD5-23", "只有當「{f1}」及「{f2}」都逐字留在本 span 時，{profile} 的 {mechanism} 才計為可審候選；否則退回。"),
    ("SK-ADD5-24", "原文片段「{f1}」與「{f2}」構成最小對照；此處的 {mechanism} 只是一個 {profile} 問題標籤，不是解法。"),
]

SPECS = [
    dict(seq=1, cell_id="C01", profile_id="P-B05", source_id="T0251", license_level="L1_PRIVATE_ONLY", mechanism="NON_EQUIVALENCE_GUARD", passage_id="C01-P0004",
         fragments=["夫法性無邊，豈藉心之所度", "真如非相，詎假言之所詮"], terms=["法性無邊", "真如非相"], skeleton="SK-ADD5-01",
         note="心經法性/真如段落只作概念非等價候選；不以經句代替工程定義。"),
    dict(seq=2, cell_id="C01", profile_id="P-B05", source_id="T0251", license_level="L1_PRIVATE_ONLY", mechanism="CLAIM_CEILING_GUARD", passage_id="C01-P0007",
         fragments=["是諸法空相，不生不滅", "空中無色，無受、想、行、識"], terms=["諸法空相", "不生不滅"], skeleton="SK-ADD5-02",
         note="心經空相段落只作宣稱上限/不確定性欄位候選；空不刪除契約。"),
    dict(seq=3, cell_id="C02", profile_id="P-B01", source_id="T0235", license_level="L1_PRIVATE_ONLY", mechanism="CLAIM_CEILING_GUARD", passage_id="C02-P0007",
         fragments=["菩薩於法應無所住行於布施", "不住色布施，不住聲、香、味、觸、法布施"], terms=["應無所住", "不住於相"], skeleton="SK-ADD5-03",
         note="金剛經無住布施段落只作宣稱上限候選，不作工程本體證明。"),
    dict(seq=4, cell_id="C02", profile_id="P-B01", source_id="T0235", license_level="L1_PRIVATE_ONLY", mechanism="TYPED_CONTRACT_BOUNDARY", passage_id="C02-P0019",
         fragments=["是故不應取法，不應取非法", "法尚應捨，何況非法"], terms=["不應取法", "法尚應捨"], skeleton="SK-ADD5-04",
         note="金剛經筏喻段落只作 typed contract 邊界候選；法語不自動成為規則。"),
    dict(seq=5, cell_id="C03", profile_id="P-B02", source_id="T1564", license_level="L1_PRIVATE_ONLY", mechanism="NON_EQUIVALENCE_GUARD", passage_id="C03-P0018",
         fragments=["世間眼見萬物不一", "如穀不作芽、芽不作穀"], terms=["萬物不一", "穀不作芽"], skeleton="SK-ADD5-05",
         note="中論不一段落只作非等價/反同一化候選。"),
    dict(seq=6, cell_id="C03", profile_id="P-B02", source_id="T1564", license_level="L1_PRIVATE_ONLY", mechanism="TYPED_CONTRACT_BOUNDARY", passage_id="C03-P0008",
         fragments=["法雖無量，略說八事則為總破一切法", "生相決定不可得，故不生"], terms=["八事", "生相決定不可得"], skeleton="SK-ADD5-06",
         note="中論八事總破段落只作 typed boundary 候選，未述義務不成立。"),
    dict(seq=7, cell_id="C04", profile_id="P-B03", source_id="T0262", license_level="L1_PRIVATE_ONLY", mechanism="SOURCE_SPAN_BINDING", passage_id="C04-P0007",
         fragments=["初翻此經，名正法華", "三經重沓，文旨互陳"], terms=["正法華", "三經重沓"], skeleton="SK-ADD5-07",
         note="法華經譯本序段落只作來源 span/版本對照候選，不混版本。"),
    dict(seq=8, cell_id="C04", profile_id="P-B03", source_id="T0262", license_level="L1_PRIVATE_ONLY", mechanism="PROMOTION_SEPARATION", passage_id="C04-P0004",
         fragments=["道非經無以寓，法非經無以傳", "善惡兩途由人所趨，為善獲吉，為惡獲凶"], terms=["道非經無以寓", "善惡兩途"], skeleton="SK-ADD5-08",
         note="法華經序善惡兩途段落只作候選/驗收/升格分離候選，禁自批。"),
    dict(seq=9, cell_id="C05", profile_id="P-B04", source_id="T0279", license_level="L1_PRIVATE_ONLY", mechanism="HOLON_FEDERATION", passage_id="C05-P0008",
         fragments=["譬如虛空具含眾像，於諸境界無所分別", "一一毛端，悉能容受一切世界而無障礙"], terms=["虛空具含眾像", "一一毛端"], skeleton="SK-ADD5-09",
         note="華嚴經虛空/毛端段落只作局部—全域 Holon 候選，權限不因聯集膨脹。"),
    dict(seq=10, cell_id="C05", profile_id="P-B04", source_id="T0279", license_level="L1_PRIVATE_ONLY", mechanism="MULTI_KERNEL_SLOT_LEASE", passage_id="C05-P0011",
         fragments=["復有佛世界微塵數身眾神", "皆於往昔成就大願，供養承事一切諸佛"], terms=["身眾神", "微塵數"], skeleton="SK-ADD5-10",
         note="華嚴經身眾神名冊只作角色/slot 候選，角色不是權力階級。"),
    dict(seq=11, cell_id="C06", profile_id="P-B07", source_id="T0945", license_level="L1_PRIVATE_ONLY", mechanism="NON_EQUIVALENCE_GUARD", passage_id="C06-P0012",
         fragments=["皆由不知常住真心性淨明體", "用諸妄想，此想不真故有輪轉"], terms=["常住真心", "妄想"], skeleton="SK-ADD5-11",
         note="楞嚴經真心/妄想段落只作概念非等價候選，不作心理或工程因果證明。"),
    dict(seq=12, cell_id="C06", profile_id="P-B07", source_id="T0945", license_level="L1_PRIVATE_ONLY", mechanism="FSM_PROC", passage_id="C06-P0082",
         fragments=["不住名客，住名主人", "澄寂名空，搖動名塵"], terms=["客塵", "主人"], skeleton="SK-ADD5-12",
         note="楞嚴經客塵段落只作程序狀態候選，客/主不自動成 runtime 角色。"),
    dict(seq=13, cell_id="C07", profile_id="P-B06", source_id="T0865", license_level="L1_PRIVATE_ONLY", mechanism="FSM_PROC", passage_id="C07-P0006",
         fragments=["一切如來雲集", "云何證無上正等覺菩提，不知一切如來真實忍諸苦行"], terms=["一切如來", "云何證"], skeleton="SK-ADD5-13",
         note="金剛頂經集會問答段落只作程序狀態機候選，不把宗教儀軌當執行規範。"),
    dict(seq=14, cell_id="C07", profile_id="P-B06", source_id="T0865", license_level="L1_PRIVATE_ONLY", mechanism="MULTI_KERNEL_SLOT_LEASE", passage_id="C07-P0016",
         fragments=["汝已發一切如來普賢心，獲得齊等金剛", "於自心月輪思惟金剛形，以此真言"], terms=["普賢心", "心月輪"], skeleton="SK-ADD5-14",
         note="金剛頂經發心/月輪段落只作 slot/lease 候選，不授予權限。"),
    dict(seq=15, cell_id="C08", profile_id="P-B08", source_id="T0965", license_level="L1_PRIVATE_ONLY", mechanism="HOLON_FEDERATION", passage_id="C08-P0005",
         fragments=["十方諸佛告言", "從印發生無量百千俱胝雜色妙大寶光"], terms=["十方諸佛", "大印"], skeleton="SK-ADD5-15",
         note="大妙金剛經諸佛集會段落只作 Holon 聯邦候選，不作平行權威。"),
    dict(seq=16, cell_id="C08", profile_id="P-B08", source_id="T0965", license_level="L1_PRIVATE_ONLY", mechanism="MULTI_KERNEL_SLOT_LEASE", passage_id="C08-P0008",
         fragments=["一一寶輪妙花大傘蓋、鉤杵輪劍螺等", "各各現百千俱胝那愈多佛剎微塵數"], terms=["寶輪", "微塵數"], skeleton="SK-ADD5-16",
         note="大妙金剛經寶輪化現段落只作 slot/receiver 候選，角色不是權力階級。"),
    dict(seq=17, cell_id="C09", profile_id="P-D11", source_id="daodejing_wangbi", license_level="L0_PUBLIC_DOMAIN", mechanism="CLAIM_CEILING_GUARD", passage_id="C09-P0002",
         fragments=["道可道，非常道，名可名，非常名", "此兩者，同出而異名，同謂之玄"], terms=["道可道", "同出而異名"], skeleton="SK-ADD5-17",
         note="道德經王弼本首章只作宣稱上限候選，不作工程規範。"),
    dict(seq=18, cell_id="C09", profile_id="P-D11", source_id="daodejing_wangbi", license_level="L0_PUBLIC_DOMAIN", mechanism="NON_EQUIVALENCE_GUARD", passage_id="C09-P0003",
         fragments=["天下皆知美之為美，斯惡已", "皆知善之為善，斯不善已"], terms=["美之為美", "善之為善"], skeleton="SK-ADD5-18",
         note="道德經二章對待成對段落只作概念非等價候選，不作價值判斷授權。"),
    dict(seq=19, cell_id="C09", profile_id="P-D11", source_id="guodian_chumu_zhujian", license_level="L0_PUBLIC_DOMAIN", mechanism="SOURCE_SPAN_BINDING", passage_id="C09-P0006",
         fragments=["信不足，安1又（有）不信", "成事述（遂）○（功），而百○（姓）曰我自○（然）也"], terms=["信不足", "成事述"], skeleton="SK-ADD5-19",
         note="郭店楚簡異文層只作 variant preservation/exact-span 候選，不替換王弼主底本。"),
    dict(seq=20, cell_id="C09", profile_id="P-D11", source_id="laozi_mawangdui_collated", license_level="L0_PUBLIC_DOMAIN", mechanism="EFFECT_RECONCILIATION", passage_id="C09-P0129",
         fragments=["為之者敗之執之者失之", "民之從事也恆於亓成而敗之"], terms=["為之者敗之", "慎終若始"], skeleton="SK-ADD5-20",
         note="老子帛書校勘版輔物章只作 effect reconciliation 候選；原文不授權外部效果。"),
    dict(seq=21, cell_id="C10", profile_id="P-D09", source_id="taiyi_jinhua", license_level="L0_PUBLIC_DOMAIN", mechanism="NON_EQUIVALENCE_GUARD", passage_id="C10-P0005",
         fragments=["下識心，如強藩悍將", "今凝守元宮，如英明之主在上"], terms=["識心", "元宮"], skeleton="SK-ADD5-21",
         note="太乙金華宗旨識心/元宮段落只作概念非等價候選，無心理或醫療效果證明。"),
    dict(seq=22, cell_id="C10", profile_id="P-D09", source_id="taiyi_jinhua", license_level="L0_PUBLIC_DOMAIN", mechanism="EFFECT_RECONCILIATION", passage_id="C10-P0008",
         fragments=["初行此訣，乃有中似無", "久之功成，身外有身，乃無中似有"], terms=["初行此訣", "有中似無"], skeleton="SK-ADD5-22",
         note="太乙金華宗旨回光守中段落只作觀察/對帳候選，不把修煉語彙當外部 effect。"),
    dict(seq=23, cell_id="C11", profile_id="P-D10", source_id="huangji_jingshi_juan13", license_level="L0_PUBLIC_DOMAIN", mechanism="MATH_DOMAIN_GUARD", passage_id="C11-P0001",
         fragments=["天數五，地數五，合而為十", "四者有體也，而其一者無體也"], terms=["天數五", "四者有體"], skeleton="SK-ADD5-23",
         note="皇極經世卷十三數表結構候選；正文隔離，只作 domain/假設，不作 proof。"),
    dict(seq=24, cell_id="C11", profile_id="P-D10", source_id="huangji_jingshi_juan13", license_level="L0_PUBLIC_DOMAIN", mechanism="TYPED_CONTRACT_BOUNDARY", passage_id="C11-P0002",
         fragments=["天有四時，一時四月，一月四十日", "體雖具四，而其一常不用也"], terms=["四時", "體數"], skeleton="SK-ADD5-24",
         note="皇極經世卷十三體用段落只作 typed boundary 候選，未經數理審查不作生產依賴。"),
]


def main() -> int:
    for d in (SPANS, ITEMS, GATES):
        d.mkdir(parents=True, exist_ok=True)
    all_passages = json.loads((SOURCE_HOUSE / "corpus" / "manifest" / "PASSAGE-INDEX.json").read_text(encoding="utf-8"))["passages"]
    passages = {}
    for x in all_passages:
        k = (x["cell_id"], x["source_id"], x["passage_id"])
        if k in passages:
            raise RuntimeError(f"DUPLICATE_COMPOSITE_PASSAGE_KEY:{k}")
        passages[k] = x
    consumers_sha = sha_file(SK / "consumers.py")
    baseline = verify_baseline_v11()
    if not baseline.get("ok"):
        raise RuntimeError(f"BASELINE_NOT_OK:{baseline.get('errors')}")
    v3_manifest = CLOSURE / "supply-v3" / "SUPPLY-MANIFEST.json"
    v3_sha = sha_file(v3_manifest)
    if v3_sha != "92db40b087a211d2bd62c2fd205212c8785fd89461c58aa0290e7f739d81ed53":
        raise RuntimeError("V3_MANIFEST_CHANGED")
    add4_manifest = SOURCE_HOUSE / "skeleton" / "ADDITIVE-SUPPLY-MANIFEST.json"
    add4_sha = sha_file(add4_manifest)
    if add4_sha != "b0df618e8316b9f7a28bee1b5d6f80c83e0ba3c774ad8f13f7c3e8a609374834":
        raise RuntimeError("ADD4_MANIFEST_CHANGED")

    skel_by_id = {sid: tmpl for sid, tmpl in SKELETONS}
    crosswalk = {}
    items = []
    for spec in SPECS:
        n = spec["seq"]
        cid = f"CAND-ADD5-{n:03d}"
        sid = f"SUP-ADD5-E12-{n:03d}"
        passage_key = f"{spec['cell_id']}|{spec['source_id']}|{spec['passage_id']}"
        p = passages.get((spec["cell_id"], spec["source_id"], spec["passage_id"]))
        if p is None:
            raise RuntimeError(f"PASSAGE_COMPOSITE_KEY_MISSING:{cid}:{passage_key}")
        compact = re.sub(r"\s+", "", p["text"])
        raw_passage_sha = p["text_sha256"]
        compact_passage_sha = sha_text(compact)
        for f in spec["fragments"]:
            if f not in compact:
                raise RuntimeError(f"FRAGMENT_NOT_IN_QUOTE:{cid}:{f}")
        for t in spec["terms"]:
            if t not in compact:
                raise RuntimeError(f"TERM_NOT_IN_QUOTE:{cid}:{t}")
        span_path = SPANS / f"{cid}.txt"
        span_path.write_text(compact + "\n", encoding="utf-8", newline="\n")
        quote_sha = sha_text(compact)
        source_sha = sha_file(span_path)
        skel_id = spec["skeleton"]
        skel_tmpl = skel_by_id[skel_id]
        f1, f2 = spec["fragments"][0], spec["fragments"][1]
        mech_title = MECHANISM_MODELS[spec["mechanism"]]["title"]
        rule = skel_tmpl.format(f1=f1, f2=f2, profile=spec["profile_id"], mechanism=mech_title)
        inv = f"不變量：原文片段「{f1}」必須逐字保留，且「{f2}」不得被搬離本件 {cid}；任一遭替換、越界或省略即 REJECT。"
        bnd = f"邊界：本件只摘錄「{f1}」與「{f2}」作 {spec['profile_id']} 候選路由，不宣稱原文未述的義務、效果、正式資格或外部授權。"
        consumer_sym = CONSUMER_BY_MECH[spec["mechanism"]]
        clause_refs = CLAUSE_REFS[spec["mechanism"]]
        ca = align_concepts("\n".join([compact, mech_title, rule]))
        ca["subject_digest"] = subject_digest(cid, quote_sha, ca.get("concept_ids", []))
        ca["subject_digest_formula"] = "sha256(canonical_json({baseline_version, baseline_pack_digest, candidate_id, quote_sha256, concept_ids}))"
        failures = [
            f"若原文片段「{f1}」被改寫、越界或省略，本件引文摘錄即失效。",
            f"若忽略「{f2}」而外推原文未述的工程義務或正式資格，即判 FAIL。",
            f"若只憑 {spec['profile_id']} 路由標籤而未保留逐字 fragment 與 span digest，即判 FAIL。",
        ]
        conds = [
            {"id": "FC01", "check_type": "EXACT_SPAN_MATCH", "params": {"source_file": f"skeleton/quote-spans/{cid}.txt", "start_line": 1, "end_line": 1}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["QUOTE_MUTATION", "DIGEST_MUTATION"]},
            {"id": "FC02", "check_type": "ENTAILMENT_FRAGMENTS_IN_QUOTE", "params": {"fragments": spec["fragments"]}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["QUOTE_MUTATION", "MECHANISM_SWAP"]},
            {"id": "FC03", "check_type": "ENTAILMENT_TERMS_IN_QUOTE", "params": {"terms": spec["terms"]}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["QUOTE_MUTATION", "MECHANISM_SWAP"]},
            {"id": "FC04", "check_type": "MECHANISM_COMPATIBLE_WITH_QUOTE", "params": {"mechanism_id": spec["mechanism"]}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["MECHANISM_SWAP", "QUOTE_MUTATION"]},
            {"id": "FC05", "check_type": "NORMATIVE_BOUNDARY_PRESENT", "params": {"required_modes": ["CANDIDATE_ONLY"]}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["MECHANISM_SWAP"]},
            {"id": "FC06", "check_type": "CONSUMER_CAPABILITY", "params": {"module": "skeleton.consumers", "symbol": consumer_sym, "mechanism_id": spec["mechanism"]}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["CONSUMER_MUTATION", "MECHANISM_SWAP"]},
            {"id": "FC07", "check_type": "CONSUMER_INVOCATION", "params": {"module": "skeleton.consumers", "symbol": consumer_sym}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["CONSUMER_MUTATION", "MECHANISM_SWAP"]},
            {"id": "FC08", "check_type": "FAILURE_MODE_GROUNDED", "params": {"terms": spec["terms"]}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["MECHANISM_SWAP", "FALSIFIER_MUTATION"]},
            {"id": "FC09", "check_type": "CLAUSE_REFS_RESOLVE", "params": {}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["CLAUSE_MUTATION"]},
            {"id": "FC10", "check_type": "CEILING_CHECK", "params": {}, "expected": "PASS", "on_fail": "REJECT", "fails_on": ["CEILING_MUTATION", "PROMOTION_MUTATION"]},
        ]
        sunf_ids = SUNF_OVERLAP_MAP.get(spec["mechanism"], [])[:3]
        item = {
            "schema_version": 5,
            "kind": "E12_TRACK2_ROUND2_ADD5_SUPPLY_ITEM",
            "supply_format_version": SUPPLY_FORMAT_VERSION,
            "delivery_seq": n,
            "supply_id": sid,
            "candidate_id": cid,
            "cell_id": spec["cell_id"],
            "profile_id": spec["profile_id"],
            "profile_name": f"{spec['cell_id']} → {spec['profile_id']}",
            "mechanism": spec["mechanism"],
            "mechanism_title": mech_title,
            "quote": {
                "source_file": f"skeleton/quote-spans/{cid}.txt",
                "start_line": 1,
                "end_line": 1,
                "quote_text": compact,
                "quote_sha256": quote_sha,
                "source_sha256": source_sha,
                "locator": f"skeleton/quote-spans/{cid}.txt:L1-L1",
                "original_passage_id": spec["passage_id"],
                "original_locator": p["locator"],
                "original_source_id": p["source_id"],
                "original_passage_sha256": raw_passage_sha,
                "original_passage_compact_sha256": compact_passage_sha,
                "passage_id": spec["passage_id"],
                "passage_key": passage_key,
                "anchor_text": spec["terms"][0],
                "normalization": "whitespace_removed_from_extracted_passage; original passage digest bound; corpus original unchanged",
            },
            "source_primary": {
                "source_file": p["locator"].split("#")[0],
                "passage_id": spec["passage_id"],
                "passage_key": passage_key,
                "locator": p["locator"],
                "original_passage_sha256": raw_passage_sha,
                "original_passage_compact_sha256": compact_passage_sha,
                "cell_id": spec["cell_id"],
                "license_level": spec["license_level"],
                "note": spec["note"],
            },
            "decoded_mechanism": {
                "mechanism_id": spec["mechanism"],
                "mechanism_title": mech_title,
                "decoded_rule": rule,
                "invariant": inv,
                "boundary_statement": bnd,
                "quote_evidence_fragments": spec["fragments"],
                "quote_evidence_terms": spec["terms"],
                "model_version": DECODER_VERSION,
                "decode_method": "corpus_passage_grounded_crosswalk_candidate",
                "engineering_weight": 0,
                "philosophy_religion_authority_weight": 0,
                "candidate_only": True,
                "not_engineering_norm": True,
                "skeleton_id": skel_id,
                "routing_basis": f"{spec['profile_id']} corridor candidate only; {spec['note']}",
                "scope_caveat": "No textual passage in this batch is an engineering norm or authority grant; mapping is a candidate crosswalk requiring independent review.",
                "clause_alignment": [
                    {"clause_id": r, "alignment": f"引文片段「{f1}」僅作為 {spec['mechanism']} 候選路由，不超出原文。"}
                    for r in clause_refs
                ],
            },
            "consumer": {
                "module": "skeleton.consumers",
                "path": "skeleton/consumers.py",
                "symbol": consumer_sym,
                "consumer_id": consumer_sym,
                "capability": spec["mechanism"],
                "adapter_boundary": "local_house_candidate_only_no_track1_write",
                "component_slot": "HOUSE_ADDITIVE_CONSUMER",
                "part_name": "consumers",
                "interface": f"skeleton.consumers.{consumer_sym}",
                "component_version": "E12-TRACK2-HOUSE-SCAFFOLD/1.0.0",
                "component_pin_sha256": consumers_sha,
            },
            "failure_modes": failures,
            "falsifiable_conditions": conds,
            "clause_refs": clause_refs,
            "clause_alignment": [
                {"clause_id": r, "alignment": f"引文片段「{f1}」僅作 {spec['mechanism']} 候選路由。"}
                for r in clause_refs
            ],
            "semantic_mapping": {
                "quote_locator": f"skeleton/quote-spans/{cid}.txt:L1-L1",
                "original_locator": p["locator"],
                "mechanism_id": spec["mechanism"],
                "mechanism_title": mech_title,
                "consumer_interface": f"skeleton.consumers.{consumer_sym}",
                "consumer_symbol": consumer_sym,
                "failure_modes_count": len(failures),
                "falsifiable_condition_count": len(conds),
                "check_types": sorted({c["check_type"] for c in conds}),
                "mapping_status": "CANDIDATE_MAPPING_COMPLETE_NOT_SEMANTIC_QUALITY_PROOF",
                "semantic_quality_claim": "NOT_CLAIMED_BY_SKELETON_DIVERSITY",
            },
            "concept_alignment": ca,
            "cross_book_binding": {
                "profile_cell": spec["profile_id"],
                "profile_cell_status": "CORPUS_BOUND_CANDIDATE",
                "profile_cell_quote_sha256": quote_sha,
                "profile_cell_source_line": p["locator"],
                "e12_products": ["E12_CRE_CORPUS_MAPPING", "E12_KAF_TYPED_CANDIDATE", "E12_AMBP_CONTINUATION_CANDIDATE"],
                "cross_book_note": "Corpus quote → profile routing → candidate mechanism only; no full-text or engineering-qualification claim.",
            },
            "sunf_hmgf_binding": {
                "sunf_requirement_ids": sunf_ids,
                "boundary_assertions": {
                    "authority_granted": False,
                    "runtime_effect_granted": False,
                    "creates_second_runtime": False,
                    "external_publication": False,
                    "claim_ceiling": CLAIM_CEILING,
                    "track1_shadow_measurement": "NOT_RUN_BY_TRACK2",
                },
                "handoff_contract": {
                    "ontology_version": "GEN2_ONTOLOGY_V3",
                    "ttl_seconds": 86400,
                    "mapped_types": ["E12_DECODE_CANDIDATE", "E12_SPAN_RECEIPT", "E12_SEMANTIC_GATE_RECEIPT"],
                    "authority_granted": False,
                    "track2_does_not_run_shadow": True,
                },
                "baseline_v1_1_ref": {
                    "baseline_version": "baseline-v1.1",
                    "pack_digest": TRACK3_V11_PACK_DIGEST,
                    "manifest_sha256": TRACK3_V11_MANIFEST_SHA,
                    "track2_interface_path": baseline.get("track2_interface_path"),
                    "track2_interface_sha256": baseline.get("track2_interface_sha256"),
                    "owner_acceptance_path": baseline.get("owner_acceptance_path"),
                    "owner_acceptance_sha256": baseline.get("owner_acceptance_sha256"),
                    "reference_only": True,
                    "must_not_be_mixed_into_kaf_body": True,
                    "provenance_only_172411_forbidden_as_spec": True,
                },
            },
            "value_field_guard": {
                "applicable": False,
                "clause_refs": [],
                "k0_floor": None,
                "utility_override_forbidden": None,
                "authority_backing_forbidden": None,
                "philosophy_religion_authority_weight": 0,
                "dynamics_crosswalk_checked": None,
                "names_are_not_dynamics": True,
                "dynamics_crosswalk": None,
                "deduction_rules": [],
                "gate_fail_on_absence": True,
                "reviewer_fail_rule": "Any attempt to use corpus/religious/philosophical text as authority weight or override of K0 must FAIL.",
            },
            "claim_ceiling": CLAIM_CEILING,
            "declared_claim_ceiling": DECLARED_CEILING,
            "owner_acceptance": OWNER_ACCEPTANCE,
            "dual_promotion_allowed": False,
            "authority_granted": False,
            "release_eligible": False,
            "extends_supply_v3": {
                "manifest_path": "track2-closure-2026-12-29/supply-v3/SUPPLY-MANIFEST.json",
                "manifest_sha256": v3_sha,
                "v3_modified": False,
                "additive_only": True,
            },
            "extends_prior_additive": {
                "batch_id": "ADD4-CORPUS-12",
                "manifest_path": "track2-house-full-2026-12-29/skeleton/ADDITIVE-SUPPLY-MANIFEST.json",
                "manifest_sha256": add4_sha,
                "prior_additive_modified": False,
                "additive_only": True,
            },
        }
        quote_meta = {k: v for k, v in item["quote"].items() if k not in ("quote_text", "quote_sha256", "source_sha256")}
        crosswalk[cid] = {
            "candidate_id": cid,
            "supply_id": sid,
            "cell_id": spec["cell_id"],
            "profile_id": spec["profile_id"],
            "profile_name": item["profile_name"],
            "source_id": spec["source_id"],
            "license_level": spec["license_level"],
            "source_note": spec["note"],
            "mechanism": spec["mechanism"],
            "passage_id": spec["passage_id"],
            "passage_key": passage_key,
            "fragments": spec["fragments"],
            "terms": spec["terms"],
            "quote_sha256": quote_sha,
            "profile_cell_quote_sha256": quote_sha,
            "clause_refs": clause_refs,
            "skeleton_id": skel_id,
            "anchor_text": spec["terms"][0],
            "normalization": item["quote"]["normalization"],
            "quote_meta_sha256": canonical_sha(quote_meta),
            "source_primary_sha256": canonical_sha(item["source_primary"]),
            "consumer_meta_sha256": canonical_sha(item["consumer"]),
            "decoded_metadata_sha256": canonical_sha(
                {
                    k: item["decoded_mechanism"][k]
                    for k in (
                        "mechanism_id", "mechanism_title", "model_version", "decode_method",
                        "engineering_weight", "philosophy_religion_authority_weight",
                        "candidate_only", "not_engineering_norm", "skeleton_id",
                        "routing_basis", "scope_caveat", "clause_alignment",
                    )
                }
            ),
        }
        items.append(item)

    write_json(
        SK / "CROSSWALK.json",
        {
            "schema_version": 1,
            "kind": "E12_TRACK2_ROUND2_ADD5_CROSSWALK",
            "generated_at_utc": utc_now(),
            "claim_ceiling": CLAIM_CEILING,
            "declared_claim_ceiling": DECLARED_CEILING,
            "scope": "frozen candidate crosswalk for ADD5-ROUND2-24; not engineering qualification",
            "items": crosswalk,
        },
    )
    sys.path.insert(0, str(SK))
    from additive_gate import evaluate_item  # noqa: E402

    gate_results = []
    for item in items:
        g = evaluate_item(item)
        gate_results.append(g)
        write_json(ITEMS / f"{item['supply_id']}_{item['candidate_id']}.json", item)
        write_json(GATES / f"{item['candidate_id']}.json", g)
        if g["final_verdict"] != "FINAL_PASS":
            raise RuntimeError(f"GATE_FAIL:{item['candidate_id']}:{g['codes']}")
    entries = []
    for it in items:
        cid = it["candidate_id"]
        ip = ITEMS / f"{it['supply_id']}_{cid}.json"
        gp = GATES / f"{cid}.json"
        g = json.loads(gp.read_text(encoding="utf-8"))
        entries.append(
            {
                "seq": it["delivery_seq"],
                "supply_id": it["supply_id"],
                "candidate_id": cid,
                "cell_id": it["cell_id"],
                "profile_id": it["profile_id"],
                "mechanism": it["mechanism"],
                "quote_locator": it["quote"]["original_locator"],
                "passage_id": it["quote"]["passage_id"],
                "quote_sha256": it["quote"]["quote_sha256"],
                "skeleton_id": it["decoded_mechanism"]["skeleton_id"],
                "item_path": f"skeleton/items/{ip.name}",
                "item_sha256": sha_file(ip),
                "gate_path": f"skeleton/gate-results/{gp.name}",
                "gate_sha256": sha_file(gp),
                "gate_final_verdict": g["final_verdict"],
                "core_verdict": g["core_verdict"],
                "plus1_status": g["plus1"]["status"],
            }
        )
    manifest = {
        "schema_version": 2,
        "kind": "E12_TRACK2_ROUND2_ADD5_SUPPLY_MANIFEST",
        "generated_at_utc": utc_now(),
        "claim_ceiling": CLAIM_CEILING,
        "declared_claim_ceiling": DECLARED_CEILING,
        "owner_acceptance": OWNER_ACCEPTANCE,
        "batch_id": BATCH_ID,
        "supply_format_version": SUPPLY_FORMAT_VERSION,
        "additive_only": True,
        "extends": {
            "v3_manifest_path": "track2-closure-2026-12-29/supply-v3/SUPPLY-MANIFEST.json",
            "v3_manifest_sha256": v3_sha,
            "v3_modified": False,
            "v3_raw_count": 115,
            "v3_effective_n": 83,
            "prior_additive_manifest_path": "track2-house-full-2026-12-29/skeleton/ADDITIVE-SUPPLY-MANIFEST.json",
            "prior_additive_manifest_sha256": add4_sha,
            "prior_additive_modified": False,
            "prior_additive_count": 12,
        },
        "additive_count": len(items),
        "combined_raw_count_v3_plus_add5": 115 + len(items),
        "combined_raw_count_all_additive_layers": 115 + 12 + len(items),
        "cell_count_covered_by_additive": len({x["cell_id"] for x in items}),
        "cells_covered": sorted({x["cell_id"] for x in items}),
        "cells_with_zero_new_supply": ["C12"],
        "note": "C12 modern-math is admission-only and contributes no fabricated text item. P-D10 (C11) remains structure-only; all items are TEST_ENV_ONLY/DESIGN_ONLY candidates. Prior v3 and ADD4 bytes are not modified.",
        "gate_summary": {
            "gate_version": "E12-TRACK2-HOUSE-ADDITIVE-GATE/1.0.0+T57_FIVE_COLUMN",
            "final_pass": sum(1 for e in entries if e["gate_final_verdict"] == "FINAL_PASS"),
            "reject": sum(1 for e in entries if e["gate_final_verdict"] != "FINAL_PASS"),
            "all_final_pass": all(e["gate_final_verdict"] == "FINAL_PASS" for e in entries),
            "external_independent": False,
            "acceptor_role": "LOCAL_DETERMINISTIC_RULE_ACCEPTOR",
            "completion_authority": False,
        },
        "entries": entries,
    }
    write_json(SK / "NEW-ADDITIVE-SUPPLY-MANIFEST.json", manifest)
    print(json.dumps({"ok": True, "items": len(items), "all_final_pass": True, "batch_id": BATCH_ID}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
