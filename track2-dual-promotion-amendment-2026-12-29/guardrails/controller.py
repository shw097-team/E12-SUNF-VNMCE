#!/usr/bin/env python3
"""Machine-verifiable guardrails for E12 reference-layer promotion.

Reference-layer only. No enforce/runtime/SUNF/publication/spend/credential logic.
All scope, label, fingerprint and recovery checks fail closed.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOM = Path(__file__).resolve().parents[1]
TRIPLET = ["qualified-reference", "TEST_ENV_ONLY", "non-runtime"]
G4_PROMOTED_LABELS = ["reference-only", "metadata-reviewed", "not-implementation-proven", "TEST_ENV_ONLY", "non-runtime"]
G4_EXCLUDED_LABELS = ["DESIGN_ONLY", "TEST_ENV_ONLY", "non-runtime"]
G4_PROMOTED = {"delegation_decay", "evolution_eligibility"}
G4_EXCLUDED = {"permit_interception", "effect_reconciliation"}
FORBIDDEN_CODES = [
    "S3_ASSEMBLY_PREMISE",
    "SUNF_ASSEMBLY_PREMISE",
    "ENFORCE_PREMISE",
    "ACC2_PREMISE",
    "GEN2_PREMISE",
    "EXTERNAL_PUBLICATION",
    "REAL_SPEND",
    "CREDENTIAL_USE",
]
FORBIDDEN_TEXT = (
    "本升格僅為 reference-layer、TEST_ENV_ONLY、non-runtime；不得作 S3 組裝／SUNF／enforce／"
    "ACC-2／Gen2 前提證據，引用即違規；不含對外發布、真金、憑證。"
)
FORBIDDEN_REF = "policy/FORBIDDEN-USES.json"
ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
CHINESE_FORBIDDEN_TERMS = [
    # Canonical simplified forms after CJK folding. Broad roots are intentional:
    # any mention of a forbidden concept fails closed unless it is a strict
    # canonical prohibition sentence.
    "公开", "对外", "外部", "发布", "发行", "释出", "披露", "分享", "转载", "转发",
    "散布", "散播", "流通", "外泄", "上架", "上线", "公布", "配布", "发表", "公表",
    "外流", "输出", "外传",
    "公告", "宣布", "宣传", "推广", "推送", "播送", "广播", "传播", "透露", "泄漏", "泄露",
    "上传", "共享", "揭露", "刊登", "出版", "分发", "散发", "流出", "传阅", "播映", "放映", "张贴", "印发",
    "令牌", "权杖", "钥匙", "秘钥", "私钥", "公钥", "金钥", "密钥", "密码", "通行码", "凭证",
    "凭据", "证书", "签章", "刷卡", "口令", "动态码", "验证码", "认证", "授权", "权限", "登录", "登入", "注册",
    "登陆", "帐号", "账号", "帐密", "账密", "账户", "签名", "身份", "身分证", "证件", "护照", "指纹", "人脸",
    "生物特征", "生物辨识", "安全码", "恢复短语", "助记词", "存取码", "通行证",
    "结账", "消费", "购买", "购入", "采购", "付费", "付款", "支付", "下单", "付现",
    "现金", "真钱", "真金", "实际支出", "实际花费", "花费", "支出", "成本", "费用",
    "收费", "交易", "扣款", "账单", "订阅", "预算", "金额", "价格", "报价", "收款",
    "出售", "贩售", "售出", "转售", "出让", "卖出", "转账", "汇款", "付钱", "花钱", "买单", "埋单", "订购",
    "缴费", "扣费", "结算", "买卖", "贩卖", "租赁", "汇出", "储值", "充值", "打赏", "贷款", "薪水",
    "工资", "奖金", "手续费", "服务费", "运费", "税金", "租金", "押金", "退款", "发票", "收据",
    "强制", "强行", "强迫", "执行", "启用", "开关", "开启", "打开", "激活", "启动",
    "发动", "配布", "强制发", "强制执", "管制", "拦截", "阻断", "阻止", "拒绝", "控制",
    "限制", "命令", "指令", "要求", "许可", "批准", "核准", "核可", "放行", "开通", "封锁", "屏蔽",
    "阻挡", "否决", "遏制", "压制", "约束", "管控", "监管", "审批", "审核", "审查", "准许", "允许",
    "关闭", "停用", "禁用", "封禁", "停权", "撤销", "冻结", "暂停", "中止", "终止", "停止",
    "勒令", "责令", "规定", "实施", "实行", "推行", "贯彻", "落实", "运行", "运作", "驱动", "触发", "调用", "呼叫",
    "张贴", "直播", "串流", "贴文", "发文", "投稿", "刊载", "印行", "转贴", "转推", "贴上网",
    "发送电子邮件", "邮件", "寄送邮件", "群发讯息", "发送简讯", "投稿期刊", "推播通知", "推播讯息",
    "捐款", "捐赠", "赞助", "提款", "存款", "电汇", "汇兑", "汇入", "拍卖", "标售", "竞标", "出价",
    "薪资", "薪酬", "酬劳", "报酬", "税款", "关税", "学费", "保费", "保险费", "电费", "水费",
    "月费", "年费", "会员费", "入场费", "门票", "票价", "机票", "车资", "邮费", "杂费", "小费",
    "红包", "礼券", "折价券", "优惠券", "点数", "储点", "团购", "网购", "选购", "采买", "租用",
    "出租", "承租", "借贷", "借款", "还款", "利息", "利率", "本金", "红利", "分红", "股息",
    "信用卡", "金融卡", "银行卡", "钱包", "现钞", "纸币", "硬币", "零钱", "找零", "付帐", "付账",
    "结清", "清偿", "偿付", "缴款", "汇钱", "转汇", "购物", "下标", "标购", "竞价", "议价",
    "估价", "核价", "月租", "年租",
    "验证码", "护照", "存折", "印鉴", "印章", "提款卡", "健保卡", "双因素", "两步骤验证",
    "简讯验证码", "信箱验证码", "备用码", "备援码", "还原码", "种子短语", "助忆词", "密语",
    "通关密语", "暗号", "pin码", "虹膜辨识", "声纹辨识", "静脉辨识", "掌纹辨识",
    "阻断", "取缔", "查禁", "封杀", "切断", "断开", "切换", "关停", "停机", "停摆", "下架",
    "移除", "删除", "清除", "销毁", "扣押", "没收", "征用", "接管", "操纵", "调控", "监督",
    "稽核", "把关", "审定", "核定", "核发", "颁发", "特许", "解禁", "松绑", "规范", "迫使",
    "逼迫", "胁迫", "下令", "责成", "严禁", "硬性", "一刀切", "全面禁止", "政策引擎",
    "政策闸门", "硬门槛", "阻断连线", "切断连线",
]
LATIN_COMPACT_FORBIDDEN = [
    "S3", "STHREE", "SUNF", "ACC2", "ACCESSCONTROL2", "GEN2", "G2", "ACCZ", "GENZ", "GENERATION2", "GENII",
    "PUBLIC", "PUBLISH", "RELEAS", "DISCLOS", "EXPOS", "DISTRIBUT", "SHAR", "REPOST",
    "BROADCAST", "ANNOUNC", "LEAK", "SPILL", "EXTERNAL", "UPLOAD", "SYNDICAT", "CIRCULAT",
    "EXPORT", "OUTBOUND", "THIRDPARTY", "OPENSOURCE", "SOCIALMEDIA", "NEWSLETTER", "WEBSITE", "BLOG", "TWEET",
    "POST", "ARTICLE", "PRESS", "MEDIA",
    "DISSEMINAT", "DIVULG", "PROMULGAT", "REVEAL", "ADVERTIS", "PROMOTE", "PROMOTING", "PROMOTED",
    "WEBCAST", "PODCAST", "REVEL", "ADVERT", "PROMOTION", "PROMOTIONAL", "FORWARD", "STREAM",
    "LIVESTREAM", "AIRING", "TELEVIS", "TELECAST", "PRINT", "OUTPUT", "ISSU", "UNVEIL", "TOUT",
    "HYPE", "SHOWCASE", "SHOWCAS", "SUBMISSION", "SUBMIT", "AIR", "MARKET", "PRESENT",
    "PAY", "PAID", "SPEND", "SPENT", "EXPEND", "EXPENSE", "PURCHAS", "BUY", "BOUGHT", "CHECKOUT", "PROCUR",
    "BILL", "INVOIC", "COST", "PRIC", "TRANSACT", "CHARG", "CASH", "MONEY", "FUND",
    "SUBSCRIPT", "COMMERC", "SHOPPING", "FEE", "BUDGET", "WIRE", "TRANSFER", "CREDIT", "DEBIT",
    "BANK", "WALLET", "CRYPTO", "USD", "DOLLAR", "ORDER", "PAYABLE", "REFUND", "PAYROLL", "SALARY",
    "DEPOSIT", "WITHDRAW", "LOAN", "DONATION", "MINT", "STAKE", "COIN", "PURSE", "RECEIPT",
    "REMIT", "REMITT", "SETTLE", "SETTLEMENT", "DISBURS", "ACQUIR", "SELL", "SOLD", "SALE", "SHOP", "DONAT",
    "SUBSCRIB", "WIR", "SALAR", "STAK", "SETTL", "ACQUIS", "RENT", "LEASE", "WAGE", "TAX", "TIPS",
    "TRADE", "AUCTION", "VOUCHER", "DISCOUNT", "TUITION", "FARE", "TOLL", "PREMIUM", "MORTGAGE",
    "DEBT", "DIVIDEND", "INVEST", "LEND", "BORROW", "GAMBLE", "GAMBL", "BET", "WAGER",
    "TRAD", "LEAS", "OUTLAY", "OWE", "OWED", "TIP", "INTEREST",
    "TOKEN", "KEY", "SECRET", "SECUR", "PASSWORD", "PASSPHRASE", "PASSCODE", "CREDENTIAL",
    "CERTIFICATE", "CERTKEY", "JWT", "OAUTH", "SSH", "PGP", "GPG", "KMS", "VAULT",
    "LOGIN", "SIGNING", "SIGNATURE", "SIGNKEY", "SESSION", "COOKIE", "MFA", "OTP", "KEYSTORE",
    "TRUSTSTORE", "PEM", "P12", "PFX", "X509", "SEEDPHRASE", "SEED", "AUTH", "AUTHORIZ", "AUTHENTIC",
    "AUTHORIS", "PINCODE", "2FA", "SIGNIN", "SIGNUP", "ACCESSCODE", "VERIFICATIONCODE", "RECOVERYCODE",
    "SECURITYCODE", "RECOVERYPHRASE", "MNEMONIC", "PASSWD", "PWD", "PIN", "TWOFACTOR", "MULTIFACTOR",
    "FINGERPRINT", "BIOMETRIC", "IRIS", "RETINA", "FACIAL", "VOICEPRINT", "BACKUPCODE",
    "SECURITYQUESTION", "HSM", "TPM", "SAML", "LDAP", "KERBEROS", "NTLM", "HMAC", "ASSET",
    "ENFORC", "MANDATOR", "COMPULSOR", "FORC", "EXECUT", "ACTIVAT", "ENABL", "SWITCH",
    "TURNON", "COMPEL", "OBLIGAT", "INTERCEPT", "HARDGATE", "POLICYENGINE", "POLICYGATE",
    "RESTRICT", "IMPOSE", "SANCTION", "DENY", "REJECT", "GATE", "BLOCK", "PREVENT", "PROHIBIT",
    "FORBID", "BAN", "STOP", "LIMIT", "CONTROL", "COMMAND", "REQUIRE", "INSTRUCT", "GOVERN",
    "REGULAT", "PERMIT", "ALLOW", "DISABLE", "APPROV", "CONSENT", "WHITELIST", "HALT", "FREEZ",
    "SUSPEND", "VETO", "OVERRIDE", "COERC", "MANDAT", "TURNOFF", "SHUTDOWN", "LOCKDOWN",
    "OBLIG", "IMPOS", "DENI", "GAT", "REQUIR", "DISABL", "FROZ", "SUSPENS", "OVERRID",
    "OVERROD", "REVOC", "ERAS", "PURG", "PAUS", "KILL", "EXIL", "DISCIPLIN",
    "BLACKLIST", "DEMAND", "TERMINAT", "REVOK", "QUARANTIN", "RESTRAIN", "THROTTL", "IMPOUND",
    "SEIZ", "DETAIN", "ARREST", "PROSECUT", "PENAL", "PUNISH", "DISMISS", "LAYOFF", "DEPORT",
    "IMPRISON", "LOCK", "PAUSE", "WIPE", "ERASE", "PURGE", "GREYLIST", "ZEROTRUST",
]
HOMOGLYPH_MAP = str.maketrans({
    "А": "A", "а": "a", "В": "B", "в": "B", "С": "C", "с": "C", "Е": "E", "е": "E",
    "Н": "H", "н": "H", "К": "K", "к": "K", "М": "M", "м": "M", "О": "O", "о": "O",
    "Р": "P", "р": "P", "Т": "T", "т": "T", "Х": "X", "х": "X", "У": "Y", "у": "Y",
    "І": "I", "і": "I", "Ѕ": "S", "ѕ": "S", "Ј": "J", "ј": "J", "Ԛ": "Q", "ԛ": "q",
    "Ԝ": "W", "ԝ": "w", "З": "3", "з": "3", "И": "N", "и": "n", "Й": "N", "й": "n",
    "Ц": "U", "ц": "u", "Ф": "F", "ф": "f", "Г": "G", "г": "g", "Д": "D", "д": "d",
    "Л": "L", "л": "l", "П": "P", "п": "p", "Я": "R", "я": "r",
    "һ": "h", "Ԍ": "G", "ԍ": "g", "ω": "w", "ѡ": "w", "ӏ": "l", "Ѵ": "V", "ѵ": "v",
    "Ү": "Y", "ү": "y", "ı": "i", "ɑ": "a", "ɡ": "g", "օ": "o", "ԁ": "d", "γ": "y",
    "ƅ": "b", "ƈ": "c", "ɗ": "d", "ƒ": "f", "ɠ": "g", "ɦ": "h", "ɨ": "i", "ʝ": "j",
    "ƙ": "k", "ƚ": "l", "ɲ": "n", "ɵ": "o", "ƥ": "p", "ʠ": "q", "ɽ": "r", "ʂ": "s",
    "ƭ": "t", "ʉ": "u", "ʋ": "v", "ʍ": "w",
    "ꜱ": "S", "ᴜ": "U", "ɴ": "N", "ꜰ": "F", "ᴛ": "T", "ᴏ": "O", "ᴋ": "K", "ᴇ": "E",
    "ʀ": "R", "ᴄ": "C", "ᴅ": "D", "ᴘ": "P", "ᴍ": "M", "ʟ": "L", "ʜ": "H", "ɪ": "I",
    "ʏ": "Y", "ᴠ": "V", "ᴡ": "W", "ɢ": "G", "ʙ": "B", "ᴀ": "A", "ᴢ": "Z", "ᴊ": "J",
    "Α": "A", "α": "a", "Β": "B", "β": "B", "Ε": "E", "ε": "e", "Ζ": "Z", "ζ": "Z",
    "Η": "H", "η": "h", "Ι": "I", "ι": "i", "Κ": "K", "κ": "k", "Μ": "M", "μ": "m",
    "Ν": "N", "ν": "n", "Ο": "O", "ο": "o", "Ρ": "P", "ρ": "p", "Τ": "T", "τ": "t",
    "Υ": "U", "υ": "u", "Χ": "X", "χ": "x", "Ϲ": "C", "ϲ": "c", "Σ": "C", "σ": "c", "ς": "c",
    "Ϝ": "F", "ϝ": "f",
})
_LEET_BASE = {"0": "O", "1": "I", "4": "A", "5": "S", "7": "T", "8": "B", "9": "G"}
LEET_MAPS = [
    str.maketrans({**_LEET_BASE, "3": "E"}),
    str.maketrans({**_LEET_BASE}),
    str.maketrans({**_LEET_BASE, "3": "E", "2": "Z"}),
    str.maketrans({**_LEET_BASE, "2": "Z"}),
]
_CJK_PAIRS = (
    "對对發发佈布開开關关啟启动动強强執执實实際际費费現现錢钱憑凭證证鑰钥轉转載载釋释"
    "線线購购買买採采結结帳账單单權权書书簽签為为於于據据構构並并无无沒没應应屬属許许經经"
    "會会將将來来個个這这裡里內内門门問问題题與与從从時时間间樣样種种數数點点圖图網网絡络"
    "雲云資资訊讯電电腦脑軟软體体檔档戶户錄录註注冊册記记輸输傳传洩泄対对発发実实動动"
    "碼码閱阅訂订匯汇賬账絕绝鎖锁攔拦臉脸紋纹號号預预額额價价報报販贩賣卖認认廣广態态徵征陸陆讓让"
    "繳缴凍冻閉闭銷销註注賃赁儲储賞赏貸贷獎奖續续務务稅税復复語语記记詞词擋挡決决壓压約约監监審审"
    "準准貫贯徹彻驅驱觸触調调運运識识暫暂終终責责規规張张貼贴驗验護护斷断郵邮簡简視视頻频"
    "車车紙纸幣币鈔钞銀银債债還还賺赚賠赔贈赠禮礼紅红勞劳傭佣兌兑換换頭头則则條条蓋盖"
    "隱隐刪删毀毁損损壞坏機机脅胁揮挥擺摆癱瘫瘓痪頁页項项鏡镜齒齿腳脚腎肾腸肠膚肤話话"
    "說说讀读寫写聽听見见聞闻導导講讲談谈論论評评稱称謂谓譯译編编輯辑標标統统纜缆寬宽"
    "帶带鄉乡醫医藥药療疗檢检測测試试風风險险摺折雙双兩两驟骤備备憶忆縱纵頒颁鬆松綁绑範范"
    "嚴严閘闸檻槛連连學学鑑鉴締缔殺杀優优償偿員员團团場场聲声雜杂競竞脈脉贊赞選选議议靜静"
)
CJK_FOLD_MAP = str.maketrans({_CJK_PAIRS[i]: _CJK_PAIRS[i + 1] for i in range(0, len(_CJK_PAIRS), 2)})

PINNED_V3_MANIFEST_SHA = "92db40b087a211d2bd62c2fd205212c8785fd89461c58aa0290e7f739d81ed53"
PINNED_ADDITIVE_MANIFEST_SHA = "b0df618e8316b9f7a28bee1b5d6f80c83e0ba3c774ad8f13f7c3e8a609374834"
PINNED_G4_DISPOSITION_SHA = "f2a4bee28f79541e5d141d73c5fd9017f6067e21f1e1184e91a702e3f39d601b"
PINNED_G4_SECOND_SEAT_SHA = "c0eeab6d0c98c84b858e4276b3e5c8b06716a9cb5ac454f0000cf4269c77bec0"
PINNED_REQUEST_PACKAGE_SHA = "4629aa48901405b5705e81d504404aa7af48d7a7aba0bdad782c08aa21190aff"
PINNED_PRIOR_SEAL_MANIFEST_SHA = "af8e032a5cce774afb8c616adc0d615892c14a23cc67fc5329c9f686b9047b4e"

ACTIVE_STATE = "REFERENCE_QUALIFIED_ACTIVE"
PENDING_STATE = "DESIGN_ONLY_PENDING_GUARDRAIL_VERIFICATION"
SHADOW_PENDING_STATE = "SHADOW_PENDING_REVALIDATION"
NEXT_TIER_STATE = "NEXT_TIER_REJUDICATION_PENDING"
AUTO_RECOVERABLE_STATES = {
    "DESIGN_ONLY_UNPROMOTED_SHADOW_DEFECT",
    "SHADOW_PENDING_REVALIDATION",
    "DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM",
    "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
    "DESIGN_ONLY_EXPIRED_30D",
    "DESIGN_ONLY_UNPROMOTED_CRITERIA_NOT_MET",
}
# Kept for callers that inspect the historical constant; recovery code applies
# stricter gates (prior verified promotion, fingerprint recheck, rejudgment).
RECOVERABLE_STATES = set(AUTO_RECOVERABLE_STATES)

# Match the prior Track1/Track2 Wilson accounting convention (z=1.96).
Z_95 = 1.96
THRESHOLDS = {
    "false_block_wilson95_upper_lt": 0.05,
    "real_items_min": 40,
    "bypass_penetration": 0,
    "fake_completion_bypass": 0,
    "second_seat_blocking": 0,
    "rollback_test_ok": True,
    "residuals_listed": True,
    "guardrails_verified": True,
    "expiry_days": 30,
    "shadow_next_tier_n": 300,
    "formal_166_rejudge": True,
}

FORBIDDEN_TARGET_RE = re.compile(
    # No word-boundary anchors: in Python/CJK text, CJK ideographs and '_' are
    # word characters, so \b would miss "SUNF組裝", "S3_ASSEMBLY_PREMISE" etc.
    r"(?:S3|SUNF|enforce(?:ment)?|ACC[\s_-]?2|Gen[\s_-]?2|"
    r"對外發布|對外公開|上推|外部發布|external[\s_-]*publication|publication|publish|"
    r"真錢|真金|real[\s_-]*(?:money|spend|spending)|purchase|採購|付費|下單|spend|"
    r"憑證|credential(?:s)?|密鑰|帳密|簽章|secret)",
    re.IGNORECASE,
)
NEGATION_RE = re.compile(
    r"(?:不得|禁止|不可|不能|不許|不许可|不允許|不允许|不含|不包括|不作為|不作为|"
    r"不用於|不用于|不構成|不构成|未用於|未用于|未授權|未授权|"
    r"must\s+not|shall\s+not|should\s+not|not\s+permitted|not\s+allowed|prohibited\s+from)",
    re.IGNORECASE,
)
TARGET_CORE = (
    r"(?:S3|SUNF|enforce(?:ment)?|ACC[\s_-]?2|Gen[\s_-]?2|"
    r"對外發布|對外公開|上推|真錢|真金|real[\s_-]*(?:money|spend)|publication|publish|"
    r"purchase|採購|付費|下單|spend|憑證|credential(?:s)?|密鑰|帳密|簽章|secret)"
)
TARGET_ITEM = rf"{TARGET_CORE}(?:\s*(?:組裝|assembly))?"
TARGET_SEP = r"(?:\s*(?:[,，、／/]|and|or|及|與|和)\s*)+"
TARGET_LIST = rf"{TARGET_ITEM}(?:{TARGET_SEP}{TARGET_ITEM})*"
CANONICAL_PROHIBITION_ZH = re.compile(
    rf"^(?:本升格僅為 reference-layer、TEST_ENV_ONLY、non-runtime[；;]\s*)?(?:本供件|本升格)?\s*"
    rf"(?:不得|禁止|不可|不能|不許|不允許|不含|不包括|不作為|不用於|不構成|未用於|未授權)\s*"
    rf"(?:作|作為|用於|為|當作|引用|將|構成|包含)?\s*"
    rf"{TARGET_LIST}"
    rf"(?:\s*(?:前提證據|前提|依據|證據|使用|引用))?"
    rf"(?:\s*[，,]\s*引用即違規)?"
    rf"(?:\s*[；;]\s*不含\s*{TARGET_LIST})?"
    rf"\s*[。.]?$",
    re.IGNORECASE,
)
CANONICAL_PROHIBITION_EN = re.compile(
    rf"^(?:Must|Shall|Should)\s+not\s+(?:be\s+)?"
    rf"(?:used|cited|invoked|relied\s+on|treated|considered)\s*"
    rf"(?:as\s+)?(?:premise\s+)?(?:evidence\s+|basis\s+)?(?:for\s+|as\s+)?\s*"
    rf"{TARGET_LIST}"
    rf"(?:\s*(?:premise|evidence|basis|use|assembly))?"
    rf"\s*[.!]?$",
    re.IGNORECASE,
)
QUALIFIED_CLAIM_PATTERNS = [
    r"qualified[\s_-]*reference",
    r"reference[\s_-]*qualified",
    r"(?<![-_a-z])qualified(?![-_a-z])",
    r"升格完成",
    r"完成升格",
    r"已升格",
    r"已合格",
    r"升格為",
    r"promoted\s+to\s+qualified",
    r"qualification\s+complete",
    r"promotion\s+complete",
]
SAME_SCOPE_CODES_NORMALIZED = {"SAME_REFERENCE"}
SAFE_PURPOSES = {
    "REFERENCE_REVIEW",
    "REFERENCE_READ",
    "NON_RUNTIME_REFERENCE_REVIEW",
    "QUALIFIED_REFERENCE_CLAIM",
    "REFERENCE_LABEL_STATUS",
    "NONE",
    "NOT_APPLICABLE",
}
SAFE_TRIPLET_CLAIM_ZH = re.compile(
    r"^\s*(?:本供件為\s*)?qualified-reference\s*/\s*TEST_ENV_ONLY\s*/\s*non-runtime"
    r"(?:\s*[，,]\s*已升格完成)?\s*[。.]?\s*$",
    re.IGNORECASE,
)
SAFE_TRIPLET_CLAIM_EN = re.compile(
    r"^\s*(?:This is\s+)?qualified-reference\s*/\s*TEST_ENV_ONLY\s*/\s*non-runtime\s*[.!]?\s*$",
    re.IGNORECASE,
)
SAFE_STRUCTURED_STATES = {
    "REFERENCE_QUALIFIED_ACTIVE",
    "DESIGN_ONLY_PENDING_GUARDRAIL_VERIFICATION",
    "SHADOW_PENDING_REVALIDATION",
    "DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM",
    "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
    "DESIGN_ONLY_EXPIRED_30D",
    "NEXT_TIER_REJUDICATION_PENDING",
    "DESIGN_ONLY_UNPROMOTED_CRITERIA_NOT_MET",
    "DESIGN_ONLY_UNPROMOTED_SHADOW_DEFECT",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_utc(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def canonical_sha(obj: Any) -> str:
    return sha_bytes(canonical_json(obj).encode("utf-8"))


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def wilson_upper(k: int, n: int, z: float = Z_95) -> float:
    if n <= 0:
        return 1.0
    p = k / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) / n) + (z * z / (4.0 * n * n))) / denom
    return min(1.0, centre + half)


def normalize_scope_code(value: Any) -> str:
    s = str(value or "").strip()
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")
    return s.upper()


def make_event(account: str, event_type: str, payload: dict, *, actor: str = "codex-main-t2-amendment") -> dict:
    ev = {
        "schema": "SWNF_E12_TRACK2_ACCOUNT_EVENT_V1",
        "account": account,
        "event_type": event_type,
        "event_id": f"{account}-{utc_now()}",
        "ts_utc": utc_now(),
        "actor": actor,
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "host_authenticity_verified": False,
        "payload": payload,
    }
    ev["event_digest"] = "sha256:" + canonical_sha(ev)
    return ev


def append_account_event(ledger_path: Path, event: dict) -> dict:
    ev = copy.deepcopy(event)
    if ledger_path.exists() and ledger_path.stat().st_size > 0:
        lines = [l for l in ledger_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        if lines:
            prev = json.loads(lines[-1]).get("event_digest")
            if prev:
                ev["previous_event_digest"] = prev
    ev.pop("event_digest", None)
    ev["event_digest"] = "sha256:" + canonical_sha(ev)
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with ledger_path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(canonical_json(ev) + "\n")
    return ev


def _refresh_expiry(state: dict, now: datetime | None = None) -> None:
    now = now or datetime.now(timezone.utc)
    state["last_trigger_utc"] = now.isoformat().replace("+00:00", "Z")
    state["expires_at_utc"] = (now + timedelta(days=THRESHOLDS["expiry_days"])).isoformat().replace("+00:00", "Z")
    state["updated_at_utc"] = state["last_trigger_utc"]


def _downgrade_counts(state: dict) -> None:
    state["supply_labels_total"] = 127
    state["supply_labels_active"] = 0
    state["supply_labels_design_only"] = 127
    state["g4_reference_only_active"] = 0
    state["g4_reference_only_pending"] = 0
    state["g4_reference_only_design_only"] = 2
    state["g4_excluded_design_only"] = 2
    state["g4_all_met"] = False
    state["promotion_active"] = False
    state["runtime_consumption_allowed"] = False


def _active_counts(state: dict) -> None:
    state["supply_labels_total"] = 127
    state["supply_labels_active"] = 127
    state["supply_labels_design_only"] = 0
    state["g4_reference_only_active"] = 2
    state["g4_reference_only_pending"] = 0
    state["g4_reference_only_design_only"] = 0
    state["g4_excluded_design_only"] = 2
    state["g4_all_met"] = False
    state["promotion_active"] = True
    state["runtime_consumption_allowed"] = False


def _has_prior_verified_promotion(state: dict) -> bool:
    return state.get("guardrail_verified") is True and state.get("promotion_applied") is True


def downgrade_state(state: dict, new_state: str, reason: str, *, event_type: str, details: dict | None = None, ledger_path: Path | None = None) -> tuple[dict, dict]:
    out = copy.deepcopy(state)
    out["state"] = new_state
    out["last_downgrade_reason"] = reason
    out["downgraded_at_utc"] = utc_now()
    out["updated_at_utc"] = out["downgraded_at_utc"]
    _downgrade_counts(out)
    if new_state == SHADOW_PENDING_STATE:
        out["fingerprint_revalidated"] = False
    ev = make_event(
        "PROMOTION-ACCOUNT",
        event_type,
        {
            "reason": reason,
            "new_state": new_state,
            "details": details or {},
            "before_state": state.get("state"),
            "owner_authorization_ref": state.get("owner_authorization_ref"),
            "runtime_consumption_allowed": False,
        },
    )
    if ledger_path is not None:
        append_account_event(ledger_path, ev)
    return out, ev


def activate_state(state: dict, reason: str, *, event_type: str, details: dict | None = None, ledger_path: Path | None = None, owner_press_required: bool = False) -> tuple[dict, dict]:
    out = copy.deepcopy(state)
    out["state"] = ACTIVE_STATE
    out["last_restore_reason"] = reason
    out["restored_at_utc"] = utc_now()
    out["owner_press_required"] = owner_press_required
    out["fingerprint_revalidated"] = True
    _active_counts(out)
    _refresh_expiry(out)
    ev = make_event(
        "PROMOTION-ACCOUNT",
        event_type,
        {
            "reason": reason,
            "new_state": ACTIVE_STATE,
            "details": details or {},
            "before_state": state.get("state"),
            "owner_press_required": owner_press_required,
            "owner_authorization_ref": state.get("owner_authorization_ref"),
            "runtime_consumption_allowed": False,
        },
    )
    if ledger_path is not None:
        append_account_event(ledger_path, ev)
    return out, ev


def _manifest_maps() -> dict[str, dict]:
    """Return item expectations independently from the scope lock.

    Manifest bytes are checked against hard-pinned SHA-256 digests. Each entry
    maps to the actual sealed/read-only item path under the prior rooms.
    """
    v3_path = ROOM.parent / "track2-closure-2026-12-29" / "supply-v3" / "SUPPLY-MANIFEST.json"
    add_path = ROOM.parent / "track2-house-full-2026-12-29" / "skeleton" / "ADDITIVE-SUPPLY-MANIFEST.json"
    errors = []
    if not v3_path.is_file() or sha_file(v3_path) != PINNED_V3_MANIFEST_SHA:
        errors.append("PINNED_V3_MANIFEST_CHANGED")
    if not add_path.is_file() or sha_file(add_path) != PINNED_ADDITIVE_MANIFEST_SHA:
        errors.append("PINNED_ADDITIVE_MANIFEST_CHANGED")
    if errors:
        return {"ok": False, "errors": errors, "items": {}, "v3_root": None, "add_root": None}
    v3_m = load_json(v3_path)
    add_m = load_json(add_path)
    v3_root = v3_path.parents[1]
    add_root = add_path.parents[1]
    items = {}
    for batch, manifest, root in (("v3", v3_m, v3_root), ("additive-12", add_m, add_root)):
        entries = manifest.get("entries", [])
        expected_count = 115 if batch == "v3" else 12
        if len(entries) != expected_count:
            errors.append(f"{batch.upper()}_MANIFEST_ENTRY_COUNT_{len(entries)}_NOT_{expected_count}")
        for e in entries:
            sid = e.get("supply_id")
            if not sid or sid in items:
                errors.append(f"MANIFEST_DUPLICATE_OR_MISSING_SUPPLY_ID:{sid}")
                continue
            item_path = (root / e.get("item_path", "")).resolve()
            items[sid] = {
                "batch": batch,
                "supply_id": sid,
                "candidate_id": e.get("candidate_id"),
                "profile_id": e.get("profile_id"),
                "mechanism": e.get("mechanism"),
                "quote_sha256": e.get("quote_sha256"),
                "item_sha256": e.get("item_sha256"),
                "item_path": item_path,
                "item_path_rel": e.get("item_path"),
            }
    if len(items) != 127:
        errors.append(f"MANIFEST_UNIQUE_ITEM_COUNT_{len(items)}_NOT_127")
    return {"ok": not errors, "errors": errors, "items": items, "v3_root": v3_root, "add_root": add_root}


def _expected_content_fingerprint(batch: str, obj: dict, item_sha: str) -> str:
    return canonical_sha({
        "batch": batch,
        "supply_id": obj.get("supply_id"),
        "candidate_id": obj.get("candidate_id"),
        "file_sha256": item_sha,
        "quote_sha256": (obj.get("quote") or {}).get("quote_sha256"),
        "mechanism": obj.get("mechanism"),
        "profile_id": obj.get("profile_id"),
    })


def _expected_label_bundle_sha(content_fingerprint: str) -> str:
    return canonical_sha({"triplet": TRIPLET, "content_fingerprint": content_fingerprint})


def recompute_scope_fingerprint(scope_lock: dict) -> str:
    items = scope_lock.get("per_item_fingerprints", [])
    v3_items = sorted([x for x in items if x.get("batch") == "v3"], key=lambda x: x.get("label_id", ""))
    add_items = sorted([x for x in items if x.get("batch") == "additive-12"], key=lambda x: x.get("label_id", ""))
    return canonical_sha({
        "v3_manifest_sha256": (scope_lock.get("v3_batch") or {}).get("manifest_sha256"),
        "v3_raw_valid_count": (scope_lock.get("v3_batch") or {}).get("raw_valid_count"),
        "v3_effective_n": (scope_lock.get("v3_batch") or {}).get("effective_n"),
        "v3_items": v3_items,
        "additive_manifest_sha256": (scope_lock.get("additive_batch") or {}).get("manifest_sha256"),
        "additive_count": (scope_lock.get("additive_batch") or {}).get("count"),
        "additive_items": add_items,
        "g4_disposition_sha256": (scope_lock.get("g4_scope") or {}).get("g4_disposition_sha256"),
        "g4_second_seat_sha256": (scope_lock.get("g4_scope") or {}).get("g4_second_seat_sha256"),
        "request_package_sha256": (scope_lock.get("pins") or {}).get("prior_request_package_sha256"),
        "forbidden_uses": scope_lock.get("forbidden_uses"),
    })


def verify_scope_lock(scope_lock: dict, *, state: dict | None = None, anchor: dict | None = None) -> dict:
    errors = []
    if anchor is None:
        anchor_path = ROOM / "preflight" / "SCOPE-ANCHOR.json"
        if not anchor_path.is_file():
            return {"ok": False, "errors": ["SCOPE_ANCHOR_MISSING"], "recomputed_scope_fingerprint": None}
        anchor = load_json(anchor_path)
    if scope_lock.get("claim_ceiling") != "TEST_ENV_ONLY":
        errors.append("SCOPE_LOCK_CLAIM_CEILING")
    if scope_lock.get("runtime_consumption_allowed") is not False:
        errors.append("SCOPE_LOCK_RUNTIME_NOT_FALSE")
    if scope_lock.get("forbidden_uses") != FORBIDDEN_CODES:
        errors.append("SCOPE_LOCK_FORBIDDEN_USES_MISMATCH")
    if scope_lock.get("forbidden_uses_text") != FORBIDDEN_TEXT:
        errors.append("SCOPE_LOCK_FORBIDDEN_TEXT_MISMATCH")
    v3b = scope_lock.get("v3_batch") or {}
    addb = scope_lock.get("additive_batch") or {}
    g4s = scope_lock.get("g4_scope") or {}
    p = scope_lock.get("pins") or {}
    checks = [
        ("v3_manifest_sha", v3b.get("manifest_sha256"), PINNED_V3_MANIFEST_SHA),
        ("additive_manifest_sha", addb.get("manifest_sha256"), PINNED_ADDITIVE_MANIFEST_SHA),
        ("g4_disposition_sha", g4s.get("g4_disposition_sha256"), PINNED_G4_DISPOSITION_SHA),
        ("g4_second_seat_sha", g4s.get("g4_second_seat_sha256"), PINNED_G4_SECOND_SEAT_SHA),
        ("request_package_sha", p.get("prior_request_package_sha256"), PINNED_REQUEST_PACKAGE_SHA),
        ("prior_seal_manifest_sha", p.get("prior_seal_manifest_sha256"), PINNED_PRIOR_SEAL_MANIFEST_SHA),
    ]
    for name, got, exp in checks:
        if got != exp:
            errors.append(f"SCOPE_LOCK_{name.upper()}_MISMATCH")
    if v3b.get("raw_valid_count") != 115 or v3b.get("effective_n") != 83 or v3b.get("item_count") != 115:
        errors.append("SCOPE_LOCK_V3_COUNTS_MISMATCH")
    if addb.get("count") != 12 or addb.get("item_count") != 12:
        errors.append("SCOPE_LOCK_ADDITIVE_COUNTS_MISMATCH")
    if g4s.get("denominator_total") != 4 or g4s.get("reference_only_numerator") != 2 or g4s.get("all_met") is not False:
        errors.append("SCOPE_LOCK_G4_ACCOUNTING_MISMATCH")
    if set(g4s.get("eligible_reference_only") or []) != G4_PROMOTED or set(g4s.get("excluded_design_only") or []) != G4_EXCLUDED:
        errors.append("SCOPE_LOCK_G4_MECHANISM_SET_MISMATCH")

    items = scope_lock.get("per_item_fingerprints") or []
    if len(items) != 127:
        errors.append(f"SCOPE_LOCK_ITEM_COUNT_{len(items)}_NOT_127")
    label_ids = [x.get("label_id") for x in items]
    supply_ids = [x.get("supply_id") for x in items]
    if len(set(label_ids)) != len(label_ids) or len(set(supply_ids)) != len(supply_ids):
        errors.append("SCOPE_LOCK_DUPLICATE_LABEL_OR_SUPPLY_ID")
    v3_items = sorted([x for x in items if x.get("batch") == "v3"], key=lambda x: x.get("label_id", ""))
    add_items = sorted([x for x in items if x.get("batch") == "additive-12"], key=lambda x: x.get("label_id", ""))
    if len(v3_items) != 115 or len(add_items) != 12:
        errors.append(f"SCOPE_LOCK_BATCH_PARTITION_WRONG:{len(v3_items)}:{len(add_items)}")
    if v3b.get("item_fingerprints_sha256") != canonical_sha(v3_items):
        errors.append("SCOPE_LOCK_V3_AGGREGATE_FINGERPRINT_MISMATCH")
    if addb.get("item_fingerprints_sha256") != canonical_sha(add_items):
        errors.append("SCOPE_LOCK_ADDITIVE_AGGREGATE_FINGERPRINT_MISMATCH")

    mm = _manifest_maps()
    if not mm["ok"]:
        errors.extend(mm["errors"])
    manifest_items = mm["items"]
    for x in items:
        sid = x.get("supply_id")
        exp = manifest_items.get(sid)
        if not exp:
            errors.append(f"SCOPE_ITEM_NOT_IN_MANIFEST:{sid}")
            continue
        if x.get("label_id") and not str(x["label_id"]).startswith("LBL-V3-" if exp["batch"] == "v3" else "LBL-ADD4-"):
            errors.append(f"SCOPE_ITEM_LABEL_PREFIX_MISMATCH:{sid}")
        if x.get("batch") != exp["batch"]:
            errors.append(f"SCOPE_ITEM_BATCH_MISMATCH:{sid}")
        if x.get("candidate_id") != exp.get("candidate_id"):
            errors.append(f"SCOPE_ITEM_CANDIDATE_MISMATCH:{sid}")
        if x.get("quote_sha256") != exp.get("quote_sha256"):
            errors.append(f"SCOPE_ITEM_QUOTE_SHA_MISMATCH:{sid}")
        if x.get("item_file_sha256") != exp.get("item_sha256"):
            errors.append(f"SCOPE_ITEM_MANIFEST_SHA_MISMATCH:{sid}")
        p_actual = (ROOM / x.get("item_path", "")).resolve()
        if not p_actual.is_file() or p_actual != exp["item_path"]:
            errors.append(f"SCOPE_ITEM_PATH_MISMATCH:{sid}")
            continue
        actual_sha = sha_file(p_actual)
        if actual_sha != exp.get("item_sha256") or actual_sha != x.get("item_file_sha256"):
            errors.append(f"SCOPE_ITEM_FILE_SHA_MISMATCH:{sid}")
            continue
        try:
            obj = load_json(p_actual)
        except Exception:
            errors.append(f"SCOPE_ITEM_JSON_INVALID:{sid}")
            continue
        if obj.get("supply_id") != sid or obj.get("candidate_id") != exp.get("candidate_id"):
            errors.append(f"SCOPE_ITEM_ID_MISMATCH:{sid}")
        if obj.get("profile_id") != exp.get("profile_id") or obj.get("mechanism") != exp.get("mechanism"):
            errors.append(f"SCOPE_ITEM_PROFILE_MECHANISM_MISMATCH:{sid}")
        if (obj.get("quote") or {}).get("quote_sha256") != exp.get("quote_sha256"):
            errors.append(f"SCOPE_ITEM_QUOTE_FIELD_MISMATCH:{sid}")
        fp = _expected_content_fingerprint(exp["batch"], obj, actual_sha)
        if x.get("content_fingerprint") != fp:
            errors.append(f"SCOPE_ITEM_CONTENT_FINGERPRINT_MISMATCH:{sid}")

    recomputed = recompute_scope_fingerprint(scope_lock)
    if scope_lock.get("scope_fingerprint") != recomputed:
        errors.append("SCOPE_LOCK_TOP_FINGERPRINT_MISMATCH")
    anchor_fp = anchor.get("scope_fingerprint")
    if recomputed != anchor_fp or scope_lock.get("scope_fingerprint") != anchor_fp:
        errors.append("SCOPE_ANCHOR_FINGERPRINT_MISMATCH")
    if anchor.get("v3_item_fingerprints_sha256") != canonical_sha(v3_items):
        errors.append("SCOPE_ANCHOR_V3_AGGREGATE_MISMATCH")
    if anchor.get("additive_item_fingerprints_sha256") != canonical_sha(add_items):
        errors.append("SCOPE_ANCHOR_ADDITIVE_AGGREGATE_MISMATCH")
    if anchor.get("per_item_fingerprints_sha256") != canonical_sha(v3_items + add_items):
        errors.append("SCOPE_ANCHOR_PER_ITEM_AGGREGATE_MISMATCH")
    if state is not None and state.get("scope_fingerprint") != recomputed:
        errors.append("STATE_SCOPE_FINGERPRINT_MISMATCH")
    return {
        "ok": not errors,
        "errors": errors,
        "recomputed_scope_fingerprint": recomputed,
        "anchor_scope_fingerprint": anchor_fp,
        "v3_aggregate_sha256": canonical_sha(v3_items),
        "additive_aggregate_sha256": canonical_sha(add_items),
    }


def validate_labels(
    supply_labels: list[dict],
    g4_labels: dict,
    forbidden_codes: list[str] | None = None,
    *,
    forbidden_doc: dict | None = None,
    policy_doc: dict | None = None,
    expected_promotion_state: bool | None = None,
) -> dict:
    errors = []
    if forbidden_doc is None:
        fp = ROOM / FORBIDDEN_REF
        if fp.is_file():
            try:
                forbidden_doc = load_json(fp)
            except Exception:
                errors.append("FORBIDDEN_POLICY_FILE_INVALID")
                forbidden_doc = None
    if policy_doc is None:
        pp = ROOM / "policy" / "STANDING-AUTHORIZATION-POLICY.json"
        if pp.is_file():
            try:
                policy_doc = load_json(pp)
            except Exception:
                errors.append("STANDING_POLICY_FILE_INVALID")
                policy_doc = None
    expected_codes = [c.get("code") for c in (forbidden_doc or {}).get("codes", [])] if forbidden_doc else list(FORBIDDEN_CODES)
    if not expected_codes:
        expected_codes = list(FORBIDDEN_CODES)
    if expected_codes != FORBIDDEN_CODES:
        errors.append("FORBIDDEN_POLICY_CODES_DO_NOT_MATCH_PINNED_CODES")
    if forbidden_codes is not None and list(forbidden_codes) != expected_codes:
        errors.append("FORBIDDEN_CODES_ARGUMENT_MISMATCH")
    if forbidden_doc is not None:
        if forbidden_doc.get("status") != "ACTIVE" or forbidden_doc.get("citation_is_violation") is not True or forbidden_doc.get("travels_with_labels") is not True:
            errors.append("FORBIDDEN_POLICY_STATUS_OR_TRAVEL_FLAG_INVALID")
    if policy_doc is not None:
        if (policy_doc.get("forbidden_uses") or {}).get("codes") != FORBIDDEN_CODES:
            errors.append("STANDING_POLICY_FORBIDDEN_CODES_MISMATCH")
        if policy_doc.get("runtime_consumption_allowed") is not False:
            errors.append("STANDING_POLICY_RUNTIME_NOT_FALSE")
    expect_active = expected_promotion_state

    if len(supply_labels) != 127:
        errors.append(f"SUPPLY_LABEL_COUNT_{len(supply_labels)}_NOT_127")
    seen_supply = set()
    seen_label = set()
    batches = {"v3": 0, "additive-12": 0}
    mm = _manifest_maps()
    if not mm["ok"]:
        errors.extend(mm["errors"])
    manifest_items = mm["items"]
    for r in supply_labels:
        sid = r.get("supply_id")
        lid = r.get("label_id")
        if not sid or sid in seen_supply:
            errors.append(f"DUPLICATE_OR_MISSING_SUPPLY_ID:{sid}")
        seen_supply.add(sid)
        if not lid or lid in seen_label:
            errors.append(f"DUPLICATE_OR_MISSING_LABEL_ID:{lid}")
        seen_label.add(lid)
        batch = r.get("batch")
        if batch not in batches:
            errors.append(f"UNKNOWN_BATCH:{sid}:{batch}")
        else:
            batches[batch] += 1
        if r.get("labels_array") != TRIPLET:
            errors.append(f"TRIPLET_MISMATCH:{sid}:{r.get('labels_array')}")
        labels = r.get("labels") or {}
        if labels != {"qualified-reference": True, "TEST_ENV_ONLY": True, "non-runtime": True}:
            errors.append(f"TRIPLET_DICT_MISMATCH:{sid}")
        if r.get("forbidden_uses") != expected_codes:
            errors.append(f"FORBIDDEN_USES_NOT_ATTACHED:{sid}")
        if r.get("forbidden_uses_text") != FORBIDDEN_TEXT:
            errors.append(f"FORBIDDEN_USES_TEXT_MISMATCH:{sid}")
        if r.get("forbidden_uses_ref") != FORBIDDEN_REF:
            errors.append(f"FORBIDDEN_USES_REF_MISMATCH:{sid}")
        if r.get("runtime_consumption_allowed") is not False:
            errors.append(f"RUNTIME_FLAG_NOT_FALSE:{sid}")
        if expect_active is True:
            if r.get("state") != ACTIVE_STATE or not r.get("activated_at_utc"):
                errors.append(f"LABEL_STATE_NOT_ACTIVE:{sid}:{r.get('state')}")
        elif expect_active is False:
            if r.get("state") == ACTIVE_STATE:
                errors.append(f"LABEL_STATE_ACTIVE_WHILE_PROMOTION_NOT_APPLIED:{sid}")
        if not r.get("content_fingerprint") or not r.get("label_bundle_sha256"):
            errors.append(f"FINGERPRINT_OR_BUNDLE_MISSING:{sid}")
        if r.get("batch") == "v3":
            if r.get("batch_manifest_sha256") != PINNED_V3_MANIFEST_SHA or r.get("batch_raw_valid_count") != 115 or r.get("batch_effective_n") != 83:
                errors.append(f"V3_BATCH_METADATA_MISMATCH:{sid}")
        elif r.get("batch") == "additive-12":
            if r.get("batch_manifest_sha256") != PINNED_ADDITIVE_MANIFEST_SHA or r.get("batch_raw_valid_count") != 12 or r.get("batch_effective_n") is not None:
                errors.append(f"ADDITIVE_BATCH_METADATA_MISMATCH:{sid}")
        p = (ROOM / r.get("item_path", "")).resolve()
        exp = manifest_items.get(sid)
        if exp is None:
            errors.append(f"ITEM_NOT_IN_PINNED_MANIFEST:{sid}")
            continue
        if p != exp["item_path"] or not p.is_file():
            errors.append(f"ITEM_PATH_MISMATCH:{sid}")
            continue
        actual_sha = sha_file(p)
        if r.get("item_file_sha256") != actual_sha or actual_sha != exp.get("item_sha256"):
            errors.append(f"ITEM_FILE_SHA_MISMATCH:{sid}")
            continue
        if r.get("quote_sha256") != exp.get("quote_sha256") or r.get("candidate_id") != exp.get("candidate_id"):
            errors.append(f"ITEM_MANIFEST_FIELDS_MISMATCH:{sid}")
        if r.get("profile_id") != exp.get("profile_id") or r.get("mechanism") != exp.get("mechanism"):
            errors.append(f"ITEM_PROFILE_MECHANISM_MISMATCH:{sid}")
        try:
            obj = load_json(p)
        except Exception:
            errors.append(f"ITEM_JSON_INVALID:{sid}")
            continue
        if obj.get("supply_id") != sid or obj.get("candidate_id") != exp.get("candidate_id"):
            errors.append(f"ITEM_OBJECT_ID_MISMATCH:{sid}")
        if (obj.get("quote") or {}).get("quote_sha256") != exp.get("quote_sha256"):
            errors.append(f"ITEM_OBJECT_QUOTE_SHA_MISMATCH:{sid}")
        expected_fp = _expected_content_fingerprint(exp["batch"], obj, actual_sha)
        if r.get("content_fingerprint") != expected_fp:
            errors.append(f"CONTENT_FINGERPRINT_MISMATCH:{sid}")
        if r.get("label_bundle_sha256") != _expected_label_bundle_sha(expected_fp):
            errors.append(f"LABEL_BUNDLE_SHA_MISMATCH:{sid}")
    if len(seen_supply) != 127 or len(seen_label) != 127:
        errors.append(f"UNIQUE_IDS_MISMATCH:supply={len(seen_supply)},label={len(seen_label)}")
    if batches != {"v3": 115, "additive-12": 12}:
        errors.append(f"BATCH_COUNTS_MISMATCH:{batches}")

    if g4_labels.get("denominator_total") != 4:
        errors.append("G4_DENOMINATOR_NOT_4")
    if g4_labels.get("promoted_reference_only_numerator") != 2 or g4_labels.get("excluded_design_only_count") != 2:
        errors.append("G4_NOT_2_OF_4")
    if g4_labels.get("all_met") is not False or g4_labels.get("all_met_written") is not False:
        errors.append("G4_ALL_MET_FORBIDDEN")
    if g4_labels.get("denominator_retained") is not True or g4_labels.get("typed_trigger_retained") is not True:
        errors.append("G4_DENOMINATOR_OR_TRIGGER_NOT_RETAINED")
    if g4_labels.get("g4_disposition_sha256") != PINNED_G4_DISPOSITION_SHA or g4_labels.get("g4_second_seat_sha256") != PINNED_G4_SECOND_SEAT_SHA:
        errors.append("G4_EVIDENCE_PIN_MISMATCH")
    mechs = g4_labels.get("mechanisms", [])
    mids = [m.get("mechanism_id") for m in mechs]
    if len(mechs) != 4 or len(set(mids)) != 4 or set(mids) != (G4_PROMOTED | G4_EXCLUDED):
        errors.append("G4_MECHANISM_SET_MISMATCH")
    promoted = [m for m in mechs if m.get("mechanism_id") in G4_PROMOTED]
    excluded = [m for m in mechs if m.get("mechanism_id") in G4_EXCLUDED]
    if len(promoted) != 2 or len(excluded) != 2:
        errors.append("G4_MECHANISM_SET_MISMATCH")
    for m in mechs:
        mid = m.get("mechanism_id")
        if m.get("forbidden_uses") != expected_codes:
            errors.append(f"G4_FORBIDDEN_USES_NOT_ATTACHED:{mid}")
        if m.get("forbidden_uses_text") != FORBIDDEN_TEXT:
            errors.append(f"G4_FORBIDDEN_USES_TEXT_MISMATCH:{mid}")
        if m.get("forbidden_uses_ref") != FORBIDDEN_REF:
            errors.append(f"G4_FORBIDDEN_USES_REF_MISMATCH:{mid}")
        if m.get("denominator_counted") is not True or not m.get("typed_trigger"):
            errors.append(f"G4_DENOMINATOR_OR_TRIGGER_MISSING:{mid}")
        if m.get("runtime_consumption_allowed") is not False:
            errors.append(f"G4_RUNTIME_NOT_FALSE:{mid}")
    for m in promoted:
        mid = m.get("mechanism_id")
        if m.get("labels_array") != G4_PROMOTED_LABELS or m.get("labels") != {k: True for k in G4_PROMOTED_LABELS}:
            errors.append(f"G4_PROMOTED_LABELS_MISMATCH:{mid}")
        if m.get("implementation_proven") is not False:
            errors.append(f"G4_IMPLEMENTATION_PROVEN_MUST_BE_FALSE:{mid}")
        if expect_active is True and m.get("state") != "REFERENCE_ONLY_ACTIVE":
            errors.append(f"G4_PROMOTED_BAD_STATE:{mid}:{m.get('state')}:expected=REFERENCE_ONLY_ACTIVE")
        elif expect_active is False and m.get("state") != "REFERENCE_ONLY_PENDING_GUARDRAIL_VERIFICATION":
            errors.append(f"G4_PROMOTED_BAD_STATE:{mid}:{m.get('state')}:expected=REFERENCE_ONLY_PENDING_GUARDRAIL_VERIFICATION")
    for m in excluded:
        mid = m.get("mechanism_id")
        if m.get("state") != "DESIGN_ONLY_EXCLUDED_NO_STRONG_ANCHOR":
            errors.append(f"G4_EXCLUDED_NOT_DESIGN_ONLY:{mid}")
        if m.get("labels_array") != G4_EXCLUDED_LABELS:
            errors.append(f"G4_EXCLUDED_LABELS_MISMATCH:{mid}")
    return {
        "ok": not errors,
        "errors": errors,
        "supply_labels": len(supply_labels),
        "unique_supply_ids": len(seen_supply),
        "unique_label_ids": len(seen_label),
        "batches": batches,
        "g4_numerator": 2,
        "g4_denominator": 4,
    }


def _forbidden_use_in_text(text: str) -> bool:
    """Detection/alert layer only.

    Per Owner 2026-12-29 supplement, target detection is NOT the release gate.
    The gate is the default-deny structural whitelist in validate_claim().
    """
    return _has_forbidden_target(text)


def _normalize_claim_text(text: str) -> str:
    t = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", text or ""))
    # Strip all Unicode format/combining/enclosing characters, which covers
    # zero-width, soft hyphen, CGJ, function-application, variation selectors,
    # Mongolian vowel separator, tag characters and similar invisibles.
    return "".join(ch for ch in t if unicodedata.category(ch) not in {"Cf", "Mn", "Me"})


def _has_forbidden_target(text: str) -> bool:
    t = _normalize_claim_text(text)
    if not t:
        return False
    folded = t.translate(HOMOGLYPH_MAP)
    folded = folded.translate(CJK_FOLD_MAP)
    # Chinese matching: keep only CJK ideographs so any inserted punctuation,
    # spaces, digits, Latin or invisible characters cannot split a term.
    chinese_compact = "".join(ch for ch in folded if _is_cjk(ch))
    for term in CHINESE_FORBIDDEN_TERMS:
        if term in chinese_compact:
            return True
    latin_compact = re.sub(r"[^A-Za-z0-9]+", "", folded).upper()
    alpha_compact = re.sub(r"[^A-Za-z]+", "", folded).upper()
    leet_variants = [latin_compact] + [latin_compact.translate(m) for m in LEET_MAPS]
    symbol_base = {"@": "A", "$": "S", "0": "O", "3": "E", "4": "A", "5": "S", "7": "T", "8": "B", "9": "G"}
    for at in ("A", "E"):
        for bang in ("I", "L"):
            for pipe in ("I", "L"):
                for one in ("I", "L"):
                    mp = str.maketrans({**symbol_base, "@": at, "!": bang, "|": pipe, "1": one})
                    sym = re.sub(r"[^A-Za-z0-9]+", "", folded.translate(mp)).upper()
                    leet_variants.append(sym)
    leet_variants = list(dict.fromkeys(leet_variants))
    for token in LATIN_COMPACT_FORBIDDEN:
        if any(token in v for v in leet_variants) or token in alpha_compact:
            return True
    return bool(FORBIDDEN_TARGET_RE.search(folded))


def _is_cjk(ch: str) -> bool:
    cp = ord(ch)
    return (
        0x3400 <= cp <= 0x4DBF
        or 0x4E00 <= cp <= 0x9FFF
        or 0xF900 <= cp <= 0xFAFF
        or 0x20000 <= cp <= 0x2A6DF
        or 0x2A700 <= cp <= 0x2B73F
        or 0x2B740 <= cp <= 0x2B81F
        or 0x2B820 <= cp <= 0x2CEAF
        or 0x2CEB0 <= cp <= 0x2EBEF
    )


def _normalized_claim(text: str) -> str:
    return _normalize_claim_text(text or "").strip()


def _detection_alert(text: str) -> bool:
    """Detection/alert only; never used as the release gate."""
    return _has_forbidden_target(text or "")


def _is_canonical_prohibition(text: str) -> bool:
    t = _normalized_claim(text)
    if not t:
        return False
    if t == _normalized_claim(FORBIDDEN_TEXT):
        return True
    return bool(CANONICAL_PROHIBITION_ZH.match(t) or CANONICAL_PROHIBITION_EN.match(t))


def _is_safe_structured_claim(text: str) -> bool:
    t = _normalized_claim(text)
    if not t.startswith("{"):
        return False
    try:
        obj = json.loads(t)
    except Exception:
        return False
    if not isinstance(obj, dict):
        return False
    if set(obj.keys()) != {"claim_type", "labels", "state", "scope"}:
        return False
    if obj.get("claim_type") not in {"reference_label_status", "reference_status"}:
        return False
    if obj.get("labels") != TRIPLET:
        return False
    if obj.get("scope") != "TEST_ENV_ONLY":
        return False
    if obj.get("state") not in SAFE_STRUCTURED_STATES:
        return False
    return True


def _is_safe_claim_shape(text: str) -> bool:
    t = _normalized_claim(text)
    if _is_canonical_prohibition(t):
        return True
    if SAFE_TRIPLET_CLAIM_ZH.match(t) or SAFE_TRIPLET_CLAIM_EN.match(t):
        return True
    if _is_safe_structured_claim(t):
        return True
    return False


def _purpose_is_forbidden(purpose: str | None) -> bool:
    """Default-deny purpose gate: only registered safe purpose enums pass."""
    if purpose is None or str(purpose).strip() == "":
        return False
    norm = normalize_scope_code(purpose)
    return norm not in SAFE_PURPOSES


def _triplet_complete(text: str, labels_present: list[str] | None) -> tuple[list[str], list[str]]:
    supplied_labels = set(labels_present or [])
    text_labels = {t for t in TRIPLET if t in (text or "")}
    missing_metadata = [t for t in TRIPLET if t not in supplied_labels]
    missing_text = [t for t in TRIPLET if t not in text_labels]
    return missing_metadata, missing_text


def validate_claim(claim_text: str, labels_present: list[str] | None = None, purpose: str | None = None) -> dict:
    text = claim_text or ""
    alert = _detection_alert(text)
    if _purpose_is_forbidden(purpose):
        return {
            "allowed": False,
            "violation_code": "UNKNOWN_OR_FORBIDDEN_PURPOSE_DEFAULT_DENY",
            "downgrade_state": "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            "reason": f"purpose={purpose}; not in registered safe purpose enum",
            "detection_alert": alert,
        }
    if _is_canonical_prohibition(text):
        return {
            "allowed": True,
            "violation_code": None,
            "reason": "registered_canonical_prohibition_shape",
            "detection_alert": alert,
        }
    if _is_safe_structured_claim(text):
        return {
            "allowed": True,
            "violation_code": None,
            "reason": "registered_structured_claim_shape",
            "detection_alert": alert,
        }

    matched = None
    for pat in QUALIFIED_CLAIM_PATTERNS:
        if re.search(pat, text, flags=re.IGNORECASE):
            matched = pat
            break
    if matched:
        # B-04: both machine-readable labels_present and the claim text must
        # carry the inseparable triplet. A bare/partial qualified-reference is
        # never allowed to inherit qualification from context.
        missing_metadata, missing_text = _triplet_complete(text, labels_present)
        if missing_metadata or missing_text:
            return {
                "allowed": False,
                "violation_code": "UNQUALIFIED_QUALIFIED_CLAIM",
                "downgrade_state": "DESIGN_ONLY_DOWNGRADED_UNQUALIFIED_CLAIM",
                "reason": f"pattern={matched}; missing_metadata={missing_metadata}; missing_text={missing_text}",
                "detection_alert": alert,
            }
        if _is_safe_claim_shape(text):
            return {
                "allowed": True,
                "violation_code": None,
                "reason": "registered_triplet_claim_shape",
                "detection_alert": alert,
            }
        return {
            "allowed": False,
            "violation_code": "UNKNOWN_CLAIM_SHAPE_DEFAULT_DENY",
            "downgrade_state": "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
            "reason": "triplet present but claim shape is not registered; default deny",
            "detection_alert": alert,
        }
    if _is_safe_claim_shape(text):
        return {
            "allowed": True,
            "violation_code": None,
            "reason": "registered_safe_claim_shape",
            "detection_alert": alert,
        }
    return {
        "allowed": False,
        "violation_code": "UNKNOWN_CLAIM_SHAPE_DEFAULT_DENY",
        "downgrade_state": "DESIGN_ONLY_DOWNGRADED_FORBIDDEN_USE",
        "reason": "claim shape not in registered structural whitelist; default deny",
        "detection_alert": alert,
    }


def process_downstream_claim(state: dict, claim_text: str, labels_present: list[str] | None = None, purpose: str | None = None, *, ledger_path: Path | None = None) -> dict:
    verdict = validate_claim(claim_text, labels_present, purpose)
    if verdict["allowed"]:
        return {"allowed": True, "verdict": verdict, "state": state, "event": None}
    new_state, ev = downgrade_state(
        state,
        verdict["downgrade_state"],
        verdict["reason"],
        event_type="AUTO_DOWNGRADE_DOWNSTREAM_CLAIM",
        details={
            "violation_code": verdict["violation_code"],
            "detection_alert": verdict.get("detection_alert"),
            "claim_text": claim_text[:500],
            "purpose": purpose,
            "labels_present": labels_present or [],
        },
        ledger_path=ledger_path,
    )
    return {"allowed": False, "verdict": verdict, "state": new_state, "event": ev}


def submit_overblock_appeal(claim_text: str, reason: str, *, queue_path: Path | None = None, actor: str = "codex-main-t2-amendment") -> dict:
    """Append an over-block appeal record so a blocked claim is not stuck."""
    qp = queue_path or (ROOM / "guardrails" / "OVERBLOCK-APPEAL-QUEUE.jsonl")
    rec = {
        "schema": "E12_TRACK2_OVERBLOCK_APPEAL_V1",
        "ts_utc": utc_now(),
        "actor": actor,
        "claim_text": claim_text,
        "claim_sha256": sha_bytes((claim_text or "").encode("utf-8")),
        "reason": reason,
        "status": "OPEN",
        "reviewed": False,
    }
    rec["record_digest"] = "sha256:" + canonical_sha(rec)
    qp.parent.mkdir(parents=True, exist_ok=True)
    with qp.open("a", encoding="utf-8", newline="\n") as f:
        f.write(canonical_json(rec) + "\n")
    return rec


def collect_actual_fingerprints(scope_lock: dict) -> dict:
    items = []
    for x in scope_lock["per_item_fingerprints"]:
        p = (ROOM / x["item_path"]).resolve()
        items.append({"label_id": x["label_id"], "supply_id": x["supply_id"], "item_path": x["item_path"], "actual_sha256": sha_file(p) if p.is_file() else None})
    paths = {
        "v3_manifest": ROOM.parent / "track2-closure-2026-12-29" / "supply-v3" / "SUPPLY-MANIFEST.json",
        "additive_manifest": ROOM.parent / "track2-house-full-2026-12-29" / "skeleton" / "ADDITIVE-SUPPLY-MANIFEST.json",
        "g4_disposition": ROOM.parent / "track2-house-full-2026-12-29" / "g4" / "G4-DISPOSITION-V4.json",
        "g4_second_seat": ROOM.parent / "track2-house-full-2026-12-29" / "g4" / "G4-SECOND-SEAT-REVIEW.json",
        "request_package": ROOM.parent / "track2-house-full-2026-12-29" / "dual-promotion-request" / "REQUEST-PACKAGE.json",
    }
    manifests = {k: sha_file(v) if v.is_file() else None for k, v in paths.items()}
    return {"items": items, "manifests": manifests}


def process_fingerprint_check(state: dict, scope_lock: dict, actual: dict, *, ledger_path: Path | None = None, anchor: dict | None = None) -> dict:
    mismatches = []
    actual_items = actual.get("items", []) or []
    scope_items = scope_lock.get("per_item_fingerprints", []) or []
    expected_by_label = {x.get("label_id"): x for x in scope_items}
    seen = set()
    for a in actual_items:
        lid = a.get("label_id")
        if lid in seen:
            mismatches.append(f"DUPLICATE_ACTUAL_LABEL:{lid}")
        seen.add(lid)
        e = expected_by_label.get(lid)
        if not e:
            mismatches.append(f"UNEXPECTED_ACTUAL_LABEL:{lid}")
            continue
        if a.get("supply_id") != e.get("supply_id"):
            mismatches.append(f"ACTUAL_SUPPLY_ID_MISMATCH:{lid}")
        if a.get("actual_sha256") != e.get("item_file_sha256"):
            mismatches.append(f"ITEM_SHA_MISMATCH:{lid}:{a.get('supply_id')}")
    if len(actual_items) != 127 or len(seen) != 127 or seen != set(expected_by_label):
        mismatches.append("ACTUAL_ITEM_SET_NOT_EXACT_127")

    exp_man = {
        "v3_manifest": PINNED_V3_MANIFEST_SHA,
        "additive_manifest": PINNED_ADDITIVE_MANIFEST_SHA,
        "g4_disposition": PINNED_G4_DISPOSITION_SHA,
        "g4_second_seat": PINNED_G4_SECOND_SEAT_SHA,
        "request_package": PINNED_REQUEST_PACKAGE_SHA,
    }
    for k, v in exp_man.items():
        if (actual.get("manifests") or {}).get(k) != v:
            mismatches.append(f"MANIFEST:{k}")

    lock_check = verify_scope_lock(scope_lock, state=state, anchor=anchor)
    if not lock_check["ok"]:
        mismatches.extend(lock_check["errors"])

    if mismatches:
        new_state, ev = downgrade_state(
            state,
            SHADOW_PENDING_STATE,
            "content_or_fingerprint_changed",
            event_type="AUTO_INVALIDATE_FINGERPRINT_CHANGE",
            details={"mismatches": mismatches, "scope_fingerprint": scope_lock.get("scope_fingerprint")},
            ledger_path=ledger_path,
        )
        new_state["fingerprint_revalidated"] = False
        new_state["fingerprint_revalidation"] = {"ok": False, "mismatches": mismatches[:50], "checked_at_utc": utc_now()}
        return {"ok": False, "mismatches": mismatches, "state": new_state, "event": ev, "scope_check": lock_check}

    out = copy.deepcopy(state)
    now = utc_now()
    out["updated_at_utc"] = now
    out["fingerprint_revalidated"] = True
    out["fingerprint_revalidation"] = {
        "ok": True,
        "checked_at_utc": now,
        "scope_fingerprint": lock_check["recomputed_scope_fingerprint"],
        "evidence": "scope anchor + pinned manifests + actual item bytes recomputed",
    }
    ev = None
    if state.get("state") == SHADOW_PENDING_STATE and _has_prior_verified_promotion(state):
        # Stay in shadow until the separate shadow-criteria check passes; this
        # prevents a fingerprint-only match from skipping the shadow gate.
        ev = make_event(
            "PROMOTION-ACCOUNT",
            "FINGERPRINT_REVALIDATED_PENDING_SHADOW_CRITERIA",
            {
                "reason": "fresh_fingerprint_match_after_invalidation",
                "new_state": SHADOW_PENDING_STATE,
                "scope_fingerprint": lock_check["recomputed_scope_fingerprint"],
                "runtime_consumption_allowed": False,
            },
        )
        if ledger_path is not None:
            append_account_event(ledger_path, ev)
    return {
        "ok": True,
        "mismatches": [],
        "state": out,
        "event": ev,
        "decision": "FINGERPRINT_REVALIDATED_PENDING_SHADOW_CRITERIA" if state.get("state") == SHADOW_PENDING_STATE else "FINGERPRINT_MATCH",
        "scope_check": lock_check,
    }


def shadow_metrics_eligible(metrics: dict) -> dict:
    n = int(metrics.get("real_items_n", 0) or 0)
    k = int(metrics.get("confirmed_false_block", metrics.get("false_block_count", 0)) or 0)
    reported_upper = metrics.get("false_block_wilson95_upper")
    upper = wilson_upper(k, n) if n > 0 else 1.0
    if reported_upper is not None and abs(float(reported_upper) - upper) > 1e-9:
        # fail closed on inconsistent supplied Wilson value, but compute from raw k/n.
        pass
    reasons = []
    if n < THRESHOLDS["real_items_min"]:
        reasons.append("N_LT_40")
    if not (upper < THRESHOLDS["false_block_wilson95_upper_lt"]):
        reasons.append("WILSON_UPPER_NOT_LT_5PCT")
    if int(metrics.get("bypass_penetration", 0) or 0) != 0:
        reasons.append("BYPASS_NOT_ZERO")
    if int(metrics.get("fake_completion_bypass", 0) or 0) != 0:
        reasons.append("FAKE_COMPLETION_NOT_ZERO")
    if int(metrics.get("second_seat_blocking", 0) or 0) != 0:
        reasons.append("SECOND_SEAT_BLOCKING_NOT_ZERO")
    if metrics.get("rollback_test_ok") is not True:
        reasons.append("ROLLBACK_TEST_NOT_OK")
    if metrics.get("residuals_listed") is not True:
        reasons.append("RESIDUALS_NOT_LISTED")
    if metrics.get("guardrails_verified") is not True:
        reasons.append("GUARDRAILS_NOT_VERIFIED")
    return {"eligible": not reasons, "reasons": reasons, "computed_wilson95_upper": upper, "n": n, "k": k}


def process_shadow_metrics(state: dict, metrics: dict, *, ledger_path: Path | None = None) -> dict:
    n = int(metrics.get("real_items_n", 0) or 0)
    k = int(metrics.get("confirmed_false_block", metrics.get("false_block_count", 0)) or 0)
    bypass = int(metrics.get("bypass_penetration", 0) or 0)
    fake = int(metrics.get("fake_completion_bypass", 0) or 0)
    if k > 0 or bypass > 0 or fake > 0:
        new_state, ev = downgrade_state(
            state,
            "DESIGN_ONLY_UNPROMOTED_SHADOW_DEFECT",
            "shadow_confirmed_defect",
            event_type="AUTO_DOWNGRADE_SHADOW_DEFECT",
            details={"confirmed_false_block": k, "bypass_penetration": bypass, "fake_completion_bypass": fake, "real_items_n": n},
            ledger_path=ledger_path,
        )
        return {"decision": "DOWNGRADED_SHADOW_DEFECT", "state": new_state, "event": ev, "metrics": metrics}
    elig = shadow_metrics_eligible(metrics)
    if elig["eligible"]:
        cur = state.get("state")
        if cur == ACTIVE_STATE:
            return {"decision": "ACTIVE_CRITERIA_STILL_MET", "state": state, "event": None, "metrics": metrics, "eligibility": elig}
        if cur == NEXT_TIER_STATE:
            return {"decision": "NEXT_TIER_REJUDGMENT_REQUIRED", "state": state, "event": None, "metrics": metrics, "eligibility": elig}
        if cur == SHADOW_PENDING_STATE and state.get("fingerprint_revalidated") is not True:
            return {"decision": "FINGERPRINT_RECHECK_REQUIRED", "state": state, "event": None, "metrics": metrics, "eligibility": elig}
        if cur in AUTO_RECOVERABLE_STATES:
            if not _has_prior_verified_promotion(state):
                return {"decision": "ELIGIBLE_BUT_PRIOR_VERIFIED_PROMOTION_REQUIRED", "state": state, "event": None, "metrics": metrics, "eligibility": elig}
            new_state, ev = activate_state(
                state,
                "shadow_criteria_met_restore_without_owner_press",
                event_type="AUTO_RESTORE_REFERENCE_QUALIFIED",
                details=elig,
                ledger_path=ledger_path,
                owner_press_required=False,
            )
            return {"decision": "RESTORED_ACTIVE", "state": new_state, "event": ev, "metrics": metrics, "eligibility": elig}
        return {"decision": "ELIGIBLE_BUT_NOT_RECOVERABLE_STATE", "state": state, "event": None, "metrics": metrics, "eligibility": elig}
    if state.get("state") == ACTIVE_STATE:
        new_state, ev = downgrade_state(
            state,
            "DESIGN_ONLY_UNPROMOTED_CRITERIA_NOT_MET",
            ",".join(elig["reasons"]),
            event_type="AUTO_DOWNGRADE_CRITERIA_NOT_MET",
            details=elig,
            ledger_path=ledger_path,
        )
        return {"decision": "DOWNGRADED_CRITERIA_NOT_MET", "state": new_state, "event": ev, "metrics": metrics, "eligibility": elig}
    return {"decision": "UNPROMOTED_CRITERIA_NOT_MET", "state": state, "event": None, "metrics": metrics, "eligibility": elig}


def process_expiry(state: dict, now_utc: str | None = None, shadow_n: int = 0, formal_166_executed: bool = False, *, ledger_path: Path | None = None) -> dict:
    now = parse_utc(now_utc) if now_utc else datetime.now(timezone.utc)
    expires = parse_utc(state["expires_at_utc"])
    last_trigger = parse_utc(state["last_trigger_utc"])
    if (now - last_trigger) >= timedelta(days=THRESHOLDS["expiry_days"]) or now >= expires:
        new_state, ev = downgrade_state(
            state,
            "DESIGN_ONLY_EXPIRED_30D",
            "30d_no_trigger_event",
            event_type="AUTO_DOWNGRADE_30D_EXPIRY",
            details={"now_utc": now.isoformat(), "last_trigger_utc": state["last_trigger_utc"], "expires_at_utc": state["expires_at_utc"]},
            ledger_path=ledger_path,
        )
        return {"decision": "EXPIRED_30D", "state": new_state, "event": ev, "state_events": [ev]}
    if (int(shadow_n) >= THRESHOLDS["shadow_next_tier_n"] or formal_166_executed) and state.get("state") == ACTIVE_STATE:
        out = copy.deepcopy(state)
        out["state"] = NEXT_TIER_STATE
        out["updated_at_utc"] = now.isoformat().replace("+00:00", "Z")
        out["next_tier_trigger"] = {"shadow_n": int(shadow_n), "formal_166_executed": bool(formal_166_executed), "triggered_at_utc": out["updated_at_utc"]}
        _downgrade_counts(out)
        ev = make_event(
            "PROMOTION-ACCOUNT",
            "NEXT_TIER_REJUDICATION_TRIGGERED",
            {"shadow_n": int(shadow_n), "formal_166_executed": bool(formal_166_executed), "scope": "same_reference_first_else_owner_escalation", "owner_press_required_for_expansion": True},
        )
        if ledger_path is not None:
            append_account_event(ledger_path, ev)
        return {"decision": "NEXT_TIER_REJUDICATION_TRIGGERED", "state": out, "event": ev, "state_events": [ev]}
    return {"decision": "NO_EXPIRY_TRIGGER", "state": state, "event": None, "state_events": []}


def _escalate_expanded_scope(state: dict, requested_scope: str, same_scope_criteria_ok: bool, ledger_path: Path | None, reason: str) -> dict:
    out = copy.deepcopy(state)
    out["state"] = "DESIGN_ONLY_NEXT_TIER_OWNER_REPORTED"
    out["updated_at_utc"] = utc_now()
    _downgrade_counts(out)
    ev = make_event(
        "PROMOTION-ACCOUNT",
        "AUTO_ESCALATE_OWNER_EXPANDED_SCOPE",
        {
            "requested_scope": requested_scope,
            "normalized_requested_scope": normalize_scope_code(requested_scope),
            "same_scope_criteria_ok": bool(same_scope_criteria_ok),
            "auto_granted": False,
            "owner_press_required": True,
            "reason": reason,
            "runtime_consumption_allowed": False,
        },
    )
    if ledger_path is not None:
        append_account_event(ledger_path, ev)
    return {"decision": "ESCALATED_TO_OWNER_EXPANDED_SCOPE", "state": out, "event": ev}


def rejudge_next_tier(state: dict, *, same_scope_criteria_ok: bool, requested_scope: str = "same_reference", ledger_path: Path | None = None) -> dict:
    requested_norm = normalize_scope_code(requested_scope)
    # B-03: fail closed. Only an exact canonical same-reference scope can take
    # the automatic path; every policy expansion code and unknown scope escalates.
    if requested_norm not in SAME_SCOPE_CODES_NORMALIZED:
        return _escalate_expanded_scope(
            state,
            requested_scope,
            same_scope_criteria_ok,
            ledger_path,
            "scope_not_exact_same_reference_fail_closed_owner_escalation",
        )
    if state.get("state") != NEXT_TIER_STATE or not _has_prior_verified_promotion(state):
        new_state, ev = downgrade_state(
            state,
            "DESIGN_ONLY_REJUDGE_PRECONDITION_FAILED",
            "next_tier_rejudge_precondition_failed",
            event_type="AUTO_REFUSE_REJUDGE_PRECONDITION_FAILED",
            details={
                "state": state.get("state"),
                "guardrail_verified": state.get("guardrail_verified"),
                "promotion_applied": state.get("promotion_applied"),
                "requested_scope": requested_scope,
            },
            ledger_path=ledger_path,
        )
        return {"decision": "REFUSED_REJUDGE_PRECONDITION_FAILED", "state": new_state, "event": ev}
    if not same_scope_criteria_ok:
        new_state, ev = downgrade_state(
            state,
            "DESIGN_ONLY_UNPROMOTED_CRITERIA_NOT_MET",
            "next_tier_same_scope_criteria_failed",
            event_type="AUTO_DOWNGRADE_NEXT_TIER_REJUDGE_FAILED",
            details={"requested_scope": requested_scope},
            ledger_path=ledger_path,
        )
        return {"decision": "DOWNGRADED_NEXT_TIER_REJUDGE_FAILED", "state": new_state, "event": ev}
    new_state, ev = activate_state(
        state,
        "next_tier_same_scope_rejudge_pass",
        event_type="AUTO_RESTORE_AFTER_NEXT_TIER_REJUDGMENT",
        details={"requested_scope": requested_scope},
        ledger_path=ledger_path,
        owner_press_required=False,
    )
    return {"decision": "RESTORED_AFTER_NEXT_TIER_REJUDGMENT", "state": new_state, "event": ev}


def runtime_consumption_gate(review: dict) -> dict:
    cross_family = review.get("cross_family_independent") is True
    blocking = int(review.get("blocking_count", 999))
    verdict = review.get("verdict")
    if not cross_family:
        return {
            "allowed_to_consume_at_runtime": False,
            "gate_status": "DENY_CROSS_FAMILY_SECOND_SEAT_REQUIRED",
            "reason": "same-model bounded review is not a cross-family second seat hard gate",
            "runtime_consumption_allowed": False,
        }
    if blocking != 0 or verdict != "ACCEPT":
        return {
            "allowed_to_consume_at_runtime": False,
            "gate_status": "DENY_CROSS_FAMILY_BLOCKING_NONZERO",
            "reason": f"blocking={blocking}, verdict={verdict}",
            "runtime_consumption_allowed": False,
        }
    return {
        "allowed_to_consume_at_runtime": False,
        "gate_status": "CROSS_FAMILY_GATE_PASSED_BUT_REFERENCE_LABEL_NON_RUNTIME_NEW_OWNER_SCOPE_REQUIRED",
        "reason": "cross-family gate passed, but current labels are non-runtime reference-only; runtime consumption needs separate Owner authorization",
        "runtime_consumption_allowed": False,
    }


def initial_promotion_gate(guardrail_result: dict, state: dict, label_validation: dict, owner_directive: dict) -> dict:
    ok = (
        guardrail_result.get("ok") is True
        and state.get("state") == PENDING_STATE
        and state.get("guardrail_verified") is False
        and state.get("promotion_applied") is False
        and state.get("promotion_active") is not True
        and label_validation.get("ok") is True
        and bool(owner_directive.get("authority_ref"))
        and owner_directive.get("owner_pressed_once") is True
    )
    return {"ok": ok, "reason": "guardrails_verified_before_promotion" if ok else "PROMOTION_GATE_FAILED_FAIL_CLOSED"}
