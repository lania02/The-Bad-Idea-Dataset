#!/usr/bin/env python3
"""T1.4 — pair construction (G1).

Within one ablation table, the full configuration is the `member_positive` and each
ablation row is a `member_negative`. The two diverge on exactly one axis — the ablated
component — which makes them genuine near-misses (both ex-ante plausible, difference
minimized). construction.method is always `real-matched`: these are real published
configurations, never LLM-generated counterfactuals (enforced by the Pair schema).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from ingestion.extractor_ablation.generate_records import Generated  # noqa: E402

SCHEMA_VERSION = "0.3"


def _fmt_pair_id(n: int) -> str:
    return f"pr-2026-{n:06d}"


def make_pairs(generated: Generated, paper_meta: dict, pair_id_start: int) -> list[dict]:
    """One pair per (full, ablation) divergence. Pure (no I/O)."""
    if generated.full_id is None:
        return []                                  # no positive anchor -> no pairs
    arxiv_id = paper_meta.get("arxiv_id", "0000.00000")
    pairs: list[dict] = []
    pid = pair_id_start
    for neg_id, component in generated.negatives:
        pairs.append({
            "pair_id": _fmt_pair_id(pid), "schema_version": SCHEMA_VERSION,
            "member_positive": generated.full_id, "member_negative": neg_id,
            "grain": "micro", "domain": "machine-learning",
            "genuine_near_miss": {
                "both_ex_ante_plausible": True,
                "difference_minimized": True,
                "divergence_axis": f"presence of component '{component}'",
            },
            "construction": {
                "method": "real-matched", "source": "ablation-table",
                "provenance_url": f"https://arxiv.org/abs/{arxiv_id}",
            },
        })
        pid += 1
    return pairs
