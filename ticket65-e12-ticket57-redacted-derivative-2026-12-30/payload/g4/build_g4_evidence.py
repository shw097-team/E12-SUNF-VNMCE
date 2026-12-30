#!/usr/bin/env python3
"""Build structured G4 candidate and three-layer evidence package from captured raw sources."""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
RAW = OUT / "raw"


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sha_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def write_json(p: Path, o):
    p.write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def parse_mdpi_paragraphs(raw_file: str):
    raw = (RAW / raw_file).read_text(encoding="utf-8", errors="replace")
    clean = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    heading = ""
    pidx = 0
    paras = {}
    pattern = re.compile(
        r'(?is)<h([1-4])[^>]*>(.*?)</h\1>|<div[^>]*class="[^"]*html-p[^"]*"[^>]*>(.*?)</div>'
    )
    for m in pattern.finditer(clean):
        if m.group(1):
            heading = re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", m.group(2)))).strip()
            continue
        content = m.group(3)
        txt = html.unescape(re.sub(r"(?s)<[^>]+>", " ", content))
        txt = re.sub(r"\s+", " ", txt).strip()
        if not txt:
            continue
        pidx += 1
        paras[pidx] = {
            "paragraph_index": pidx,
            "heading": heading,
            "text": txt,
            "raw_start": m.start(),
            "raw_end": m.end(),
        }
    return raw, paras


def mdpi_quote(source_id: str, raw_file: str, phrase: str, claim_or_note: str):
    """Resolve a visible-text sentence to exact raw HTML substring(s).

    MDPI HTML inserts &nbsp; between some words and serves duplicate desktop/mobile
    copies. We accept identical raw matches and record the first exact raw offset;
    visible quote is html.unescape(raw_match) normalized for readable citation.
    """
    raw = (RAW / raw_file).read_text(encoding="utf-8", errors="replace")
    pat = r"(?:&nbsp;|\s)+".join(re.escape(x) for x in phrase.split(" "))
    ms = list(re.finditer(pat, raw))
    if not ms:
        raise RuntimeError(f"MDPI raw quote not found: {source_id}:{phrase!r}")
    raw_quotes = {m.group(0) for m in ms}
    if len(raw_quotes) != 1:
        raise RuntimeError(f"MDPI raw matches differ: {source_id}:{phrase!r}")
    raw_q = ms[0].group(0)
    vis = re.sub(r"\s+", " ", html.unescape(raw_q)).strip()
    if vis != re.sub(r"\s+", " ", phrase).strip():
        raise RuntimeError(f"MDPI visible quote mismatch: {source_id}:{vis!r}!={phrase!r}")
    return {
        "source_id": source_id,
        "raw_file": f"raw/{raw_file}",
        "raw_sha256": sha_file(RAW / raw_file),
        "locator": f"raw/{raw_file}#raw_chars={ms[0].start()}-{ms[0].end()};raw_exact_match=true;match_count={len(ms)}",
        "quote": vis,
        "raw_quote_exact": raw_q,
        "quote_sha256": sha_text(raw_q),
        "visible_quote_sha256": sha_text(vis),
        "raw_match_count": len(ms),
        "raw_match_positions": [[m.start(), m.end()] for m in ms],
        "claim_or_note": claim_or_note,
    }


def line_quote(source_id: str, raw_file: str, start: int, end: int, claim_or_note: str):
    raw_bytes = (RAW / raw_file).read_bytes()
    raw = raw_bytes.decode("utf-8")
    lines = raw.splitlines()
    if not (1 <= start <= end <= len(lines)):
        raise RuntimeError(f"bad line range {source_id}:{start}-{end}/{len(lines)}")
    quote = "\n".join(lines[start - 1 : end])
    if quote not in raw:
        raise RuntimeError(f"line quote not verbatim: {source_id}")
    return {
        "source_id": source_id,
        "raw_file": f"raw/{raw_file}",
        "raw_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "locator": f"raw/{raw_file}#L{start}-L{end}",
        "quote": quote,
        "quote_sha256": sha_text(quote),
        "claim_or_note": claim_or_note,
    }


def acm_abstract_quote():
    p = RAW / "DOI-ACM-MCP-AUTHZ-OA.json"
    j = json.loads(p.read_text(encoding="utf-8"))
    inv = j["abstract_inverted_index"]
    pos = []
    for w, ps in inv.items():
        for i in ps:
            pos.append((i, w))
    pos.sort()
    text = " ".join(w for _, w in pos)
    return {
        "source_id": "ACM-2026-MCP-AUTHZ-CEDAR",
        "raw_file": "raw/DOI-ACM-MCP-AUTHZ-OA.json",
        "raw_sha256": sha_file(p),
        "locator": "raw/DOI-ACM-MCP-AUTHZ-OA.json#abstract_inverted_index(reconstructed)",
        "quote": text,
        "quote_sha256": sha_text(text),
        "claim_or_note": "OpenAlex deposited abstract; ACM publisher page returned 403 at capture time.",
    }


raw, _ = parse_mdpi_paragraphs("DOI-MDPI-RUNTIME-ENF-PUB.html")
raw_gov, _ = parse_mdpi_paragraphs("DOI-MDPI-GOVERNED-PUB.html")
raw_pay, _ = parse_mdpi_paragraphs("DOI-MDPI-PAYMENTS-PUB.html")

