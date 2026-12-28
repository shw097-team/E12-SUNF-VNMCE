"""Physical receipt-ledger adapter using the pinned installed AES runtime.

PAVE owns semantic verdicts; this adapter is the ONLY physical append writer.
It delegates validation, hash-chain sequencing and append to the installed AES
1.1.2 runtime's PolicyDecisionLedger. It writes only to a DB inside this Gen1
workspace (never to AES_Workspace).
"""

from __future__ import annotations

import hashlib
import importlib
import sys
from pathlib import Path
from typing import Any

from .common import canonical_json, sha256_bytes, sha256_text, utc_now

AES_RUNTIME_SRC = Path(
    r"C:\Users\user\.codex\plugins\cache\aes-fullstack-v112-20261226\aes\1.1.2\runtime\src"
)


class AesLedgerError(RuntimeError):
    pass


class AesPhysicalLedger:
    """Thin adapter over AES r21 PolicyDecisionLedger (installed AES 1.1.2)."""

    def __init__(
        self,
        db_path: str | Path,
        *,
        policy_id: str = "SWNF-GEN1-POLICY",
        policy_version: str = "gen1-1",
        policy_digest: str | None = None,
    ) -> None:
        if not AES_RUNTIME_SRC.exists():
            raise AesLedgerError(f"AES_PINNED_RUNTIME_MISSING:{AES_RUNTIME_SRC}")
        if str(AES_RUNTIME_SRC) not in sys.path:
            sys.path.insert(0, str(AES_RUNTIME_SRC))
        self._pr = importlib.import_module("aes.r21.policy_runtime")
        self._pe = importlib.import_module("aes.r21.policy_engine")
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._ledger = self._pr.PolicyDecisionLedger(self.db_path)
        self.policy_id = policy_id
        self.policy_version = policy_version
        self.policy_digest = policy_digest or sha256_text(f"{policy_id}:{policy_version}")
        if len(self.policy_digest) != 64 or any(c not in "0123456789abcdef" for c in self.policy_digest):
            raise AesLedgerError("AES_POLICY_DIGEST_MUST_BE_SHA256_HEX64")

    def close(self) -> None:
        self._ledger.close()

    def head(self, mission_id: str) -> dict[str, Any]:
        return self._ledger.head(mission_id)

    def verify(self, mission_id: str) -> dict[str, Any]:
        return self._ledger.verify(mission_id)

    def append(
        self,
        *,
        mission_id: str,
        task_id: str,
        lane_id: str,
        step_id: str,
        semantic_verdict: str,
        input_obj: Any,
        reason_zh: str,
        rule_id: str = "GEN1_RULE",
        decision_class: str = "GEN1",
        exception_class: str | None = None,
        obligations: list[str] | None = None,
    ) -> dict[str, Any]:
        """Append one PAVE semantic verdict as an AES policy receipt.

        semantic_verdict is one of:
          ALLOW_PAPER_DRAFT_ONLY / DENY_WHOLE_ACTION / ESCALATE_OWNER /
          INTERNAL_REMEDIATION
        """
        map_verdict = {
            "ALLOW": ("AUTO", False, "RUN_AUTO", None),
            "ALLOW_PAPER_DRAFT_ONLY": ("AUTO", False, "RUN_AUTO", None),
            "DENY": ("FORBID", False, "STOP_FORBIDDEN", None),
            "DENY_WHOLE_ACTION": ("FORBID", False, "STOP_FORBIDDEN", None),
            "ESCALATE_OWNER": ("ESCALATE", True, "ESCALATE_OWNER", exception_class or "POLICY_NOT_COVERED"),
            "INTERNAL_REMEDIATION": ("ESCALATE", False, "INTERNAL_REMEDIATION", None),
        }
        if semantic_verdict not in map_verdict:
            raise AesLedgerError(f"UNKNOWN_SEMANTIC_VERDICT:{semantic_verdict}")
        verdict, owner_facing, routing, exc = map_verdict[semantic_verdict]
        if exception_class is not None:
            if exception_class not in self._pr.EXCEPTION_CLASSES:
                raise AesLedgerError(f"INVALID_EXCEPTION_CLASS:{exception_class}")
            exc = exception_class

        head = self._ledger.head(mission_id)
        seq = int(head["count"])
        prev = self._pe.GENESIS_HASH if head["chain_head"] is None else head["chain_head"]
        input_digest = hashlib.sha256(canonical_json(input_obj).encode("utf-8")).hexdigest()
        decision_id = "dec-" + hashlib.sha256(
            canonical_json(
                {
                    "mission_id": mission_id,
                    "seq": seq,
                    "input_digest": input_digest,
                    "policy_digest": self.policy_digest,
                }
            ).encode("utf-8")
        ).hexdigest()[:24]
        fields = {
            "schema_version": 1,
            "kind": self._pr.RECEIPT_KIND,
            "decision_id": decision_id,
            "seq": seq,
            "mission_id": mission_id,
            "task_id": task_id,
            "lane_id": lane_id,
            "step_id": step_id,
            "policy_id": self.policy_id,
            "policy_version": self.policy_version,
            "policy_digest": self.policy_digest,
            "decision_class": decision_class,
            "rule_id": rule_id,
            "verdict": verdict,
            "exception_class": exc,
            "owner_facing": owner_facing,
            "routing": routing,
            "obligations": list(obligations or []),
            "input_digest": input_digest,
            "prev_receipt_hash": prev,
            "decided_at": utc_now(),
            "reason_zh": reason_zh,
        }
        receipt = self._pr.finalize_receipt(fields)
        problems = self._pr.validate_receipt(receipt)
        if problems:
            raise AesLedgerError("AES_RECEIPT_INVALID:" + ",".join(problems))
        appended = self._ledger.append(receipt)
        return {
            "receipt": appended,
            "receipt_digest": appended["receipt_digest"],
            "receipt_id": appended["decision_id"],
            "seq": appended["seq"],
            "mission_id": mission_id,
            "verdict": semantic_verdict,
            "aes_write_ok": True,
            "writer": "AES 1.1.2 r23 installed PolicyDecisionLedger",
        }

    def chain_export(self, mission_id: str) -> dict[str, Any]:
        verify = self._ledger.verify(mission_id)
        decisions = self._ledger.decisions(mission_id) if hasattr(self._ledger, "decisions") else []
        return {
            "mission_id": mission_id,
            "verify": verify,
            "decisions": decisions,
            "head": self._ledger.head(mission_id),
            "aes_runtime_src": str(AES_RUNTIME_SRC),
        }
