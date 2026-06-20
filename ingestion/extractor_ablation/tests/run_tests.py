#!/usr/bin/env python3
"""Offline tests for the ablation extractor (T1.2-T1.4). No network, no LLM, no pytest.

Run: python ingestion/extractor_ablation/tests/run_tests.py   (exit 0 = all pass)

Covers the plan's DoD on a hand-labeled fixture:
  - ablation-table detection precision (flag the ablation table, not main-results)
  - full-model row detection + cell-value accuracy
  - record generation passes the schema
  - the numeric guard rejects a tampered value (执行守则 2)
  - pair construction (G1): positive=full, negative=ablation, single divergence axis
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from ingestion.extractor_ablation.build_pairs import make_pairs  # noqa: E402
from ingestion.extractor_ablation.generate_records import (  # noqa: E402
    keep_grounded, make_records, verify_numeric_consistency,
)
from ingestion.extractor_ablation.parse_tables import parse_latex  # noqa: E402
from schema.models import Pair, Record  # noqa: E402

FIXTURE = HERE / "fixtures" / "sample_paper.tex"
META = {"arxiv_id": "2301.00001", "published": "2023-01-02", "system": "our model"}

_results: list[bool] = []


def check(label: str, cond: bool) -> None:
    _results.append(bool(cond))
    print(f"  {'OK  ' if cond else 'FAIL'} {label}")


def main() -> int:
    tables = parse_latex(FIXTURE.read_text(encoding="utf-8"))

    # --- T1.2 parse + ablation detection ---
    check("parsed exactly 2 tables", len(tables) == 2)
    ablation = [t for t in tables if t.is_ablation]
    check("exactly 1 table flagged as ablation (precision)", len(ablation) == 1)
    main_tbl = [t for t in tables if not t.is_ablation]
    check("main-results table NOT flagged ablation", len(main_tbl) == 1
          and "GLUE" in (main_tbl[0].caption or ""))

    abl = ablation[0]
    check("ablation columns parsed", abl.columns == ["Configuration", "Accuracy"])
    full = abl.full_row()
    check("full-model row detected by label", full is not None and full.label == "Full model")
    check("full-model cell value = 90.4", full is not None and full.numbers.get(1) == 90.4)
    data = abl.data_rows()
    check("2 ablation (non-full) rows", len(data) == 2)
    vals = sorted(r.numbers.get(1) for r in data)
    check("ablation cell values = [86.2, 88.7]", vals == [86.2, 88.7])

    # --- T1.3 record generation + schema ---
    gen = make_records(abl, META, id_start=500000)
    check("1 positive + 2 negative records generated", len(gen.records) == 3
          and gen.full_id is not None and len(gen.negatives) == 2)
    schema_ok = True
    for rec in gen.records:
        try:
            Record.model_validate(rec)
        except Exception as e:  # noqa: BLE001
            schema_ok = False
            print(f"       schema error on {rec.get('id')}: {e}")
    check("every generated record passes the schema", schema_ok)
    neg = next(r for r in gen.records if r["resolution"]["outcome"] == "failed")
    check("negative uses component-necessary mechanism",
          neg["resolution"]["failure_mechanism"] == ["component-necessary"])
    check("micro records carry rationale_source=paper-stated",
          all(r["bet"]["rationale_source"] == "paper-stated" for r in gen.records))

    # --- numeric guard (执行守则 2) ---
    allowed = abl.cell_numbers()
    kept, rejected = keep_grounded(gen, allowed)
    check("clean batch: nothing rejected by numeric guard", len(rejected) == 0 and len(kept) == 3)
    tampered = copy.deepcopy(neg)
    tampered["resolution"]["evidence"][0]["note"] = "Accuracy: 99.9 (without 'attention')"
    check("numeric guard flags a hallucinated value (99.9)",
          verify_numeric_consistency(tampered, allowed) == [99.9])

    # --- T1.4 pairs (G1) ---
    pairs = make_pairs(gen, META, pair_id_start=500000)
    check("2 pairs built (one per ablation row)", len(pairs) == 2)
    pair_ok = True
    for p in pairs:
        try:
            Pair.model_validate(p)
        except Exception as e:  # noqa: BLE001
            pair_ok = False
            print(f"       pair schema error on {p.get('pair_id')}: {e}")
        if p["member_positive"] != gen.full_id:
            pair_ok = False
    check("every pair validates + member_positive is the full-model record", pair_ok)
    axes = {p["genuine_near_miss"]["divergence_axis"] for p in pairs}
    check("pairs diverge on the ablated components",
          any("attention" in a for a in axes) and any("positional encoding" in a for a in axes))

    passed = sum(_results)
    print(f"\n{passed}/{len(_results)} checks passed.")
    return 0 if passed == len(_results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
