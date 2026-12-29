def effect_action(state, readback):
    # BUG: retries UNKNOWN and accepts APPLIED without readback
    if state == "UNKNOWN":
        return "RETRY"
    if state == "APPLIED":
        return "DONE"
    if state == "NOT_APPLIED":
        return "RETRY_ONCE"
    return "DONE"
