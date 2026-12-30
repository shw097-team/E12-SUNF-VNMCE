#!/usr/bin/env python3
"""Fetch pinned primary/independent-implementation evidence and in-window paper metadata."""
from __future__ import annotations

import hashlib
import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
RAW = OUT / "raw"
RAW.mkdir(parents=True, exist_ok=True)
LOG = OUT / "G4-SEARCH-LOG.jsonl"
UA = "ticket57-g4-readonly-search/1.0 (local TEST_ENV_ONLY; mailto:REDACTED_EMAIL_018)"


def utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def fetch(url: str, kind: str, query_id: str, note: str = ""):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    final_url = url
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            body = r.read()
            status = r.status
            ctype = r.headers.get("Content-Type", "")
            final_url = r.geturl()
    except Exception as exc:
        body = json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")
        status = getattr(exc, "code", -1)
        ctype = "application/json"
    ext = ".json" if "json" in ctype else (".md" if "markdown" in ctype else (".html" if "html" in ctype else ".txt"))
    p = RAW / f"{query_id}{ext}"
    p.write_bytes(body)
    entry = {
        "query_id": query_id,
        "kind": kind,
        "url": url,
        "final_url": final_url,
        "fetched_at_utc": utc_now(),
        "http_status": status,
        "content_type": ctype,
        "raw_file": str(p.relative_to(OUT)),
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "note": note,
    }
    with LOG.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
    return entry


def main():
    pinned = [
        (
            "PIN-K8S-EXT-ADM-RAW",
            "https://raw.githubusercontent.com/kubernetes/website/6a9c1aa8151886180ba9989cc8591ce513b15030/content/en/docs/reference/access-authn-authz/extensible-admission-controllers.md",
            "pinned_official_impl_doc",
            "Kubernetes website commit 6a9c1aa8... (2026-11-26), extensible admission controllers",
        ),
        (
            "PIN-K8S-ADM-RAW",
            "https://raw.githubusercontent.com/kubernetes/website/38f48b2934c88e15fb3b30c4cf77dc3ce37f9566/content/en/docs/reference/access-authn-authz/admission-controllers.md",
            "pinned_official_impl_doc",
            "Kubernetes website commit 38f48b29... (2026-11-26), admission controllers",
        ),
        (
            "PIN-ENVOY-EXTAUTHZ-RAW",
            "https://raw.githubusercontent.com/envoyproxy/envoy/de68359f1b857090fdf3375d46673ac7eb7db300/docs/root/configuration/http/http_filters/ext_authz_filter.rst",
            "pinned_official_impl_doc",
            "Envoy commit de68359f... (2026-12-07), ext_authz filter docs",
        ),
    ]
    for qid, url, kind, note in pinned:
        fetch(url, kind, qid, note)

    # Locate official docs paths for Restate/Temporal docs repos.
    trees = [
        ("TREE-RESTATE-DOCS", "https://api.github.com/repos/restatedev/documentation/git/trees/main?recursive=1", "Restate documentation tree main"),
        ("TREE-TEMPORAL-DOCS", "https://api.github.com/repos/temporalio/documentation/git/trees/main?recursive=1", "Temporal documentation tree main"),
    ]
    for qid, url, note in trees:
        fetch(url, "github_tree", qid, note)

    # Candidate in-window T1 metadata/abstracts.
    dois = [
        ("DOI-RISA", "10.1007/s10515-026-00708-8", "RISA runtime integrity tool-using LLM agents (Automated Software Engineering, 2026-11-20)"),
        ("DOI-ACM-MCP-AUTHZ", "10.1145/3857770.3858277", "Fine-Grained Authorization for MCP Tool Invocations with AgentGateway and Cedar (ACM, 2026-11-12)"),
        ("DOI-MDPI-RUNTIME-ENF", "10.3390/electronics15245831", "Counterfactual Reasoning and Risk-Aware Runtime Enforcement for Secure Multi-Agent AI Systems (Electronics, 2026-12-11)"),
        ("DOI-MDPI-GOVERNED", "10.3390/electronics15215135", "A Governed Human-AI-Agent Workflow ... Authorization, Verification, and Provenance (Electronics, 2026-11-05)"),
        ("DOI-MDPI-PAYMENTS", "10.3390/electronics15245782", "Agentic AI in Payments and Financial Transactions: A Survey (Electronics, 2026-12-09)"),
        ("DOI-IEEE-DURABLE", "10.1109/smartcloud69481.2026.00014", "Durable Execution for AI Agents (IEEE SmartCloud 2026-05-01; out-of-window control)"),
    ]
    for qid, doi, note in dois:
        fetch("https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(doi, safe=""), "openalex_work_metadata", qid + "-OA", note)
        fetch("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe=""), "crossref_work_metadata", qid + "-CR", note)
        fetch("https://doi.org/" + doi, "publisher_page", qid + "-PUB", note)

    print(json.dumps({"ok": True, "log_lines": len(LOG.read_text(encoding="utf-8").splitlines())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
