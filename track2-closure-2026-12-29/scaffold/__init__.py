"""Temporary E12-CRE x E12-KAF decode scaffold (TEST_ENV_ONLY).

Removal condition is frozen in scaffold/REMOVAL-CONDITIONS.json:
once the permanent E12-KAF registry and decode service own these interfaces,
remove this scaffold without promoting its local receipts.
"""

__all__ = [
    "common",
    "profile_policy_kernel",
    "span_semantics",
    "governance_kernels",
    "fabric_adapter",
    "receipt_ledger",
    "semantic_gate",
    "decode_pipeline",
]