mdpi_sources = {
    "MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED": {
        "title": "Counterfactual Reasoning and Risk-Aware Runtime Enforcement for Secure Multi-Agent AI Systems",
        "authors": ["Walaa M. Alayed", "Hassam Ahmed Tahir", "Waqar Ul Hassan"],
        "journal": "Electronics",
        "volume": "15",
        "issue": "24",
        "article": "5831",
        "published": "2026-12-11",
        "doi": "10.3390/electronics15245831",
        "publisher": "MDPI AG",
        "source_type": "T1_PEER_REVIEWED_JOURNAL_ARTICLE",
        "evidence_level": "FULL_HTML_OPEN_ACCESS",
        "url": "https://www.mdpi.com/2079-9292/15/24/5831",
        "raw_file": "raw/DOI-MDPI-RUNTIME-ENF-PUB.html",
        "raw_sha256": sha_file(RAW / "DOI-MDPI-RUNTIME-ENF-PUB.html"),
        "bytes": (RAW / "DOI-MDPI-RUNTIME-ENF-PUB.html").stat().st_size,
        "responsible_party": "Authors: Walaa M. Alayed, Hassam Ahmed Tahir, Waqar Ul Hassan; Publisher: MDPI AG; Journal: Electronics",
        "admissibility": "ADMISSIBLE_PRIMARY_T1_IN_WINDOW",
    },
    "MDPI-ELECTRONICS-2026-GOVERNED-POBLETE": {
        "title": "A Governed Human–AI–Agent Workflow for Specialized Data and Data Engineering Agents: Authorization, Verification, and Provenance",
        "authors": ["Héctor Poblete", "Ania Cravero", "Ninoska Diaz"],
        "journal": "Electronics",
        "volume": "15",
        "issue": "21",
        "article": "5135",
        "published": "2026-11-05",
        "doi": "10.3390/electronics15215135",
        "publisher": "MDPI AG",
        "source_type": "T1_PEER_REVIEWED_JOURNAL_ARTICLE",
        "evidence_level": "FULL_HTML_OPEN_ACCESS",
        "url": "https://www.mdpi.com/2079-9292/15/21/5135",
        "raw_file": "raw/DOI-MDPI-GOVERNED-PUB.html",
        "raw_sha256": sha_file(RAW / "DOI-MDPI-GOVERNED-PUB.html"),
        "bytes": (RAW / "DOI-MDPI-GOVERNED-PUB.html").stat().st_size,
        "responsible_party": "Authors: Héctor Poblete, Ania Cravero, Ninoska Diaz; Publisher: MDPI AG; Journal: Electronics",
        "admissibility": "ADMISSIBLE_PRIMARY_T1_IN_WINDOW",
    },
    "MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE": {
        "title": "Agentic AI in Payments and Financial Transactions: A Survey of Architectures, Safeguards and Open Problems",
        "authors": ["Shedrack Chiedozie Aji", "Vasile Palade"],
        "journal": "Electronics",
        "volume": "15",
        "issue": "24",
        "article": "5782",
        "published": "2026-12-09",
        "doi": "10.3390/electronics15245782",
        "publisher": "MDPI AG",
        "source_type": "T1_PEER_REVIEWED_JOURNAL_ARTICLE_SURVEY",
        "evidence_level": "FULL_HTML_OPEN_ACCESS",
        "url": "https://www.mdpi.com/2079-9292/15/24/5782",
        "raw_file": "raw/DOI-MDPI-PAYMENTS-PUB.html",
        "raw_sha256": sha_file(RAW / "DOI-MDPI-PAYMENTS-PUB.html"),
        "bytes": (RAW / "DOI-MDPI-PAYMENTS-PUB.html").stat().st_size,
        "responsible_party": "Authors: Shedrack Chiedozie Aji, Vasile Palade; Publisher: MDPI AG; Journal: Electronics",
        "admissibility": "ADMISSIBLE_SUPPORTING_T1_IN_WINDOW_SURVEY",
    },
}

commit_sources = {
    "K8S-ADMISSION-DOCS-2026-11-26": {
        "title": "Kubernetes Admission Controllers (official documentation)",
        "repository": "kubernetes/website",
        "commit": "38f48b2934c88e15fb3b30c4cf77dc3ce37f9566",
        "commit_author_date": "2026-11-26T10:24:03Z",
        "commit_committer_date": "2026-12-03T02:15:44Z",
        "commit_date": "in-window (author 2026-11-26; committer 2026-12-03)",
        "path": "content/en/docs/reference/access-authn-authz/admission-controllers.md",
        "url": "https://github.com/kubernetes/website/blob/38f48b2934c88e15fb3b30c4cf77dc3ce37f9566/content/en/docs/reference/access-authn-authz/admission-controllers.md",
        "raw_file": "raw/PIN-K8S-ADM-RAW.txt",
        "raw_sha256": sha_file(RAW / "PIN-K8S-ADM-RAW.txt"),
        "source_type": "T2_OFFICIAL_IMPLEMENTATION_DOCUMENTATION",
        "responsible_party": "Kubernetes SIG Docs / kubernetes/website maintainers; commit author Chunxia202410",
        "admissibility": "ADMISSIBLE_INDEPENDENT_IMPLEMENTATION_DOC_IN_WINDOW",
    },
    "ENVOY-EXTAUTHZ-DOCS-2026-12-07": {
        "title": "Envoy External Authorization filter (official documentation)",
        "repository": "envoyproxy/envoy",
        "commit": "de68359f1b857090fdf3375d46673ac7eb7db300",
        "commit_date": "2026-12-07",
        "path": "docs/root/configuration/http/http_filters/ext_authz_filter.rst",
        "url": "https://github.com/envoyproxy/envoy/blob/de68359f1b857090fdf3375d46673ac7eb7db300/docs/root/configuration/http/http_filters/ext_authz_filter.rst",
        "raw_file": "raw/PIN-ENVOY-EXTAUTHZ-RAW.txt",
        "raw_sha256": sha_file(RAW / "PIN-ENVOY-EXTAUTHZ-RAW.txt"),
        "source_type": "T2_OFFICIAL_IMPLEMENTATION_DOCUMENTATION",
        "responsible_party": "Envoy maintainers; commit author phlax",
        "admissibility": "ADMISSIBLE_INDEPENDENT_IMPLEMENTATION_DOC_IN_WINDOW",
    },
    "TEMPORAL-ACTIVITY-EXEC-2026-11-19": {
        "title": "Temporal Activity Execution documentation",
        "repository": "temporalio/documentation",
        "commit": "4ecf2c822ac10c74ecca053c3e9670c803e9249e",
        "commit_date": "2026-11-19",
        "path": "docs/encyclopedia/activities/activity-execution.mdx",
        "url": "https://github.com/temporalio/documentation/blob/4ecf2c822ac10c74ecca053c3e9670c803e9249e/docs/encyclopedia/activities/activity-execution.mdx",
        "raw_file": "raw/PIN-TEMPORAL-ACTIVITY-EXEC.txt",
        "raw_sha256": sha_file(RAW / "PIN-TEMPORAL-ACTIVITY-EXEC.txt"),
        "source_type": "T2_OFFICIAL_IMPLEMENTATION_DOCUMENTATION",
        "responsible_party": "Temporal Technologies / temporalio/documentation maintainers",
        "admissibility": "ADMISSIBLE_INDEPENDENT_IMPLEMENTATION_DOC_IN_WINDOW_AS_COUNTERCHECK",
    },
}

