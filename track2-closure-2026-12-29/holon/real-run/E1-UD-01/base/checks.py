from solution import find_line
CASES = [
    (["alpha","beta","gamma"],"beta",2), (["alpha","Beta"],"beta",0), (["MUST","must"],"must",2),
    (["a","b"],"z",0), (["中文","引文"],"引文",2), (["x y","x"],"x y",1), (["same"],"same",1),
    (["one","two","three"],"one",1), (["one","two","three"],"three",3), (["**MUST**"],"MUST",1),
    (["","abc"],"abc",2), (["abc",""],"abc",1), (["A","a"],"A",1), (["A","a"],"a",2),
    (["line1","line2"],"line1",1), (["foo","FOO"],"FOO",2), (["z"],"Z",0), (["p","q"],"q",2),
    (["x"],"x",1), (["no"],"yes",0),
]
CHECKS = [(f"case_{i}", (lambda l,n,e: lambda: None if find_line(l,n)==e else (_ for _ in ()).throw(AssertionError(find_line(l,n))))(l,n,e)) for i,(l,n,e) in enumerate(CASES,1)]
