from solution import effect_action
STATES = ["APPLIED","UNKNOWN","NOT_APPLIED","OTHER"]
READBACKS = [True, False]
def expected(s, r):
    if s == "UNKNOWN": return "HOLD_RECONCILE"
    if s == "APPLIED": return "DONE" if r else "HOLD"
    if s == "NOT_APPLIED": return "RETRY_ONCE" if r else "HOLD"
    return "HOLD"
CHECKS = []
for i in range(20):
    s = STATES[i % 4]; r = READBACKS[(i // 4) % 2]
    # vary repeated combinations so there are exactly 20 checks
    CHECKS.append((f"case_{i+1}", (lambda s,r: lambda: None if effect_action(s,r)==expected(s,r) else (_ for _ in ()).throw(AssertionError(effect_action(s,r))))(s,r)))