acm_abs = acm_abstract_quote()
acm_source = {
    "title": "Fine-Grained Authorization for MCP Tool Invocations: An Open-Source Hands-On Lab with AgentGateway and Cedar",
    "author": "Anishma Mavuram",
    "venue": "Proceedings of the 27th Annual ACM Conference on Cybersecurity and Information Technology Education",
    "publisher": "ACM",
    "published": "2026-11-12",
    "doi": "10.1145/3857770.3858277",
    "source_type": "T1_PEER_REVIEWED_ACM_PROCEEDINGS_SUPPORTING_ABSTRACT_ONLY",
    "evidence_level": "ABSTRACT_VIA_OPENALEX_PUBLISHER_PAGE_403; Crossref metadata confirms venue/date",
    "url": "https://dl.acm.org/doi/10.1145/3857770.3858277",
    "raw_file": "raw/DOI-ACM-MCP-AUTHZ-OA.json",
    "raw_sha256": acm_abs["raw_sha256"],
    "responsible_party": "Author: Anishma Mavuram; Publisher: ACM",
    "admissibility": "ADMISSIBLE_SUPPORTING_ONLY_DUE_ABSTRACT_ONLY_ACCESS",
}

rejected = [
    {
        "candidate_id": "RISA-SPRINGER-2026-11-20",
        "title": "RISA: Engineering runtime integrity for tool-using large language model agents",
        "venue": "Automated Software Engineering (Springer)",
        "published": "2026-11-20",
        "doi": "10.1007/s10515-026-00708-8",
        "source_type": "T1_PEER_REVIEWED_JOURNAL_ARTICLE",
        "decision": "REJECTED_NO_ACCESSIBLE_ORIGINAL_TEXT",
        "reason": "T1 and in-window, but Springer page returned 404 and Semantic Scholar reports abstract elided by publisher; only title/venue metadata was accessible. Title/name alone cannot anchor mechanism dynamics under frozen criteria.",
        "raw_refs": ["raw/DOI-RISA-OA.json", "raw/DOI-RISA-CR.json", "raw/DOI-RISA-S2.json"],
    },
    {
        "candidate_id": "MDPI-ELECTRONICS-2026-RUNTIME-POLICY-MCP-WANG",
        "title": "Runtime Policy Enforcement for MCP-Based LLM Agents",
        "venue": "Electronics (MDPI)",
        "published": "2026-06-27",
        "doi": "10.3390/electronics15132829",
        "source_type": "T1_PEER_REVIEWED_JOURNAL_ARTICLE",
        "decision": "REJECTED_OUT_OF_WINDOW_CONTEXT",
        "reason": "Directly relevant per reference in Governed article, but outside the carried-forward strict search window 2026-11-01..2026-12-29.",
    },
    {
        "candidate_id": "MDPI-APPLIEDSCIENCES-2026-CAPCHAIN",
        "title": "CapChain: A Capability-Token Access Control Architecture with Verifiable Provenance for Multi-Agent LLM Systems",
        "venue": "Applied Sciences (MDPI)",
        "published": "2026-08-04",
        "doi": "10.3390/app16157776",
        "source_type": "T1_PEER_REVIEWED_JOURNAL_ARTICLE",
        "decision": "REJECTED_OUT_OF_WINDOW_CONTEXT",
        "reason": "Outside 2026-11-01..2026-12-29 strict window.",
    },
    {
        "candidate_id": "K8S-EXT-ADMISSION-DOCS-2026-10-31",
        "title": "Kubernetes Extensible Admission Controllers (official documentation)",
        "repository": "kubernetes/website",
        "commit": "6a9c1aa8151886180ba9989cc8591ce513b15030",
        "commit_date": "2026-10-31T20:23:27Z",
        "raw_file": "raw/PIN-K8S-EXT-ADM-RAW.txt",
        "source_type": "T2_OFFICIAL_IMPLEMENTATION_DOCUMENTATION_OUT_OF_WINDOW",
        "decision": "REJECTED_OUT_OF_WINDOW_MISLABELED_CORRECTED",
        "reason": "Second-seat audit found actual author/committer date 2026-10-31T20:23:27Z, outside 2026-11-01..2026-12-29. Reclassified from accepted to rejected; not used as anchor.",
    },
    {
        "candidate_id": "IEEE-SMARTCLOUD-2026-DURABLE-EXECUTION",
        "title": "Durable Execution for AI Agents: A Design Pattern for Fault-Tolerant Agent Loops",
        "venue": "IEEE International Conference on Smart Cloud (SmartCloud)",
        "published": "2026-05-01",
        "doi": "10.1109/smartcloud69481.2026.00014",
        "source_type": "T1_PEER_REVIEWED_CONFERENCE_PAPER",
        "decision": "REJECTED_OUT_OF_WINDOW_CONTEXT",
        "reason": "T1 and relevant (event-sourced persistence, managed side effects), but outside strict window. Not used as anchor.",
    },
    {
        "candidate_id": "PREPRINT-ARXIV-2611.23353",
        "title": "Idempotency Is Not Recovery: A Fault-Injection Study of Language-Model Agent Tool Actions",
        "venue": "arXiv",
        "published": "2026-11-16",
        "doi": "10.48550/arxiv.2611.23353",
        "source_type": "NON_PEER_REVIEWED_PREPRINT",
        "decision": "REJECTED_INADMISSIBLE_SOURCE_TYPE_COUNTERCHECK_ONLY",
        "reason": "Directly relevant countercheck, but preprints are inadmissible as strong anchors under frozen criteria.",
    },
    {
        "candidate_id": "PREPRINT-ARXIV-2611.23307",
        "title": "Checking Retry Transparency in Agent Tools",
        "venue": "arXiv",
        "published": "2026-11-11",
        "doi": "10.48550/arxiv.2611.23307",
        "source_type": "NON_PEER_REVIEWED_PREPRINT",
        "decision": "REJECTED_INADMISSIBLE_SOURCE_TYPE_COUNTERCHECK_ONLY",
        "reason": "Preprint countercheck only.",
    },
    {
        "candidate_id": "ZENODO-2026-SAFE-RETRY-AMBIGUOUS-TIMEOUT",
        "title": "Safe Retry After an Ambiguous Tool Timeout: A Hand-Checkable Conformance Suite for Agent Recovery with Provider Contracts and Webhook Evidence",
        "venue": "Zenodo",
        "published": "2026-11-17",
        "doi": "10.5281/zenodo.24304849",
        "source_type": "NON_PEER_REVIEWED_REPOSITORY_PREPRINT",
        "decision": "REJECTED_INADMISSIBLE_SOURCE_TYPE_COUNTERCHECK_ONLY",
        "reason": "Zenodo preprint/repository, not T1/T2.",
    },
    {
        "candidate_id": "RESTATE-OFFICIAL-DOCS-2025",
        "title": "Restate Durable Execution documentation",
        "venue": "restatedev/documentation",
        "published": "2025-03-24",
        "source_type": "T2_OFFICIAL_IMPLEMENTATION_DOCUMENTATION_OUT_OF_WINDOW",
        "decision": "REJECTED_OUT_OF_WINDOW_CONTEXT",
        "reason": "Content is relevant, but pinned commits are 2025 (outside strict window); not used as strong anchor.",
    },
    {
        "candidate_id": "STRIPE-IDEMPOTENT-REQUESTS-DOCS",
        "title": "Stripe Idempotent requests (official docs)",
        "venue": "docs.stripe.com",
        "published": "UNDATED_ROLLING",
        "source_type": "T2_UNDATED_OFFICIAL_VENDOR_DOC",
        "decision": "REJECTED_UNDATED_ROLLING_DOC",
        "reason": "Undated rolling documentation without pinned version/commit; excluded as strong anchor; context only.",
    },
    {
        "candidate_id": "RESTATE-REPO-META",
        "title": "Restate official repository metadata",
        "venue": "github.com/restatedev/restate",
        "published": "repo metadata",
        "source_type": "METADATA_ONLY",
        "decision": "REJECTED_NOT_EVIDENCE_OF_MECHANISM",
        "reason": "Repo existence/name does not anchor mechanism dynamics.",
    },
]

