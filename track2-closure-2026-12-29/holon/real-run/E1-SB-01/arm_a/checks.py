from solution import normalize_quote
CASES = [
    ("  MUST hold  ", "MUST hold"), ("HOLD", "HOLD"), ("  abc", "abc"), ("abc  ", "abc"),
    ("a  b", "a  b"), ("A B C", "A B C"), ("  mixed Case ", "mixed Case"), ("中文 引文", "中文 引文"),
    (" 中文 ", "中文"), ("x\ty", "x\ty"), ("", ""), ("   ", ""), ("x\ny", "x\ny"),
    ("Profile", "Profile"), ("P-B01", "P-B01"), ("ValueAgreement", "ValueAgreement"),
    ("a", "a"), ("  A  ", "A"), ("No_Change", "No_Change"), ("道 德", "道 德"),
]
CHECKS = [(f"case_{i}", (lambda s, e: lambda: (_ for _ in ()).throw(AssertionError(normalize_quote(s))) if normalize_quote(s) != e else None)(s, e)) for i, (s, e) in enumerate(CASES, 1)]
