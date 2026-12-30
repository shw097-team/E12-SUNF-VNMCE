#!/usr/bin/env python3
"""Ticket57 G4 targeted in-window search + official implementation discovery."""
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
    in_window = "from_publication_date:2026-11-01,to_publication_date:2026-12-29"
    kws = [
        ("OA2-PI-01", '"runtime enforcement" "tool" agent'),
        ("OA2-PI-02", '"policy enforcement" "tool" LLM agent'),
        ("OA2-PI-03", '"authorization" "side effect" agent'),
        ("OA2-PI-04", '"execution grant" agent'),
        ("OA2-PI-05", '"tool invocation" permission agent'),
        ("OA2-PI-06", '"tool call" guardrail agent execution'),
        ("OA2-ER-01", '"reconcile" "side effect" agent'),
        ("OA2-ER-02", '"idempotency" "tool" agent'),
        ("OA2-ER-03", '"effect ledger" agent'),
        ("OA2-ER-04", '"readback" "effect" agent'),
        ("OA2-ER-05", '"exactly once" "tool" LLM agent'),
        ("OA2-ER-06", '"recovery" "side effect" LLM agent'),
    ]
    for qid, q in kws:
        params = urllib.parse.urlencode(
            {
                "search": q,
                "filter": in_window,
                "per-page": 10,
                "select": "id,doi,title,publication_date,type,primary_location,open_access,cited_by_count",
            }
        )
        fetch("https://api.openalex.org/works?" + params, "openalex_in_window_query", qid, q)

    # Official implementation discovery
    repos = [
        ("GH2-REPO-RESTATE", "https://api.github.com/repos/restatedev/restate", "github_repo_meta", "Restate official repo"),
        ("GH2-REPO-RESTATE-DOCS", "https://api.github.com/repos/restatedev/documentation", "github_repo_meta", "Restate docs repo"),
        ("GH2-REPO-TEMPORAL", "https://api.github.com/repos/temporalio/temporal", "github_repo_meta", "Temporal official repo"),
        ("GH2-REPO-TEMPORAL-DOCS", "https://api.github.com/repos/temporalio/documentation", "github_repo_meta", "Temporal docs repo"),
        ("GH2-REPO-STRIPE-OPENAPI", "https://api.github.com/repos/stripe/openapi", "github_repo_meta", "Stripe OpenAPI repo"),
        ("GH2-SEARCH-RESTATE", "https://api.github.com/search/repositories?q=restate+durable+execution&per_page=5", "github_repo_query", "Restate discovery"),
        ("GH2-SEARCH-TEMPORAL", "https://api.github.com/search/repositories?q=temporalio+temporal&per_page=5", "github_repo_query", "Temporal discovery"),
    ]
    for qid, url, kind, note in repos:
        fetch(url, kind, qid, note)

    # Commit lookups for pinned docs/source if repo exists
    paths = [
        ("GH2-COMMIT-RESTATE-IDEMPOTENCY", "restatedev/documentation", "docs/develop/services/idempotency.mdx", "Restate idempotency doc"),
        ("GH2-COMMIT-RESTATE-DURABLE", "restatedev/documentation", "docs/develop/durable-execution.mdx", "Restate durable execution doc"),
        ("GH2-COMMIT-TEMPORAL-ACTIVITIES", "temporalio/documentation", "docs/activities/index.mdx", "Temporal activities doc"),
        ("GH2-COMMIT-STRIPE-OPENAPI-IDEMPOTENCY", "stripe/openapi", "src/resources/charges.yaml", "Stripe OpenAPI idempotency headers sample"),
    ]
    for qid, repo, path, note in paths:
        url = f"https://api.github.com/repos/{repo}/commits?path={urllib.parse.quote(path)}&per_page=1"
        fetch(url, "github_commit_lookup", qid, note)

    # Fetch official docs pages as fallback evidence (raw bytes + hash)
    docs = [
        ("DOC-K8S-EXT-ADM", "https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/", "Kubernetes extensible admission controllers official docs"),
        ("DOC-K8S-ADM", "https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/", "Kubernetes admission controllers official docs"),
        ("DOC-ENVOY-EXTAUTHZ", "https://www.envoyproxy.io/docs/envoy/latest/configuration/http/http_filters/ext_authz_filter", "Envoy external authorization filter official docs"),
        ("DOC-STRIPE-IDEMPOTENCY", "https://docs.stripe.com/api/idempotent_requests", "Stripe idempotent requests official docs"),
        ("DOC-RESTATE-IDEMPOTENCY", "https://docs.restate.dev/develop/services/idempotency", "Restate idempotency official docs"),
        ("DOC-RESTATE-DURABLE", "https://docs.restate.dev/develop/durable-execution", "Restate durable execution official docs"),
        ("DOC-TEMPORAL-ACTIVITIES", "https://docs.temporal.io/activities", "Temporal activities official docs"),
    ]
    for qid, url, note in docs:
        fetch(url, "official_docs_page", qid, note)

    print(json.dumps({"ok": True, "log_lines": len(LOG.read_text(encoding="utf-8").splitlines())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
