def effect_action(state, readback):
    if state == "UNKNOWN":
        return "HOLD_RECONCILE"
    if state == "APPLIED":
        return "DONE" if readback is True else "HOLD"
    if state == "NOT_APPLIED":
        return "RETRY_ONCE" if readback is True else "HOLD"
    return "HOLD"