def ev(source_id, quote_rec, derivation, responsible_party, layer_status):
    out = {
        "source_id": source_id,
        "locator": quote_rec["locator"],
        "quote": quote_rec["quote"],
        "quote_sha256": quote_rec["quote_sha256"],
        "raw_file": quote_rec["raw_file"],
        "raw_sha256": quote_rec["raw_sha256"],
        "derivation_activity": derivation,
        "responsible_party": responsible_party,
        "structural": "PASS" if layer_status.get("structural", True) else "FAIL",
        "resolvability": "PASS" if layer_status.get("resolvability", True) else "FAIL",
        "semantic": layer_status.get("semantic", "PARTIAL"),
        "semantic_note": layer_status.get("semantic_note", ""),
    }
    if "raw_quote_exact" in quote_rec:
        out["raw_quote_exact"] = quote_rec["raw_quote_exact"]
        out["visible_quote_sha256"] = quote_rec["visible_quote_sha256"]
        out["raw_match_count"] = quote_rec.get("raw_match_count")
        out["raw_match_positions"] = quote_rec.get("raw_match_positions")
    return out

pi_quotes = {
    "governed_p8": mdpi_quote("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", "DOI-MDPI-GOVERNED-PUB.html", "Consequently, the transition from recommendation to execution requires explicit authorization, bounded operations, verification of the resulting state, and persistent evidence.", "explicit authorization before execution"),
    "governed_p34": mdpi_quote("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", "DOI-MDPI-GOVERNED-PUB.html", "These studies support a key premise of our artifact: the ability to propose an action and the authority to commit it should be represented separately.", "proposal vs authority separation"),
    "governed_p120": mdpi_quote("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", "DOI-MDPI-GOVERNED-PUB.html", "The contract specifies the current verified state, objective, preconditions, allowed actions, protected objects, success criteria, non-regression criteria, evidence requirements, and STOP conditions.", "bounded execution contract with allowed actions and STOP conditions"),
    "runtime_p6": mdpi_quote("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", "DOI-MDPI-RUNTIME-ENF-PUB.html", "This research therefore investigates permission-constrained recovery when execution provenance is incomplete. The reporting workflow above is illustrative; the framework itself is application-independent. A fixed replay budget is divided between candidates suggested by the observed graph and permitted alternatives outside that subset. This study asks when this reservation improves authorized recovery over graph-restricted, unpruned, and uniform search and when it wastes verification budget. The minimum-cost formulation is retained as a reference target; an early supported recovery is not automatically certified as globally minimum cost. An independent gateway continues to check the actual operation, current authority, and consumption state.", "independent gateway checks operation/current authority/consumption state"),
    "runtime_p30": mdpi_quote("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", "DOI-MDPI-RUNTIME-ENF-PUB.html", "Only the concrete operation produced after applying a supported repair is presented for live authorization.", "live authorization only for concrete operation"),
    "runtime_p44": mdpi_quote("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", "DOI-MDPI-RUNTIME-ENF-PUB.html", "The agent team generates messages, intermediate artifacts, and tool-operation proposals. The authority service independently defines the permitted scope of these operations. The execution gateway mediates consequential actions and stages operations that require investigation. The snapshot service captures the context required for comparable replay. The repair registry defines executable recovery policies, while the selector evaluates those policies through repeated continuations. The evaluator measures prohibited behavior and authorized task completion. Finally, the verifier checks the recorded evidence without relying on the agent’s explanation.", "authority service and execution gateway separation"),
    "runtime_p45": mdpi_quote("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", "DOI-MDPI-RUNTIME-ENF-PUB.html", "Three objects remain distinct throughout the framework: permission to execute an operation, evidence supporting a recovery policy, and the concrete operation presented for execution. A recovery certificate does not grant additional permission. Likewise, an authentic authorization does not establish that generated content is correct or safe.", "permission/evidence/operation separation"),
    "runtime_p51": mdpi_quote("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", "DOI-MDPI-RUNTIME-ENF-PUB.html", "Agent reasoning and natural-language explanations are not trusted enforcement mechanisms. The adversary is not assumed capable of modifying the trusted gateway, authority configuration, outcome evaluator, signing keys, or persistent evidence state. Compromise of these components falls outside the stated guarantees.", "agent reasoning not trusted enforcement"),
    "payments_p26": mdpi_quote("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", "DOI-MDPI-PAYMENTS-PUB.html", "The distinction between L2 (Bounded) and L3 (Delegated), the transition the industry is now attempting, deserves precision because both levels act without per-transaction approval. The difference is who holds discretion within the session. At L2, every executable action is checked against a pre-declared, machine-enforceable constraint: the bounds are part of the authorization artifact, and an action outside them cannot execute regardless of the agent’s reasoning. At L3, the agent’s mandate is a domain rather than a bound list (for example “manage accounts-payable flows” rather than “pay invoices ≤ £500 to these vendors”), and the agent exercises judgment on which in-domain actions to take. L2 can be enforced deterministically, since a gate either passes or rejects; L3 requires supervisory intelligence, because whether an in-domain action was correct is a judgment call, not a bounds check. The L2 to L3 transition is therefore the point where enforcement stops being purely mechanical.", "bounds outside which action cannot execute"),
    "k8s_adm_18": line_quote("K8S-ADMISSION-DOCS-2026-11-26", "PIN-K8S-ADM-RAW.txt", 18, 20, "admission controller intercepts prior to persistence"),
    "k8s_adm_72": line_quote("K8S-ADMISSION-DOCS-2026-11-26", "PIN-K8S-ADM-RAW.txt", 72, 73, "rejecting controller rejects entire request immediately"),
    "envoy_extauthz_9": line_quote("ENVOY-EXTAUTHZ-DOCS-2026-12-07", "PIN-ENVOY-EXTAUTHZ-RAW.txt", 9, 10, "external authorization service decides; unauthorized request gets 403"),
}

