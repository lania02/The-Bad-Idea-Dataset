#!/usr/bin/env python3
"""Orchestrator: corpus / .tex -> validated candidate records + pairs in staging/.

Wires T1.2 (parse) -> T1.3 (generate + numeric guard) -> T1.4 (pairs), validating every
candidate against schema/models.py before it is written. Output lands in staging/
(gitignored); the T1.5 human spot-check promotes candidates into data/records/.

Usage:
  # fixture / single tex, paper meta from flags
  python ingestion/extractor_ablation/run_extract.py --input path/to.tex \
      --arxiv-id 2301.00001 --published 2023-01-02 --system "our model"

  # a fetched corpus dir (.eprint blobs + manifest.jsonl from fetch_corpus.py)
  python ingestion/extractor_ablation/run_extract.py --corpus ingestion/extractor_ablation/corpus
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from ingestion.extractor_ablation.build_pairs import make_pairs  # noqa: E402
from ingestion.extractor_ablation.generate_records import keep_grounded, make_records  # noqa: E402
from ingestion.extractor_ablation.parse_tables import parse_eprint, parse_latex  # noqa: E402
from schema.models import Pair, Record  # noqa: E402

STAGING = HERE / "staging"


def _dump(obj: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(obj, sort_keys=False, allow_unicode=True), encoding="utf-8")


def _papers_from_corpus(corpus: Path):
    manifest = corpus / "manifest.jsonl"
    meta = {}
    if manifest.exists():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            if line:
                row = json.loads(line)
                meta[row["arxiv_id"]] = row
    for blob in sorted(corpus.glob("*.eprint")):
        arxiv_id = blob.stem.replace("_", "/")
        m = meta.get(arxiv_id, {})
        yield {"arxiv_id": arxiv_id, "published": (m.get("published") or "2024-01-01"),
               "system": "the proposed model"}, parse_eprint(blob)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--input", help="a single .tex file (use with --arxiv-id/--published)")
    ap.add_argument("--corpus", help="a corpus dir of .eprint blobs + manifest.jsonl")
    ap.add_argument("--arxiv-id", default="0000.00000")
    ap.add_argument("--published", default="2024-01-01")
    ap.add_argument("--system", default="the proposed model")
    ap.add_argument("--id-start", type=int, default=500000)
    ap.add_argument("--pair-start", type=int, default=500000)
    ap.add_argument("--staging", default=str(STAGING))
    args = ap.parse_args()

    if args.input:
        meta = {"arxiv_id": args.arxiv_id, "published": args.published, "system": args.system}
        papers = [(meta, parse_latex(Path(args.input).read_text(encoding="utf-8")))]
    elif args.corpus:
        papers = list(_papers_from_corpus(Path(args.corpus)))
    else:
        ap.error("need --input or --corpus")
        return 2

    staging = Path(args.staging)
    nid, pid = args.id_start, args.pair_start
    n_rec = n_pair = n_rejected = n_papers = n_ablation = 0

    for meta, tables in papers:
        n_papers += 1
        for table in tables:
            if not table.is_ablation:
                continue
            n_ablation += 1
            gen = make_records(table, meta, id_start=nid)
            kept, rejected = keep_grounded(gen, table.cell_numbers())
            n_rejected += len(rejected)
            # only advance ids by what was actually generated (kept ids are a subset)
            nid += len(gen.records)
            kept_ids = {r["id"] for r in kept}
            for rec in kept:
                Record.model_validate(rec)                  # fail loud on schema drift
                _dump(rec, staging / "records" / f"{rec['id']}.yaml")
                n_rec += 1
            # pairs only where both members survived the numeric guard
            if gen.full_id in kept_ids:
                for p in make_pairs(gen, meta, pair_id_start=pid):
                    if p["member_negative"] in kept_ids:
                        Pair.model_validate(p)
                        _dump(p, staging / "pairs" / f"{p['pair_id']}.yaml")
                        n_pair += 1
                    pid += 1

    print(f"papers={n_papers} ablation_tables={n_ablation} "
          f"records={n_rec} pairs={n_pair} rejected_by_numeric_guard={n_rejected}")
    print(f"staging -> {staging.relative_to(ROOT) if staging.is_relative_to(ROOT) else staging}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
