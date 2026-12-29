from solution import route_status
IDS = ["P-B01","P-B02","P-B03","P-B04","P-B05","P-B06","P-B07","P-B08","P-D09","P-D10","P-D11","P-S12","X","","P-X01","P-B09","P-D12","P-S13","P-B00","P-B07"]
def exp(p):
    if p in {"P-B01","P-B02","P-B03","P-B04","P-B05","P-B06","P-B08","P-S12"}: return ("VERIFIED", True)
    if p in {"P-B07","P-D09","P-D10","P-D11"}: return ("TYPED_DEFERRAL", False)
    return ("UNKNOWN", False)
CHECKS = [(f"case_{i}", (lambda p: lambda: None if route_status(p)==exp(p) else (_ for _ in ()).throw(AssertionError(route_status(p))))(p)) for i,p in enumerate(IDS,1)]
