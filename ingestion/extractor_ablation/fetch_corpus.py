#!/usr/bin/env python3
"""T1.1 — arXiv corpus acquisition for the ablation extractor.

Queries the arXiv API for cs.LG/cs.CL papers (2022-2025) mentioning "ablation"
in title/abstract, then caches LaTeX e-print sources under corpus/ with a
manifest (arxiv id, title, dates, license note, fetch status). Stdlib only.

Properties required by the plan:
  - rate-limited (ARXIV_DELAY_S between every HTTP request — arXiv ToS)
  - cached + resumable: ids already in the manifest are skipped, so re-running
    after an interruption continues where it left off
  - conservative license posture: corpus/ is gitignored, full text never leaves
    this machine; per-paper license resolution (OAI-PMH) is a TODO gate before
    any full-text redistribution (执行守则 3)

Usage:
  python ingestion/extractor_ablation/fetch_corpus.py --dry-run --max 10
  python ingestion/extractor_ablation/fetch_corpus.py --max 25
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE / "corpus"
MANIFEST = CORPUS / "manifest.jsonl"

API = "http://export.arxiv.org/api/query"
EPRINT = "https://arxiv.org/e-print/"
ARXIV_DELAY_S = 3.0  # arXiv API guideline: no more than 1 request / 3 s
PAGE_SIZE = 100
ATOM = {"a": "http://www.w3.org/2005/Atom"}
USER_AGENT = "the-file-drawer/0.1 (ablation extractor; mailto:jiaqi.lai.29@gmail.com)"

DEFAULT_QUERY = "(cat:cs.LG OR cat:cs.CL) AND (ti:ablation OR abs:ablation)"


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def _search(query: str, start: int, max_results: int,
            date_from: str, date_to: str) -> list[dict]:
    date_clause = f"submittedDate:[{date_from}0000 TO {date_to}2359]"
    params = urllib.parse.urlencode({
        "search_query": f"{query} AND {date_clause}",
        "start": start,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "ascending",
    })
    root = ET.fromstring(_get(f"{API}?{params}"))
    out = []
    for entry in root.findall("a:entry", ATOM):
        raw_id = entry.findtext("a:id", "", ATOM)          # http://arxiv.org/abs/2301.00001v2
        arxiv_id = raw_id.rsplit("/", 1)[-1]
        base_id = arxiv_id.rsplit("v", 1)[0] if "v" in arxiv_id.split("/")[-1] else arxiv_id
        out.append({
            "arxiv_id": base_id,
            "versioned_id": arxiv_id,
            "title": " ".join((entry.findtext("a:title", "", ATOM)).split()),
            "published": (entry.findtext("a:published", "", ATOM))[:10],  # v1 date = ex_ante approx
        })
    return out


def _load_manifest() -> dict[str, dict]:
    if not MANIFEST.exists():
        return {}
    rows = (json.loads(line) for line in MANIFEST.read_text(encoding="utf-8").splitlines() if line)
    return {r["arxiv_id"]: r for r in rows}


def _append_manifest(row: dict) -> None:
    with MANIFEST.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--max", type=int, default=25, help="papers to fetch this run (pilot default 25)")
    ap.add_argument("--query", default=DEFAULT_QUERY)
    ap.add_argument("--from", dest="date_from", default="20220101", help="submittedDate lower bound YYYYMMDD")
    ap.add_argument("--to", dest="date_to", default="20251231", help="submittedDate upper bound YYYYMMDD")
    ap.add_argument("--dry-run", action="store_true", help="list metadata only, download nothing")
    args = ap.parse_args()

    CORPUS.mkdir(parents=True, exist_ok=True)
    seen = _load_manifest()
    fetched = skipped = 0
    start = 0

    while fetched < args.max:
        page = _search(args.query, start, PAGE_SIZE, args.date_from, args.date_to)
        time.sleep(ARXIV_DELAY_S)
        if not page:
            print("no more API results")
            break
        start += len(page)

        for meta in page:
            if fetched >= args.max:
                break
            if meta["arxiv_id"] in seen:
                skipped += 1
                continue
            if args.dry_run:
                print(f"[dry] {meta['arxiv_id']}  {meta['published']}  {meta['title'][:80]}")
                fetched += 1
                continue

            dest = CORPUS / f"{meta['arxiv_id'].replace('/', '_')}.eprint"
            row = {**meta, "fetched_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   # license unresolved at fetch time; cache is local-only (gitignored).
                   # Resolve via arXiv OAI-PMH before any full-text field enters a record.
                   "license": None,
                   "license_note": "unresolved (OAI-PMH lookup pending); cache-only, not redistributed"}
            try:
                blob = _get(EPRINT + meta["versioned_id"])
                dest.write_bytes(blob)
                row.update(status="ok", bytes=len(blob), file=dest.name)
                fetched += 1
                print(f"[{fetched}/{args.max}] {meta['arxiv_id']}  ({len(blob):,} B)  {meta['title'][:70]}")
            except Exception as e:  # noqa: BLE001 — record the failure, keep going (fail loud in manifest)
                row.update(status=f"error: {e}", bytes=0)
                print(f"[fail] {meta['arxiv_id']}: {e}")
            _append_manifest(row)
            seen[meta["arxiv_id"]] = row
            time.sleep(ARXIV_DELAY_S)

    print(f"\ndone: {fetched} fetched, {skipped} already cached, manifest={MANIFEST.relative_to(HERE)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
