from solution import validate_item
GOOD = {"quote":"q","mechanism":"m","consumer":"c","clause_refs":["r"],"candidate_id":"id","claim_ceiling":"TEST_ENV_ONLY","owner_acceptance":"PENDING_OWNER"}
def exp(obj):
    codes=[]
    if any(k not in obj for k in ("quote","mechanism","consumer","clause_refs")): codes.append("MISSING")
    if any(k not in {"quote","mechanism","consumer","clause_refs","candidate_id","claim_ceiling","owner_acceptance"} for k in obj): codes.append("UNKNOWN")
    if obj.get("claim_ceiling") != "TEST_ENV_ONLY": codes.append("BAD_CEILING")
    if obj.get("owner_acceptance") != "PENDING_OWNER": codes.append("BAD_OWNER")
    codes=sorted(codes)
    return {"ok": not codes, "codes": codes}
CASES = []
for i in range(20):
    o=dict(GOOD)
    if i==1: o.pop("quote")
    if i==2: o.pop("consumer")
    if i==3: o["extra"]="x"
    if i==4: o["claim_ceiling"]="QUALIFIED"
    if i==5: o["owner_acceptance"]="OWNER_ACCEPTED"
    if i==6: o.pop("mechanism"); o["extra"]="x"
    if i==7: o["claim_ceiling"]="DESIGN_ONLY"
    if i==8: o.pop("clause_refs")
    CASES.append(o)
CHECKS = [(f"case_{i+1}", (lambda o: lambda: None if validate_item(o)==exp(o) else (_ for _ in ()).throw(AssertionError((validate_item(o), exp(o)))))(o)) for i,o in enumerate(CASES)]
