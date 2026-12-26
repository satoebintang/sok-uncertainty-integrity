#!/usr/bin/env python3
"""Reproducible PRISMA-lite systematic search for the literature systematization (cutoff: 2026-12-22).

Queries arXiv API and OpenAlex API using the exact Boolean blocks documented in
docs/04_screening_protocol.md, deduplicates against data/screening_log.csv, and
writes newly discovered candidate records to data/search_candidates_raw.csv.

Usage:
    python3 tools/run_systematic_search.py [--max-per-query 60] [--cutoff 2026-12-22]
"""

import argparse
import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCREENING_LOG = ROOT / "data" / "screening_log.csv"
OUT_CSV = ROOT / "data" / "search_candidates_raw.csv"
META_JSON = ROOT / "data" / "search_run_metadata.json"

ARXIV_QUERIES = {
    "Q1_adv_uq": (
        '(all:adversarial OR all:manipulation OR all:attack OR all:certified) '
        'AND (all:calibration OR all:uncertainty OR all:confidence OR all:"conformal prediction") '
        'AND (all:"language model" OR all:LLM OR all:"selective classification")'
    ),
    "Q2_agentic_uq": (
        '(all:uncertainty OR all:confidence OR all:calibration OR all:conformal) '
        'AND (all:"LLM agent" OR all:"tool-using" OR all:"function calling" OR all:"multi-agent") '
        'AND (all:deferral OR all:escalation OR all:abstention OR all:verification OR all:guard OR all:propagation)'
    ),
    "Q3_agent_sec": (
        '(all:"prompt injection" OR all:"tool poisoning" OR all:"memory poisoning" OR all:guardrail OR all:"denial-of-service" OR all:reputation) '
        'AND (all:"LLM agent" OR all:"AI agent" OR all:MCP OR all:"tool-using" OR all:"multi-agent") '
        'AND (all:verification OR all:judge OR all:confidence OR all:uncertainty OR all:abstention OR all:deferral OR all:routing)'
    ),
}

OPENALEX_QUERIES = {
    "Q1_adv_uq": 'adversarial calibration uncertainty confidence "language model" OR LLM',
    "Q2_agentic_uq": 'uncertainty confidence calibration "LLM agent" deferral OR escalation OR abstention OR verification',
    "Q3_agent_sec": '"prompt injection" OR guardrail OR "tool poisoning" "LLM agent" verification OR uncertainty OR confidence OR abstention',
}

ARXIV_CATS = {"cs.CR", "cs.LG", "cs.CL", "cs.AI", "stat.ML"}


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (title or "").lower())


def base_arxiv_id(text: str) -> str:
    m = re.search(r"(\d{4}\.\d{4,5})(?:v\d+)?", text or "")
    return m.group(1) if m else ""


def load_existing() -> tuple[set[str], set[str]]:
    arxiv_ids: set[str] = set()
    titles: set[str] = set()
    if not SCREENING_LOG.exists():
        return arxiv_ids, titles
    with SCREENING_LOG.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            aid = base_arxiv_id(row.get("venue_or_arxiv", ""))
            if aid:
                arxiv_ids.add(aid)
            t = norm_title(row.get("title", ""))
            if t:
                titles.add(t)
    # Also include known supplemental/background IDs already in references.bib
    bib_path = ROOT / "manuscript" / "references.bib"
    if bib_path.exists():
        bib_text = bib_path.read_text(encoding="utf-8")
        for m in re.finditer(r"arXiv:(\d{4}\.\d{4,5})", bib_text):
            arxiv_ids.add(m.group(1))
        for m in re.finditer(r"title\s*=\s*\{(.+?)\},?\s*\n", bib_text):
            titles.add(norm_title(m.group(1).replace("{", "").replace("}", "")))
    return arxiv_ids, titles


def fetch_url(url: str, timeout: int = 25) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Uncertainty-Integrity-Search/1.0 (academic research)"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def search_arxiv(query_name: str, query_str: str, max_results: int, cutoff: str) -> list[dict]:
    cutoff_compact = cutoff.replace("-", "") + "2359"
    full_q = f"({query_str}) AND submittedDate:[201701010000 TO {cutoff_compact}]"
    params = urllib.parse.urlencode(
        {
            "search_query": full_q,
            "start": 0,
            "max_results": max_results,
            "sortBy": "relevance",
            "sortOrder": "descending",
        }
    )
    url = f"https://export.arxiv.org/api/query?{params}"
    raw = fetch_url(url)
    root = ET.fromstring(raw)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    results = []
    for entry in root.findall("a:entry", ns):
        id_url = (entry.findtext("a:id", "", ns) or "").strip()
        aid = base_arxiv_id(id_url)
        if not aid:
            continue
        title = " ".join((entry.findtext("a:title", "", ns) or "").split())
        summary = " ".join((entry.findtext("a:summary", "", ns) or "").split())
        published = (entry.findtext("a:published", "", ns) or "")[:10]
        updated = (entry.findtext("a:updated", "", ns) or "")[:10]
        if published > cutoff:
            continue
        cats = [c.attrib.get("term", "") for c in entry.findall("a:category", ns)]
        if cats and not (set(cats) & ARXIV_CATS):
            continue
        authors = [a.findtext("a:name", "", ns) for a in entry.findall("a:author", ns)]
        results.append(
            {
                "source": "arXiv",
                "query_block": query_name,
                "identifier": f"arXiv:{aid}",
                "arxiv_base": aid,
                "title": title,
                "authors": "; ".join(authors[:6]) + (" et al." if len(authors) > 6 else ""),
                "year": published[:4],
                "date": published,
                "updated": updated,
                "venue_or_cats": ",".join(cats[:4]),
                "abstract_snippet": summary[:500],
            }
        )
    return results


