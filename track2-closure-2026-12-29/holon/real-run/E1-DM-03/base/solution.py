REQUIRED = {"quote","mechanism","consumer","clause_refs"}
ALLOWED = REQUIRED | {"candidate_id","claim_ceiling","owner_acceptance"}
def validate_item(obj):
    # BUG: ignores unknown keys and ceiling/owner values
    missing = [k for k in REQUIRED if k not in obj]
    return {"ok": not missing, "codes": ["MISSING"] if missing else []}
