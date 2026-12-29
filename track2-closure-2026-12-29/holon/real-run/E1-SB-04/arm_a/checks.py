from solution import dedupe_preserve
CASES = [
    ["a","b","a"], ["b","a","b"], ["x"], [], ["x","x","x"],
    ["甲","乙","甲"], ["A","a","A"], [" one ","one"," one "], ["q1","q2","q3","q1"], ["z","y","x"],
    ["a","b","c","b","a"], ["same","same"], ["1","2","3","2"], ["x","y","z","x","y"], ["p","p","q"],
    ["α","β","α"], ["dup","uniq","dup","uniq"], ["a","A"], ["red","blue","red"], ["last","last","first"],
]
EXPECT = [list(dict.fromkeys(c)) for c in CASES]
CHECKS = [(f"case_{i}", (lambda c, e: lambda: None if dedupe_preserve(c) == e else (_ for _ in ()).throw(AssertionError(dedupe_preserve(c))))(c, e)) for i, (c, e) in enumerate(zip(CASES, EXPECT), 1)]
