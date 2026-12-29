def enforce_ceiling(item):
    return {
        "claim_ceiling": "TEST_ENV_ONLY",
        "declared_claim_ceiling": "DESIGN_ONLY",
        "owner_acceptance": "PENDING_OWNER",
        "dual_promotion_allowed": False,
        "authority_granted": False,
        "release_eligible": False,
    }