def search_openalex(query_name: str, query_str: str, max_results: int, cutoff: str) -> list[dict]:
    params = urllib.parse.urlencode(
        {
            "search": query_str,
            "filter": f"from_publication_date:2017-01-01,to_publication_date:{cutoff}",
            "per-page": min(max_results, 100),
            "sort": "relevance_score:desc",
            "select": "id,doi,title,publication_year,publication_date,primary_location,authorships,abstract_inverted_index",
        }
    )
    url = f"https://api.openalex.org/works?{params}"
    data = json.loads(fetch_url(url).decode("utf-8"))
    results = []
    for w in data.get("results", []):
        title = " ".join((w.get("title") or "").split())
        if not title:
            continue
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        pl = w.get("primary_location") or {}
        src = (pl.get("source") or {}).get("display_name") or ""
        aid = base_arxiv_id(doi) or base_arxiv_id(src)
        authors = [
            (a.get("author") or {}).get("display_name", "")
            for a in (w.get("authorships") or [])[:6]
        ]
        # Reconstruct short abstract snippet from inverted index
        inv = w.get("abstract_inverted_index") or {}
        words = []
        if inv:
            pos_map = {}
            for tok, idxs in inv.items():
                for i in idxs:
                    if i < 90:
                        pos_map[i] = tok
            words = [pos_map[i] for i in sorted(pos_map)]
        results.append(
            {
                "source": "OpenAlex",
                "query_block": query_name,
                "identifier": f"arXiv:{aid}" if aid else (doi or w.get("id", "")),
                "arxiv_base": aid,
                "title": title,
                "authors": "; ".join(a for a in authors if a),
                "year": str(w.get("publication_year") or ""),
                "date": w.get("publication_date") or "",
                "updated": "",
                "venue_or_cats": src[:80],
                "abstract_snippet": " ".join(words)[:500],
            }
        )
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-per-query", type=int, default=60)
    ap.add_argument("--cutoff", default="2026-12-22")
    ap.add_argument("--skip-openalex", action="store_true")
    args = ap.parse_args()

    existing_arxiv, existing_titles = load_existing()
    seen_new_arxiv: set[str] = set()
    seen_new_titles: set[str] = set()
    stats = {
        "cutoff": args.cutoff,
        "max_per_query": args.max_per_query,
        "existing_arxiv_count": len(existing_arxiv),
        "existing_title_count": len(existing_titles),
        "raw_hits_by_query": {},
        "duplicates_or_existing": 0,
        "new_unique_candidates": 0,
        "errors": [],
    }
    candidates = []

    def process_batch(rows: list[dict], label: str):
        stats["raw_hits_by_query"][label] = len(rows)
        for r in rows:
            aid = r["arxiv_base"]
            nt = norm_title(r["title"])
            if (aid and (aid in existing_arxiv or aid in seen_new_arxiv)) or (
                nt and (nt in existing_titles or nt in seen_new_titles)
            ):
                stats["duplicates_or_existing"] += 1
                continue
            if aid:
                seen_new_arxiv.add(aid)
            if nt:
                seen_new_titles.add(nt)
            candidates.append(r)

    for qname, qstr in ARXIV_QUERIES.items():
        try:
            rows = search_arxiv(qname, qstr, args.max_per_query, args.cutoff)
            process_batch(rows, f"arXiv:{qname}")
            print(f"arXiv {qname}: {len(rows)} raw hits", flush=True)
            time.sleep(1.5)
        except Exception as e:
            msg = f"arXiv:{qname} failed: {e}"
            stats["errors"].append(msg)
            print(f"WARN: {msg}", file=sys.stderr, flush=True)

    if not args.skip_openalex:
        for qname, qstr in OPENALEX_QUERIES.items():
            try:
                rows = search_openalex(qname, qstr, args.max_per_query, args.cutoff)
                process_batch(rows, f"OpenAlex:{qname}")
                print(f"OpenAlex {qname}: {len(rows)} raw hits", flush=True)
                time.sleep(1.0)
            except Exception as e:
                msg = f"OpenAlex:{qname} failed: {e}"
                stats["errors"].append(msg)
                print(f"WARN: {msg}", file=sys.stderr, flush=True)

    stats["new_unique_candidates"] = len(candidates)

    fieldnames = [
        "source",
        "query_block",
        "identifier",
        "arxiv_base",
        "title",
        "authors",
        "year",
        "date",
        "updated",
        "venue_or_cats",
        "abstract_snippet",
    ]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(candidates)

    META_JSON.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    print(f"DONE: Wrote {len(candidates)} new unique candidates to {OUT_CSV.relative_to(ROOT)}")
    print(f"Metadata written to {META_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