er_quotes = {
    "governed_p3": mdpi_quote("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", "DOI-MDPI-GOVERNED-PUB.html", "However, the successful execution of an operation does not guarantee that it was authorized or that its results are correct.", "successful execution does not prove authorization or correct results"),
    "governed_p90": mdpi_quote("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", "DOI-MDPI-GOVERNED-PUB.html", "First, repeated execution demonstrated that an operation may complete successfully while invalidating the experimental state.", "repeated execution can complete successfully while invalidating state"),
    "governed_p111": mdpi_quote("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", "DOI-MDPI-GOVERNED-PUB.html", "Execution results are stored as manifests, Ground Truth references, logs, fingerprints, metrics, and validation results.", "persistent evidence and separate read-only verification"),
    "governed_p125": mdpi_quote("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", "DOI-MDPI-GOVERNED-PUB.html", "The verification step recomputes the relevant measures from persisted data and canonical Ground Truth rather than relying only on values reported during execution.", "verification recomputes from persisted data; classifies outcome; no remediation"),
    "governed_p120": pi_quotes["governed_p120"],
    "governed_p235": mdpi_quote("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", "DOI-MDPI-GOVERNED-PUB.html", "A state becomes authoritative only after verification against declared invariants and non-regression criteria.", "tool success is not correctness; state authoritative only after verification"),
    "payments_p63": mdpi_quote("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", "DOI-MDPI-PAYMENTS-PUB.html", "An agent that interprets a timeout as a signal to adjust its request produces a second, semantically different transaction that passes a different idempotency key and settles twice.", "timeout-induced adjusted retry can settle twice"),
    "payments_p64": mdpi_quote("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", "DOI-MDPI-PAYMENTS-PUB.html", "Concretely, the idempotency contract is simple: the first request carrying a given key is executed and its response stored; later requests carrying the same key return the stored response without re-executing.", "idempotency stores response and returns it without re-execution"),
    "payments_p67": mdpi_quote("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", "DOI-MDPI-PAYMENTS-PUB.html", "Assign the logical operation a stable identifier at intent time (an intent identifier distinct from the request identifier), deduplicate on that identifier across mutated retries, and store the decided outcome for replay: a retried request returns the stored decision rather than reserving again.", "operation-level id and stored decision for replay"),
    "payments_p68": mdpi_quote("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", "DOI-MDPI-PAYMENTS-PUB.html", "A state machine persisting each step’s outcome lets a retried step resume where the first attempt stopped rather than execute twice, converting “did my retry run?” from a deduplication question into a state lookup.", "checkpointed workflow state turns retry-run question into state lookup"),
    "payments_p71": mdpi_quote("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", "DOI-MDPI-PAYMENTS-PUB.html", "The structural response mirrors high-frequency trading infrastructure: continuous reconciliation, event-sourced ledgers in which every state transition is an auditable fact, and anomaly detection applied to agent behaviour rather than transaction values alone.", "continuous reconciliation and event-sourced auditable ledgers"),
    "temporal_retry_119": line_quote("TEMPORAL-ACTIVITY-EXEC-2026-11-19", "PIN-TEMPORAL-ACTIVITY-EXEC.txt", 119, 121, "independent durable-execution implementation retries on timeout by default (countercheck)"),
}

