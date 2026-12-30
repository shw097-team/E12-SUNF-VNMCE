#!/usr/bin/env python3
"""Ticket57 G4 external anchor search: OpenAlex/Crossref/repo discovery raw capture."""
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
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read()
            status = r.status
            ctype = r.headers.get("Content-Type", "")
    except Exception as exc:
        body = json.dumps({"error": str(exc)}, ensure_ascii=False).encode("utf-8")
        status = getattr(exc, "code", -1)
        ctype = "application/json"
    ext = ".json" if "json" in ctype else (".md" if "markdown" in ctype else ".txt")
    p = RAW / f"{query_id}{ext}"
    p.write_bytes(body)
    entry = {
        "query_id": query_id,
        "kind": kind,
        "url": url,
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
    oa_queries = [
        ("OA-PI-01", '"policy enforcement point" agent tool execution'),
        ("OA-PI-02", '"tool call" authorization execution agent enforcement'),
        ("OA-PI-03", '"capability token" tool agent enforcement'),
        ("OA-PI-04", '"action interception" policy agent execution'),
        ("OA-PI-05", '"execution grant" authorization agent tool'),
        ("OA-ER-01", '"effect reconciliation" agent'),
        ("OA-ER-02", '"unknown effect" retry idempotency agent'),
        ("OA-ER-03", '"idempotency" reconciliation "tool call" agent'),
        ("OA-ER-04", '"durable execution" agent side effect'),
        ("OA-ER-05", '"effect receipt" readback agent'),
    ]
    for qid, q in oa_queries:
        params = urllib.parse.urlencode(
            {
                "search": q,
                "per-page": 5,
                "select": "id,doi,title,publication_date,type,primary_location,open_access,cited_by_count",
            }
        )
        fetch("https://api.openalex.org/works?" + params, "openalex_query", qid, q)

    cr_queries = [
        ("CR-PI-01", "policy enforcement point tool call agent execution"),
        ("CR-PI-02", "capability token authorization agent tool execution"),
        ("CR-ER-01", "effect reconciliation agent idempotency"),
        ("CR-ER-02", "unknown outcome retry reconciliation agent tool"),
    ]
    for qid, q in cr_queries:
        params = urllib.parse.urlencode(
            {"query.bibliographic": q, "rows": 5, "select": "DOI,title,published,container-title,author,type"}
        )
        fetch("https://api.crossref.org/works?" + params, "crossref_query", qid, q)

    gh_queries = [
        ("GH-PI-01", "agent policy enforcement tool call"),
        ("GH-PI-02", "execution authorization agent tool"),
        ("GH-ER-01", "idempotency reconciliation agent"),
        ("GH-ER-02", "durable execution idempotency"),
    ]
    for qid, q in gh_queries:
        params = urllib.parse.urlencode({"q": q, "per_page": 5})
        fetch("https://api.github.com/search/repositories?" + params, "github_repo_query", qid, q)

    # Seed official implementation/doc candidates (pin commit later where available)
    seeds = [
        (
            "GH-COMMIT-K8S-EXT-ADM",
            "https://api.github.com/repos/kubernetes/website/commits?path=content/en/docs/reference/access-authn-authz/extensible-admission-controllers.md&per_page=1",
            "github_commit_lookup",
            "kubernetes website extensible admission controllers docs",
        ),
        (
            "GH-COMMIT-K8S-ADM",
            "https://api.github.com/repos/kubernetes/website/commits?path=content/en/docs/reference/access-authn-authz/admission-controllers.md&per_page=1",
            "github_commit_lookup",
            "kubernetes website admission controllers docs",
        ),
        (
            "GH-COMMIT-ENVOY-EXTAUTHZ",
            "https://api.github.com/repos/envoyproxy/envoy/commits?path=docs/root/configuration/http/http_filters/ext_authz_filter.rst&per_page=1",
            "github_commit_lookup",
            "envoy external authorization filter official docs",
        ),
        (
            "GH-REPO-RESTATE-DOCS",
            "https://api.github.com/search/repositories?q=restatedev+documentation&per_page=5",
            "github_repo_query",
            "locate official Restate documentation repo",
        ),
        (
            "GH-REPO-TEMPORAL-DOCS",
            "https://api.github.com/search/repositories?q=temporalio+documentation&per_page=5",
            "github_repo_query",
            "locate official Temporal documentation repo",
        ),
    ]
    for qid, url, kind, note in seeds:
        fetch(url, kind, qid, note)

    print(json.dumps({"ok": True, "raw_dir": str(RAW), "entries": len(LOG.read_text(encoding="utf-8").splitlines())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
