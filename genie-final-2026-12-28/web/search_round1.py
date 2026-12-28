"""GENIE-FINAL public-web search ledger builder (GET-only, no credentials).

Run with network permission. Stores only metadata/snippets and response hashes.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent
HDR = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
    "Accept": "application/json,text/html,application/xml;q=0.9,*/*;q=0.8",
}
START = int(dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc).timestamp())
END = int(dt.datetime(2026, 12, 29, tzinfo=dt.timezone.utc).timestamp())


def fetch(url: str, accept: str | None = None, max_bytes: int = 2 * 1024 * 1024):
    hdr = dict(HDR)
    if accept:
        hdr["Accept"] = accept
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers=hdr)
        with urllib.request.urlopen(req, timeout=25) as r:
            raw = r.read(max_bytes)
            return {
                "ok": True,
                "http": r.status,
                "final_url": r.geturl(),
                "content_type": r.headers.get("content-type"),
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "elapsed_s": round(time.time() - t0, 2),
                "body": raw,
            }
    except urllib.error.HTTPError as e:
        return {"ok": False, "http": e.code, "error": f"HTTPError {e.code}", "elapsed_s": round(time.time() - t0, 2)}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": f"{type(e).__name__}: {str(e)[:180]}", "elapsed_s": round(time.time() - t0, 2)}


def strip_html(t: str) -> str:
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.I | re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def gh_search(q: str):
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({
        "q": q, "sort": "stars", "order": "desc", "per_page": 8,
    })
    r = fetch(url, "application/vnd.github+json")
    items = []
    if r.get("ok"):
        try:
            j = json.loads(r["body"])
            items = [{
                "full_name": x.get("full_name"),
                "html_url": x.get("html_url"),
                "created_at": x.get("created_at"),
                "pushed_at": x.get("pushed_at"),
                "stars": x.get("stargazers_count"),
                "description": x.get("description"),
                "topics": x.get("topics"),
            } for x in (j.get("items") or [])]
            r["total_count"] = j.get("total_count")
        except Exception as e:  # noqa: BLE001
            r["parse_error"] = str(e)
    r.pop("body", None)
    return {"query": q, "url": url, "transport": r, "items": items}


def gh_repo(repo: str):
    meta = fetch(f"https://api.github.com/repos/{repo}", "application/vnd.github+json")
    rel = fetch(f"https://api.github.com/repos/{repo}/releases?per_page=5", "application/vnd.github+json")
    m = {}
    if meta.get("ok"):
        j = json.loads(meta["body"])
        m = {
            "full_name": j.get("full_name"), "private": j.get("private"),
            "archived": j.get("archived"), "created_at": j.get("created_at"),
            "pushed_at": j.get("pushed_at"), "stars": j.get("stargazers_count"),
            "license": (j.get("license") or {}).get("spdx_id"),
            "description": j.get("description"), "html_url": j.get("html_url"),
        }
    releases = []
    if rel.get("ok"):
        try:
            j = json.loads(rel["body"])
            for x in j or []:
                pub = x.get("published_at") or ""
                if pub >= "2026-11-01":
                    releases.append({
                        "tag_name": x.get("tag_name"), "name": x.get("name"),
                        "published_at": pub, "html_url": x.get("html_url"),
                        "prerelease": x.get("prerelease"),
                    })
        except Exception as e:  # noqa: BLE001
            rel["parse_error"] = str(e)
    meta.pop("body", None); rel.pop("body", None)
    return {"repo": repo, "meta_transport": meta, "release_transport": rel, "meta": m, "releases_in_window": releases}


def arxiv(query: str):
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({
        "search_query": query, "start": 0, "max_results": 15,
        "sortBy": "submittedDate", "sortOrder": "descending",
    })
    r = fetch(url, "application/atom+xml")
    items = []
    if r.get("ok"):
        import xml.etree.ElementTree as ET
        root = ET.fromstring(r["body"])
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for e in root.findall("a:entry", ns):
            pub = (e.findtext("a:published", "", ns) or "").strip()
            upd = (e.findtext("a:updated", "", ns) or "").strip()
            if pub < "2026-11-01":
                continue
            items.append({
                "id": (e.findtext("a:id", "", ns) or "").strip(),
                "title": re.sub(r"\s+", " ", e.findtext("a:title", "", ns) or "").strip(),
                "published": pub, "updated": upd,
                "summary": re.sub(r"\s+", " ", e.findtext("a:summary", "", ns) or "").strip()[:900],
                "authors": [a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)][:6],
                "categories": [c.get("term") for c in e.findall("a:category", ns)],
            })
    r.pop("body", None)
    return {"query": query, "url": url, "transport": r, "items": items}


def hn(query: str):
    flt = f"created_at_i>{START},created_at_i<{END},points>5"
    url = "https://hn.algolia.com/api/v1/search_by_date?" + urllib.parse.urlencode({
        "query": query, "numericFilters": flt, "hitsPerPage": 12,
    })
    r = fetch(url, "application/json")
    items = []
    if r.get("ok"):
        j = json.loads(r["body"])
        for x in j.get("hits") or []:
            items.append({
                "title": x.get("title") or x.get("story_title"),
                "object_id": x.get("objectID"),
                "created_at": x.get("created_at"),
                "points": x.get("points"),
                "num_comments": x.get("num_comments"),
                "url": x.get("url"),
                "hn_url": f"https://news.ycombinator.com/item?id={x.get('objectID')}",
            })
    r.pop("body", None)
    return {"query": query, "filters": flt, "url": url, "transport": r, "items": items}


def ddg(query: str):
    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": query})
    r = fetch(url, "text/html")
    items = []
    if r.get("ok"):
        t = r["body"].decode("utf-8", "replace")
        blocks = re.findall(r'<div class="result results_links.*?</div>\s*</div>', t, flags=re.S)
        if not blocks:
            blocks = re.findall(r'<a rel="nofollow" class="result__a".*?</a>.*?<a class="result__snippet".*?</a>', t, flags=re.S)
        for b in blocks[:10]:
            m = re.search(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', b, flags=re.S)
            if not m:
                continue
            href = html.unescape(m.group(1))
            title = strip_html(m.group(2))
            sm = re.search(r'class="result__snippet"[^>]*>(.*?)</a>', b, flags=re.S)
            snippet = strip_html(sm.group(1)) if sm else ""
            if "uddg=" in href:
                try:
                    href = urllib.parse.unquote(re.search(r"uddg=([^&]+)", href).group(1))
                except Exception:  # noqa: BLE001
                    pass
            items.append({"title": title, "url": href, "snippet": snippet[:500]})
    r.pop("body", None)
    return {"query": query, "url": url, "transport": r, "items": items}


def bing(query: str):
    url = "https://www.bing.com/search?" + urllib.parse.urlencode({"q": query, "count": 10})
    r = fetch(url, "text/html")
    items = []
    if r.get("ok"):
        t = r["body"].decode("utf-8", "replace")
        for b in re.findall(r'<li class="b_algo".*?</li>', t, flags=re.S)[:10]:
            m = re.search(r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', b, flags=re.S)
            if not m:
                continue
            sn = re.search(r'<p[^>]*>(.*?)</p>', b, flags=re.S)
            items.append({
                "title": strip_html(m.group(2)),
                "url": html.unescape(m.group(1)),
                "snippet": strip_html(sn.group(1))[:500] if sn else "",
            })
    r.pop("body", None)
    return {"query": query, "url": url, "transport": r, "items": items}


def main():
    ledger = {
        "schema": "GENIE-FINAL-WEB-SEARCH-ROUND1/1",
        "captured_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "window": {"start": "2026-11-01", "end": "2026-12-28", "epoch_start": START, "epoch_end": END},
        "transport_policy": "public GET only; no credentials; no writes; 25s timeout; 2MiB response cap; only metadata/snippets saved",
        "github_searches": [], "github_repos": [], "arxiv": [], "hn": [], "ddg": [], "bing": [],
    }
    gh_queries = [
        "agent governance created:>2026-11-01",
        "agent orchestration receipt created:>2026-11-01",
        "agent policy opa created:>2026-11-01",
        "agent memory mcp created:>2026-11-01",
        "coding agent subagent created:>2026-11-01",
        "agent verification ledger created:>2026-11-01",
    ]
    for q in gh_queries:
        ledger["github_searches"].append(gh_search(q)); time.sleep(1.0)
    for repo in [
        "openai/codex", "open-policy-agent/opa", "cedar-policy/cedar",
        "NVIDIA/Nomos", "Vinix24/vnx-orchestration", "mem0ai/mem0",
        "getzep/graphiti", "topoteretes/cognee", "letta-ai/letta",
        "langchain-ai/langgraph",
    ]:
        ledger["github_repos"].append(gh_repo(repo)); time.sleep(0.5)
    arxiv_queries = [
        'all:"agent governance"',
        'all:"multi-agent" AND all:"orchestration"',
        'all:"LLM agent" AND all:"memory"',
        'all:"agent" AND all:"verification"',
        'all:"provenance" AND all:"agent"',
        'all:"coding agent"',
    ]
    for q in arxiv_queries:
        ledger["arxiv"].append(arxiv(q)); time.sleep(1.0)
    for q in ["agent governance", "AI agent ledger", "OpenAI Codex", "Claude Code", "agent memory", "OpenCode"]:
        ledger["hn"].append(hn(q)); time.sleep(0.4)
    for q in [
        "governed agent fleet receipts deterministic gates 2026",
        "OPA CEL AI agent authorization ledger 2026",
        "AI agent memory FTS5 BM25 hybrid 2026",
        "Windows unattended agent Task Scheduler locked screen UAC 2026",
        "OpenAI Codex hooks skills subagents 2026",
    ]:
        ledger["ddg"].append(ddg(q)); time.sleep(1.2)
    for q in [
        "governed agent fleet receipts deterministic gates 2026",
        "AI agent policy OPA CEL authorization 2026",
        "AI agent memory FTS5 BM25 hybrid 2026",
        "Windows unattended AI agent Task Scheduler UAC limitations 2026",
        "OpenAI Codex subagents hooks skills 2026",
    ]:
        ledger["bing"].append(bing(q)); time.sleep(0.8)
    (OUT / "search-round1-ledger.json").write_text(
        json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "github_searches": [(x["query"], x["transport"].get("http"), len(x["items"])) for x in ledger["github_searches"]],
        "github_repos": [(x["repo"], x["meta_transport"].get("http"), len(x["releases_in_window"])) for x in ledger["github_repos"]],
        "arxiv": [(x["query"], x["transport"].get("http"), len(x["items"])) for x in ledger["arxiv"]],
        "hn": [(x["query"], x["transport"].get("http"), len(x["items"])) for x in ledger["hn"]],
        "ddg": [(x["query"], x["transport"].get("http"), len(x["items"])) for x in ledger["ddg"]],
        "bing": [(x["query"], x["transport"].get("http"), len(x["items"])) for x in ledger["bing"]],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
