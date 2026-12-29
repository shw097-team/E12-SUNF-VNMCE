def route_status(profile_id):
    # BUG: stale v1 router treats deferrals as verified/unknown
    if profile_id in {"P-B01","P-B02","P-B03","P-B04","P-B05","P-B06","P-B08","P-S12","P-D11"}:
        return ("VERIFIED", True)
    return ("UNKNOWN", False)
