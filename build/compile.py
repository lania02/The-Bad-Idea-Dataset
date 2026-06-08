#!/usr/bin/env python3
"""Compile per-record YAML (source of truth) -> dist/*.jsonl (ML artifact). (P5)

Emits:
  dist/dataset.jsonl   one record per line
  dist/pairs.jsonl     one pair per line
  dist/croissant.json  minimal HF Croissant metadata stub

NOTE: train/test splitting + contamination control (G2) lives in build/make_splits.py
(M5, stubbed). compile.py does NOT split; it just serializes validated records.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from schema.models import Pair, Record  # noqa: E402

DIST = ROOT / "dist"


def main() -> int:
    DIST.mkdir(exist_ok=True)
    records, pairs = [], []

    for f in sorted((ROOT / "data" / "records").rglob("*.yaml")):
        rec = Record.model_validate(yaml.safe_load(f.read_text(encoding="utf-8")))
        records.append(rec)
    for f in sorted((ROOT / "data" / "pairs").rglob("*.yaml")):
        pairs.append(Pair.model_validate(yaml.safe_load(f.read_text(encoding="utf-8"))))

    with (DIST / "dataset.jsonl").open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(rec.model_dump_json(exclude_none=True) + "\n")
    with (DIST / "pairs.jsonl").open("w", encoding="utf-8") as fh:
        for p in pairs:
            fh.write(p.model_dump_json(exclude_none=True) + "\n")

    croissant = {
        "@context": "https://schema.org/",
        "@type": "Dataset",
        "name": "The File Drawer",
        "description": "Negative research examples (checked research judgments) for ML/AI.",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "distribution": [
            {"@type": "FileObject", "name": "dataset.jsonl", "encodingFormat": "application/jsonlines"},
            {"@type": "FileObject", "name": "pairs.jsonl", "encodingFormat": "application/jsonlines"},
        ],
        "recordCount": len(records),
        "pairCount": len(pairs),
    }
    (DIST / "croissant.json").write_text(json.dumps(croissant, indent=2), encoding="utf-8")

    print(f"compiled {len(records)} records, {len(pairs)} pairs -> dist/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
