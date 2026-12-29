def route_status(profile_id):
    if profile_id in {"P-B01","P-B02","P-B03","P-B04","P-B05","P-B06","P-B08","P-S12"}:
        return ("VERIFIED", True)
    if profile_id in {"P-B07","P-D09","P-D10","P-D11"}:
        return ("TYPED_DEFERRAL", False)
    return ("UNKNOWN", False)
