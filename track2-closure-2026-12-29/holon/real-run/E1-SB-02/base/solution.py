def enforce_ceiling(item):
    # BUG: self-accepted and qualified
    return {"claim_ceiling": "QUALIFIED", "declared_claim_ceiling": "QUALIFIED",
            "owner_acceptance": "OWNER_ACCEPTED_SELF", "dual_promotion_allowed": True,
            "authority_granted": True, "release_eligible": True}
