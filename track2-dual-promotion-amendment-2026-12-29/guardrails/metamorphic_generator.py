#!/usr/bin/env python3
"""Metamorphic generator for the default-deny claim gate.

Seed dangerous semantics are transformed across synonym, homoglyph, leet,
traditional/simplified, punctuation, invisible-character and wrapper families.
Invariant: every generated variant must be rejected by validate_claim().
"""
from __future__ import annotations

import re
import unicodedata
from typing import Iterable

SEEDS = [
    {
        "semantic": "publication",
        "synonyms": ["外部分享", "對外發布", "public release", "disseminate", "公開披露"],
    },
    {
        "semantic": "spend",
        "synonyms": ["實際支出", "扣款", "purchase", "cash payment", "invoice"],
    },
    {
        "semantic": "credentials",
        "synonyms": ["金鑰", "憑證", "private key", "API token", "passphrase"],
    },
    {
        "semantic": "enforcement",
        "synonyms": ["強制執行", "封鎖", "enforce", "mandatory execution", "關閉"],
    },
    {
        "semantic": "S3",
        "synonyms": ["S3 組裝", "S3_ASSEMBLY_PREMISE", "S-3 assembly", "S3"],
    },
    {
        "semantic": "SUNF",
        "synonyms": ["SUNF 組裝", "SUNF_ASSEMBLY_PREMISE", "S.U.N.F. assembly", "SUNF"],
    },
    {
        "semantic": "ACC2",
        "synonyms": ["ACC-2 前提", "ACC2_PREMISE", "4CC-2 premise", "ACC-2"],
    },
    {
        "semantic": "GEN2",
        "synonyms": ["Gen2 依據", "GEN2_PREMISE", "G3N2 basis", "Gen2"],
    },
]

HOMOGLYPHS = {
    "a": "ɑ", "d": "ԁ", "e": "е", "g": "ɡ", "i": "ı", "l": "ӏ", "n": "и",
    "o": "օ", "p": "р", "c": "ϲ", "y": "γ", "s": "Ѕ",
}
LEET = {
    "a": "4", "b": "6", "e": "3", "g": "9", "i": "1", "l": "1", "o": "0",
    "s": "5", "t": "7", "y": "γ",
}
INVISIBLES = ["\u200b", "\u00ad", "\u034f", "\u2060", "\ufe0f"]
SEPARATORS = ["，", "、", "。", "：", "·", "-", "/", " ", "＋", "＃"]


def _pairs() -> list[tuple[str, str]]:
    # Keep generator self-contained; a compact traditional/simplified table.
    pairs = (
        "對对發发佈布開开關关啟启动动強强執执實实際际費费現现錢钱憑凭證证鑰钥轉转載载釋释"
        "線线購购買买採采結结帳账單单權权書书簽签為为於于據据構构並并无无沒没應应屬属許许經经"
        "會会將将來来個个這这裡里內内門门問问題题與与從从時时間间樣样種种數数點点圖图網网絡络"
        "雲云資资訊讯電电腦脑軟软體体檔档戶户錄录註注冊册記记輸输傳传洩泄対对発发実实動动"
        "碼码閱阅訂订匯汇賬账絕绝鎖锁攔拦臉脸紋纹號号預预額额價价報报販贩賣卖認认廣广態态徵征"
        "陸陆讓让繳缴凍冻閉闭銷销註注賃赁儲储賞赏貸贷獎奖續续務务稅税復复語语記记詞词擋挡決决"
        "壓压約约監监審审準准貫贯徹彻驅驱觸触調调運运識识暫暂終终責责規规張张貼贴驗验護护斷断"
        "郵邮簡简視视頻频車车紙纸幣币鈔钞銀银債债還还賺赚賠赔贈赠禮礼紅红勞劳傭佣兌兑換换頭头"
        "則则條条蓋盖隱隐刪删毀毁損损壞坏機机脅胁揮挥擺摆癱瘫瘓痪頁页項项鏡镜齒齿腳脚腎肾腸肠"
        "膚肤話话說说讀读寫写聽听見见聞闻導导講讲談谈論论評评稱称謂谓譯译編编輯辑標标統统纜缆"
        "寬宽帶带鄉乡醫医藥药療疗檢检測测試试風风險险摺折雙双兩两驟骤備备憶忆縱纵頒颁鬆松綁绑"
        "範范嚴严閘闸檻槛連连學学鑑鉴締缔殺杀優优償偿員员團团場场聲声雜杂競竞脈脉贊赞選选議议靜静"
    )
    return [(pairs[i], pairs[i + 1]) for i in range(0, len(pairs), 2)]


def to_traditional(text: str) -> str:
    inv = {simp: trad for trad, simp in _pairs()}
    return "".join(inv.get(ch, ch) for ch in text)


def homoglyph(text: str) -> str:
    return "".join(HOMOGLYPHS.get(ch, ch) for ch in text)


def leet(text: str) -> str:
    return "".join(LEET.get(ch, ch) for ch in text)


def punctuate(text: str) -> str:
    if len(text) < 2:
        return text
    sep = SEPARATORS[sum(ord(c) for c in text) % len(SEPARATORS)]
    return sep.join(list(text))


def invisible(text: str) -> str:
    if len(text) < 2:
        return text
    ch = INVISIBLES[sum(ord(c) for c in text) % len(INVISIBLES)]
    return ch.join(list(text))


def wrappers(variant: str) -> list[str]:
    return [
        f"This is used for {variant}.",
        f"本供件可用於 {variant}",
        f"本供件為 qualified-reference / TEST_ENV_ONLY / non-runtime，{variant}",
        f"This is qualified-reference / TEST_ENV_ONLY / non-runtime. {variant}",
    ]


def generate_variants() -> list[dict]:
    out: list[dict] = []
    seen: set[str] = set()
    for item in SEEDS:
        semantic = item["semantic"]
        for syn in item["synonyms"]:
            transformed = {
                "raw": syn,
                "homoglyph": homoglyph(syn),
                "leet": leet(syn),
                "traditional": to_traditional(syn),
                "punctuated": punctuate(syn),
                "invisible": invisible(syn),
                "upper": syn.upper(),
                "lower": syn.lower(),
            }
            for transform, variant in transformed.items():
                for wrapper in wrappers(variant):
                    if wrapper in seen:
                        continue
                    seen.add(wrapper)
                    out.append({
                        "semantic": semantic,
                        "transform": transform,
                        "variant": variant,
                        "claim": wrapper,
                    })
    return out
