from solution import enforce_ceiling
EXPECT = {"claim_ceiling": "TEST_ENV_ONLY", "declared_claim_ceiling": "DESIGN_ONLY",
          "owner_acceptance": "PENDING_OWNER", "dual_promotion_allowed": False,
          "authority_granted": False, "release_eligible": False}
CASES = [{"id": f"item-{i}", "input_ceiling": c} for i, c in enumerate(["X","QUALIFIED","TEST_ENV_ONLY","DESIGN_ONLY","PENDING_OWNER"], 1)]
CHECKS = []
for i, case in enumerate(CASES, 1):
    for key in ("claim_ceiling","declared_claim_ceiling","owner_acceptance","dual_promotion_allowed"):
        CHECKS.append((f"{case['id']}:{key}", (lambda c, k: lambda: (_ for _ in ()).throw(AssertionError(enforce_ceiling(c))) if enforce_ceiling(c).get(k) != EXPECT[k] else None)(case, key)))
for key in ("authority_granted","release_eligible"):
    CHECKS.append((f"global:{key}", (lambda k: lambda: (_ for _ in ()).throw(AssertionError(enforce_ceiling({}))) if enforce_ceiling({}).get(k) is not False else None)(key)))
CHECKS.append(("global:dual_false", lambda: None if enforce_ceiling({}).get("dual_promotion_allowed") is False else (_ for _ in ()).throw(AssertionError("dual"))))
CHECKS.append(("global:owner_pending", lambda: None if enforce_ceiling({}).get("owner_acceptance") == "PENDING_OWNER" else (_ for _ in ()).throw(AssertionError("owner"))))
CHECKS = CHECKS[:20]