pi_evidence = {
    "PI-1": [
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", pi_quotes["governed_p8"], "From recommendation to execution requires explicit authorization: supports an authorization gate before consequential execution; does not name E12 ExecutionGrant or expiry semantics.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PARTIAL_CORE", "semantic_note": "Explicit authorization requirement is present; exact E12 grant schema/expiry is not."}),
        ev("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", pi_quotes["runtime_p6"], "Independent gateway checks the actual operation, current authority, and consumption state: supports pre-execution interception and state/authority validation.", mdpi_sources["MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED"]["responsible_party"], {"semantic": "PARTIAL_CORE", "semantic_note": "Explicit live gateway check dynamics; simulation study, not E12 implementation."}),
        ev("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", pi_quotes["runtime_p30"], "Only the concrete operation presented after repair is sent for live authorization: supports no effect before the authorization decision.", mdpi_sources["MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED"]["responsible_party"], {"semantic": "PARTIAL_CORE", "semantic_note": "Separates recovery/selector from live authorization."}),
        ev("K8S-ADMISSION-DOCS-2026-11-26", pi_quotes["k8s_adm_18"], "Independent implementation documentation: admission controller intercepts API requests prior to persistence; analogous pre-effect gate, scoped to Kubernetes API server.", commit_sources["K8S-ADMISSION-DOCS-2026-11-26"]["responsible_party"], {"semantic": "PARTIAL_ANALOGUE", "semantic_note": "Domain is Kubernetes API persistence, not generic tool effect; dynamics are concrete, not name-only."}),
        ev("K8S-ADMISSION-DOCS-2026-11-26", pi_quotes["k8s_adm_72"], "Rejected request is rejected immediately with error; supports fail-closed denial before effect.", commit_sources["K8S-ADMISSION-DOCS-2026-11-26"]["responsible_party"], {"semantic": "PARTIAL_ANALOGUE", "semantic_note": "Same domain limitation as above."}),
        ev("ENVOY-EXTAUTHZ-DOCS-2026-12-07", pi_quotes["envoy_extauthz_9"], "Independent HTTP enforcement implementation calls authorization service and returns 403 on unauthorized request; supports PEP/PDP pre-forward gate.", commit_sources["ENVOY-EXTAUTHZ-DOCS-2026-12-07"]["responsible_party"], {"semantic": "PARTIAL_ANALOGUE", "semantic_note": "HTTP request boundary, not generic agent tool effect."}),
    ],
    "PI-2": [
        ev("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", pi_quotes["runtime_p45"], "Permission to execute, evidence supporting recovery, and the concrete operation are explicitly distinct; a recovery certificate does not grant permission. Supports separation of authorization from evidence/operation.", mdpi_sources["MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED"]["responsible_party"], {"semantic": "PASS_PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", pi_quotes["runtime_p44"], "Authority service independently defines permitted scope; execution gateway mediates consequential actions. Supports separation of decision authority and enforcement.", mdpi_sources["MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED"]["responsible_party"], {"semantic": "PASS_PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", pi_quotes["governed_p34"], "Ability to propose an action and authority to commit it are represented separately; supports proposal vs commit authority separation.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PASS_PARTIAL_CORE"}),
        ev("ENVOY-EXTAUTHZ-DOCS-2026-12-07", pi_quotes["envoy_extauthz_9"], "External authorization service separately decides; Envoy enforces with 403. Independent PEP/PDP separation.", commit_sources["ENVOY-EXTAUTHZ-DOCS-2026-12-07"]["responsible_party"], {"semantic": "PARTIAL_ANALOGUE"}),
    ],
    "PI-3": [
        ev("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", pi_quotes["runtime_p51"], "Agent reasoning/natural-language explanations are not trusted enforcement mechanisms; supports denial being enforced by gateway rather than agent self-report.", mdpi_sources["MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED"]["responsible_party"], {"semantic": "PASS_PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", pi_quotes["runtime_p6"], "Gateway checks current authority and consumption state; out-of-current-authority operations are not admitted.", mdpi_sources["MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", pi_quotes["payments_p26"], "Every executable action at L2 is checked against machine-enforceable bounds; an action outside them cannot execute regardless of agent reasoning; a gate passes or rejects. Anchors scope-mismatch/out-of-bounds denial.", mdpi_sources["MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE"]["responsible_party"], {"semantic": "PARTIAL_CORE", "semantic_note": "Survey synthesis; supports out-of-bounds deny, not exact expired-grant semantics."}),
    ],
    "PI-4": [
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", pi_quotes["governed_p120"], "Execution contract specifies current verified state, objective, preconditions, allowed actions, protected objects, success/non-regression criteria, evidence requirements, and STOP conditions; defines exact boundary between authorized and unauthorized execution. Anchors scope/bounds/stop conditions.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PARTIAL_CORE", "semantic_note": "Owner escalation on expansion is not addressed."}),
        ev("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", pi_quotes["runtime_p6"], "Independent gateway checks consumption state and current authority; supports bounded resource/authority check.", mdpi_sources["MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", pi_quotes["payments_p26"], "Bounds are part of the authorization artifact; action outside bounds cannot execute.", mdpi_sources["MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
    ],
}

er_evidence = {
    "ER-1": [
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", er_quotes["governed_p3"], "Successful execution does not guarantee correct result; execution and acceptance of resulting data state are separate: supports no automatic acceptance of effect from tool success.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", er_quotes["governed_p90"], "Repeated execution completed successfully while invalidating state; requirement includes bounded preconditions before further mutation. Supports stopping/blocks further mutation until state is recoverable.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", er_quotes["governed_p235"], "Tool success cannot be proxy for correctness; state becomes authoritative only after verification against invariants/non-regression criteria.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", er_quotes["payments_p63"], "An agent interpreting timeout as signal to adjust request can pass a different idempotency key and settle twice. Directly supports not assuming timeout=failure and not blind-retrying mutated effects.", mdpi_sources["MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE"]["responsible_party"], {"semantic": "PARTIAL_CORE", "semantic_note": "Survey synthesis; specific E12 UNKNOWN_EFFECT state name not present."}),
        ev("TEMPORAL-ACTIVITY-EXEC-2026-11-19", er_quotes["temporal_retry_119"], "Countercheck: a mature durable-execution implementation retries an Activity on timeout by default. This does NOT prove E12 stop-retry/reconcile; it shows blind timeout retry is a real default risk and supports need for explicit reconciliation.", commit_sources["TEMPORAL-ACTIVITY-EXEC-2026-11-19"]["responsible_party"], {"semantic": "COUNTERCHECK", "semantic_note": "Used against overclaim, not as affirmative anchor."}),
    ],
    "ER-2": [
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", er_quotes["governed_p120"], "Execution contract fields cover preconditions, allowed actions, protected objects, success/non-regression criteria, evidence requirements, STOP conditions: partial mapping to Authorized/Ready/ResourceSafe/PolicyValid/Bounded.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PARTIAL_MAPPING_ONLY", "semantic_note": "Exact six-predicate formula and Fresh condition not found."}),
        ev("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", pi_quotes["payments_p26"], "Pre-declared machine-enforceable bounds part of authorization artifact; partial mapping to Authorized/Bounded/PolicyValid.", mdpi_sources["MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE"]["responsible_party"], {"semantic": "PARTIAL_MAPPING_ONLY", "semantic_note": "Survey; no exact E12 Admit predicate."}),
    ],
    "ER-3": [
        ev("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", er_quotes["payments_p64"], "Idempotency stores response of first request and later requests return stored response without re-executing: supports persisted outcome/receipt and no duplicate execution.", mdpi_sources["MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", er_quotes["payments_p67"], "Assign stable logical operation identifier at intent time, deduplicate across mutated retries, store decided outcome for replay; retried request returns stored decision rather than reserving again.", mdpi_sources["MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE"]["responsible_party"], {"semantic": "PASS_PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", er_quotes["payments_p68"], "Persist each step's outcome so retried step resumes rather than executes twice; turns 'did my retry run?' into state lookup. Closest anchor for reconcile-before-retry dynamics.", mdpi_sources["MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE"]["responsible_party"], {"semantic": "PASS_PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", er_quotes["governed_p111"], "Execution results stored as manifests, logs, fingerprints, metrics, validation results; supports persistent evidence ledger readback.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
    ],
    "ER-4": [
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", er_quotes["governed_p125"], "Verification recomputes relevant measures from persisted data and canonical Ground Truth, not execution-reported values; classifies acceptable/failed/partially effective/needs diagnosis; cannot remediate. Anchors independent readback and failure classification.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PASS_PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", er_quotes["governed_p111"], "Execution results are stored as persistent evidence and are reviewed in a separate read-only checkpoint; supports evidence receipt and procedural separation, not different-agent or organizational independence.", mdpi_sources["MDPI-ELECTRONICS-2026-GOVERNED-POBLETE"]["responsible_party"], {"semantic": "PARTIAL_CORE", "semantic_note": "Original source describes procedural separation; independence is not organizational/agent-level."}),
        ev("MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", er_quotes["payments_p71"], "Continuous reconciliation and event-sourced ledgers where every state transition is an auditable fact; supports ledger-level reconciliation and audit trail.", mdpi_sources["MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
        ev("MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", pi_quotes["runtime_p6"], "Gateway checks actual operation/current authority/consumption state; supports each-effect grant/scope/consumption check (not exact fence token).", mdpi_sources["MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED"]["responsible_party"], {"semantic": "PARTIAL_CORE"}),
    ],
}

evidence_pkg = {
    "schema": "TICKET57-G4-EVIDENCE-PACKAGE/2",
    "generated_at_utc": utc_now(),
    "claim_ceiling": "TEST_ENV_ONLY",
    "declared_claim_ceiling": "DESIGN_ONLY",
    "revision": "REVISED_AFTER_SECOND_SEAT_ROUND1_REJECTION",
    "revision_note": "Round1 second seat rejected both proposed upgrades with 8 blocking findings. This revision fixes raw exact locators, moves out-of-window K8s EXT to rejected, corrects ER-4 procedural-independence wording, and sets final decisions to NO_STRONG_ANCHOR_DESIGN_ONLY. No upgrade is claimed.",
    "second_seat_round1_ref": "g4/G4-SECOND-SEAT-REVIEW-ROUND1.json",
    "criteria_ref": "g4/G4-CRITERIA-FREEZE.json",
    "criteria_sha256": sha_file(OUT / "G4-CRITERIA-FREEZE.json"),
    "search_log_ref": "g4/G4-SEARCH-LOG.jsonl",
    "search_log_sha256": sha_file(OUT / "G4-SEARCH-LOG.jsonl"),
    "starting_account": {
        "g4_denominator": 4,
        "reference_only_active_start": 2,
        "excluded_design_only_start": 2,
        "start_metric": "2/4",
        "all_met_start": False,
    },
    "sources": {
        "T1_peer_reviewed_in_window_full_text": mdpi_sources,
        "T1_supporting_abstract_only": {"ACM-2026-MCP-AUTHZ-CEDAR": acm_source},
        "official_independent_implementation_docs": commit_sources,
        "rejected_candidates": rejected,
    },
    "mechanisms": {
        "permit_interception": {
            "start_status": "NO_STRONG_ANCHOR_DESIGN_ONLY",
            "proposed_status": "NO_STRONG_ANCHOR_DESIGN_ONLY",
            "second_seat_round1_decision": "REJECT_UPGRADE_KEEP_DESIGN_ONLY",
            "claim_ceiling": "DESIGN_ONLY",
            "implementation_proven": False,
            "dual_promotion_allowed": False,
            "claims": [
                {"claim_id": "PI-1", "statement": "任何受管制效果在執行前必須有合法 ExecutionGrant；缺失或失效即拒絕。", "evidence": pi_evidence["PI-1"], "residual": ["exact E12 ExecutionGrant schema/expiry is not anchored"]},
                {"claim_id": "PI-2", "statement": "執行准入責任分離：ExecutionGrant ↔ ONE ECP/Native PEP 執行准入；租約/工具資格不得冒充產品執行授權。", "evidence": pi_evidence["PI-2"], "residual": ["LaneLease/Receiver Lease mapping is E12-internal and unanchored externally"]},
                {"claim_id": "PI-3", "statement": "負向：Grant 過期或 Scope 不一致必須 DENY；Runtime 未授權不得作用；TQAEP 拒絕不可 ACTIVE。", "evidence": pi_evidence["PI-3"], "residual": ["expired-grant and TQAEP-active semantics are not directly anchored", "scope/out-of-bounds deny and fail-closed enforcement are anchored"]},
                {"claim_id": "PI-4", "statement": "預授權須有 Scope、期限、資源限制、允許效果、停止條件；擴張回 Owner。", "evidence": pi_evidence["PI-4"], "residual": ["Owner escalation on expansion is not anchored in external source"]},
            ],
            "counterchecks": [
                {"source_id": "MDPI-ELECTRONICS-2026-RUNTIME-ENF-ALAYED", "note": "Study is simulation; live-agent effectiveness and superiority remain unestablished per abstract."},
                {"source_id": "K8S-ENVOY", "note": "Independent implementations are scoped to Kubernetes API admission / HTTP request authorization, not generic tool effects."},
                {"source_id": "TEMPORAL-ACTIVITY-EXEC-2026-11-19", "note": "Mature durable execution may retry on timeout; no inference that runtime implementation is safe without explicit interception."},
            ],
            "limitations": [
                "No E12 implementation proof; all sources are reference-only and external.",
                "Exact ExecutionGrant expiry/revocation/TQAEP semantics are not directly anchored.",
                "Some evidence is a simulation study, a controlled lab study, a survey, or domain-specific official implementation docs.",
                "Second-seat round1 rejected upgrade: partial-core support is not full coverage; no strong anchor is claimed; mechanism remains DESIGN_ONLY.",
                "K8s EXT source was found out-of-window (2026-10-31) and removed from accepted sources.",
            ],
            "structural_resolvability_semantic": {
                "structural": {"status": "PASS", "summary": "All accepted primary sources have responsible party, venue, date, DOI/commit, raw bytes and SHA-256; MDPI raw exact matches recorded; K8s ADM/Envoy pinned to in-window 2026 commits."},
                "resolvability": {"status": "PASS", "summary": "Every accepted quote resolves to exact raw bytes (raw_chars + raw_quote_exact) or exact text line range; raw files are stored and rehashable; K8s EXT out-of-window source is rejected."},
                "semantic": {"status": "PARTIAL_CORE_NOT_FULL", "summary": "Quotes bind actual interception/gate/enforcement dynamics, not names, but expiry/TQAEP/ONE ECP/Native PEP/LaneLease/Receiver Lease/Owner-escalation remain residual; no full claim coverage."},
            },
            "typed_trigger_on_failure_or_limitation": {
                "trigger_type": "G4_STRONG_ANCHOR_REMEDIATION_REQUIRED",
                "owner": "Owner (user)",
                "unlock_condition": "Owner countersign plus new in-window T1 primary/measurement or pinned independent implementation anchoring expired/revoked ExecutionGrant, TQAEP rejection, ONE ECP/Native PEP, LaneLease/Receiver Lease, and Owner escalation; keep DESIGN_ONLY/reference-only unless later Owner authorizes more.",
                "rerun_evidence": "Fresh G4 search + three-layer verification + second seat on new source; rerun raw/quote hashes and claim mappings.",
            },
        },
        "effect_reconciliation": {
            "start_status": "NO_STRONG_ANCHOR_DESIGN_ONLY",
            "proposed_status": "NO_STRONG_ANCHOR_DESIGN_ONLY",
            "second_seat_round1_decision": "REJECT_UPGRADE_KEEP_DESIGN_ONLY",
            "claim_ceiling": "DESIGN_ONLY",
            "implementation_proven": False,
            "dual_promotion_allowed": False,
            "claims": [
                {"claim_id": "ER-1", "statement": "未通過准入的作用不得進入正式執行；運行中不明效果進入 UNKNOWN_EFFECT 對帳，不得假定失敗自動重做。", "evidence": er_evidence["ER-1"], "residual": ["exact E12 UNKNOWN_EFFECT state machine and no-auto-retry semantics not anchored by a single in-window primary implementation; anchored through verification-before-acceptance and timeout-retry countercheck"]},
                {"claim_id": "ER-2", "statement": "Admit(a, X_t) 條件：Authorized ∧ Ready ∧ ResourceSafe ∧ PolicyValid ∧ Fresh ∧ Bounded。", "evidence": er_evidence["ER-2"], "residual": ["exact six-predicate formula and Fresh condition unanchored"]},
                {"claim_id": "ER-3", "statement": "未收成功回報先記錄意圖與 idempotency key，重啟後核對效果；未對帳停止重試。", "evidence": er_evidence["ER-3"], "residual": ["sources are peer-reviewed synthesis/controlled study; no in-window independent implementation anchoring exact E12 stop-retry state machine"]},
                {"claim_id": "ER-4", "statement": "Target Readback、Effect Receipt、獨立驗收；每次作用核對 grant/scope/fence；Deadline/Budget/Stop。", "evidence": er_evidence["ER-4"], "residual": ["exact fence-token and deadline/budget semantics not directly anchored"]},
            ],
            "counterchecks": [
                {"source_id": "TEMPORAL-ACTIVITY-EXEC-2026-11-19", "note": "Temporal retries Activity Execution on timeout by default; this is a countercheck against blindly relying on durable execution for stop-retry reconciliation."},
                {"source_id": "MDPI-ELECTRONICS-2026-PAYMENTS-AJI-PALADE", "note": "Survey reports idempotency/finality/reconciliation are enforced largely by convention rather than structure; this limits any claim that general payment practice satisfies E12."},
                {"source_id": "MDPI-ELECTRONICS-2026-GOVERNED-POBLETE", "note": "Controlled academic lab scenario only; independent evaluation across other datasets/platforms remains necessary."},
            ],
            "limitations": [
                "No E12 implementation proof; all sources are reference-only and external.",
                "No in-window T1 primary implementation/measurement anchors the exact UNKNOWN_EFFECT + NOT_APPLIED bounded retry state machine.",
                "Key source is a peer-reviewed survey and a controlled academic study; Temporal docs are used as countercheck, not proof.",
                "Second-seat round1 rejected upgrade: partial-core support is not full coverage; no strong anchor is claimed; mechanism remains DESIGN_ONLY.",
                "ER-4 independence wording corrected: source describes procedural read-only separation, not different-agent/organizational independence.",
            ],
            "structural_resolvability_semantic": {
                "structural": {"status": "PASS", "summary": "All primary sources have responsible party, venue, date, DOI/commit, raw bytes and SHA-256; Temporal official docs pinned to 2026 commit used as countercheck."},
                "resolvability": {"status": "PASS", "summary": "Every accepted quote resolves to exact raw HTML raw_chars/raw_quote_exact or exact Temporal line range; raw files are stored and rehashable."},
                "semantic": {"status": "PARTIAL_CORE_NOT_FULL", "summary": "Quotes bind verification-before-acceptance, operation-level idempotency/state lookup, persistent evidence and timeout-retry danger, not mere names; exact UNKNOWN_EFFECT state machine and ER-2/ER-4 details remain residual."},
            },
            "typed_trigger_on_failure_or_limitation": {
                "trigger_type": "G4_STRONG_ANCHOR_REMEDIATION_REQUIRED",
                "owner": "Owner (user)",
                "unlock_condition": "Owner countersign plus new in-window T1 primary study or pinned independent implementation directly anchoring UNKNOWN_EFFECT reconciliation, NOT_APPLIED bounded retry, exact Admit predicate, target readback and fence/deadline/budget/stop; make procedural vs organizational independence explicit.",
                "rerun_evidence": "Fresh G4 search + three-layer verification + second seat; rerun raw/quote hashes and all claim mappings.",
            },
        },
    },
    "not_rejudged": {
        "delegation_decay": "CARRY_FORWARD_ONLY_NOT_REJUDGED_REFERENCE_ONLY_NOT_IMPLEMENTATION_PROVEN",
        "evolution_eligibility": "CARRY_FORWARD_ONLY_NOT_REJUDGED_REFERENCE_ONLY_NOT_IMPLEMENTATION_PROVEN",
    },
    "g4_accounting": {
        "denominator": 4,
        "start_reference_only_active": 2,
        "start_metric": "2/4",
        "second_seat_accepted_new_reference_only_candidates": 0,
        "effective_reference_only_active": 2,
        "effective_design_only": 2,
        "effective_metric": "2/4",
        "implementation_proven_count": 0,
        "runtime_consumption_allowed": False,
        "all_met": False,
        "note": "G4 starts 2/4 and remains 2/4: permit_interception and effect_reconciliation both remain DESIGN_ONLY after second-seat rejection. No exclusion-style all-met; no implementation-proven or runtime claim.",
    },
}

write_json(OUT / "G4-EVIDENCE-PACKAGE.json", evidence_pkg)
write_json(
    OUT / "G4-CANDIDATES.json",
    {
        "schema": "TICKET57-G4-CANDIDATES/1",
        "generated_at_utc": utc_now(),
        "claim_ceiling": "TEST_ENV_ONLY",
        "accepted_sources": {
            "T1_peer_reviewed_full_text": mdpi_sources,
            "T1_supporting_abstract_only": {"ACM-2026-MCP-AUTHZ-CEDAR": acm_source},
            "official_independent_implementation_docs": commit_sources,
        },
        "rejected_candidates": rejected,
    },
)
print(json.dumps({"ok": True, "evidence_pkg_sha256": sha_file(OUT / "G4-EVIDENCE-PACKAGE.json"), "proposed": {k: v["proposed_status"] for k, v in evidence_pkg["mechanisms"].items()}}, ensure_ascii=False, indent=2))
