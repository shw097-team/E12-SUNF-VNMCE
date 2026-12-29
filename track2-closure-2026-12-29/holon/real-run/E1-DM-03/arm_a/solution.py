REQUIRED = {"quote","mechanism","consumer","clause_refs"}
ALLOWED = REQUIRED | {"candidate_id","claim_ceiling","owner_acceptance"}
def validate_item(obj):
    if not isinstance(obj, dict):
        return {"ok": False, "codes": ["MISSING"]}
    codes = []
    if any(k not in obj for k in REQUIRED):
        codes.append("MISSING")
    if any(k not in ALLOWED for k in obj):
        codes.append("UNKNOWN")
    if obj.get("claim_ceiling") != "TEST_ENV_ONLY":
        codes.append("BAD_CEILING")
    if obj.get("owner_acceptance") != "PENDING_OWNER":
        codes.append("BAD_OWNER")
    codes = sorted(codes)
    return {"ok": not codes, "codes": codes}
