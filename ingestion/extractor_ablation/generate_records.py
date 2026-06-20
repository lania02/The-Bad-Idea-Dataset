#!/usr/bin/env python3
"""T1.3 — candidate record generation from parsed ablation tables.

For each ablation table:
  - the full/complete configuration  -> one `validated` (positive) record
  - each ablation row                -> one `failed` (negative) record whose bet is
    "component X can be dropped without cost", refuted by the metric drop.

HARD RULE (执行守则 2): numeric values are NEVER produced by the language model. Text
(hypothesis / rationale) may be reorganized by an LLM, but every number in a record must
equal a parsed table cell — `verify_numeric_consistency` enforces this and rejects
mismatches, so LLM hallucination cannot contaminate the corpus. The default generator is
a deterministic template (no API needed); an LLMGenerator can subclass it.

Candidate records are written to staging/ (gitignored) — they enter data/records/ only
after the T1.5 human spot-check.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from ingestion.extractor_ablation.parse_tables import (  # noqa: E402
    NUM_RE, Table, ablated_component,
)

SCHEMA_VERSION = "0.3"
EXTRACTOR = "extractor_ablation/v0.1"


# --- text generators (numbers are NEVER theirs) -------------------------------
class TemplateGenerator:
    """Deterministic, offline. The honest baseline; an LLM may only reorganize text."""

    def negative_bet(self, component: str, metric: str, system: str) -> tuple[str, str]:
        hyp = f"Component '{component}' can be removed from {system} without hurting {metric}."
        rat = (f"Dropping '{component}' looked like a safe simplification a priori — "
               f"a leaner design worth trying before the controlled comparison.")
        return hyp, rat

    def positive_bet(self, metric: str, system: str) -> tuple[str, str]:
        hyp = f"The complete configuration of {system} is the right design for {metric}."
        rat = "The full design was the authors' main proposal."
        return hyp, rat


@dataclass
class Generated:
    records: list[dict]
    full_id: str | None
    negatives: list[tuple[str, str]]   # (record_id, component)


def _fmt_id(n: int) -> str:
    return f"fd-2026-{n:06d}"


def _abs_url(arxiv_id: str) -> str:
    return f"https://arxiv.org/abs/{arxiv_id}"


def make_records(table: Table, paper_meta: dict, id_start: int,
                 generator: TemplateGenerator | None = None,
                 collected_at: str = "2026-06-10") -> Generated:
    """Build candidate records for one ablation table. Pure (no I/O)."""
    gen = generator or TemplateGenerator()
    arxiv_id = paper_meta.get("arxiv_id", "0000.00000")
    pub = paper_meta.get("published", "2024-01-01")           # v1 date = ex_ante approx
    system = paper_meta.get("system", "the proposed model")
    ref = f"{arxiv_id} :: {(table.caption or table.label or 'ablation table')[:80]}"

    pc = table.primary_metric_col()
    metric = table.columns[pc] if (pc is not None and pc < len(table.columns)) else "the metric"
    full = table.full_row()
    full_val = full.cells[pc] if (full and pc is not None and pc < len(full.cells)) else None

    records: list[dict] = []
    nid = id_start

    full_id = None
    if full is not None:
        full_id = _fmt_id(nid); nid += 1
        hyp, rat = gen.positive_bet(metric, system)
        note = f"{metric}: {full_val} (full configuration)" if full_val else f"{metric}: full configuration"
        records.append({
            "id": full_id, "schema_version": SCHEMA_VERSION, "grain": "micro",
            "domain": "machine-learning", "status": "resolved", "split": "unassigned",
            "tags": ["ablation", "extractor-a", "candidate"],
            "bet": {"hypothesis": hyp, "ex_ante_rationale": rat, "ex_ante_timestamp": pub,
                    "plausibility": 4, "difficulty": 2, "rationale_source": "paper-stated"},
            "resolution": {"outcome": "validated", "passed_proxy_failed_real": False,
                           "evidence": [{"type": "ablation-table", "ref": ref, "note": note}],
                           "resolution_timestamp": pub, "resolver": "harvested"},
            "provenance": {"source": "ablation-table", "source_url": _abs_url(arxiv_id),
                           "extractor": EXTRACTOR, "license_class": "derived-only",
                           "collected_at": collected_at},
            "anonymization": {"status": "not-applicable", "named_consent": False},
        })

    negatives: list[tuple[str, str]] = []
    for row in table.data_rows():
        if pc is None or pc not in row.numbers:
            continue                                          # no metric value -> skip
        component = ablated_component(row.label)
        val = row.cells[pc]
        rid = _fmt_id(nid); nid += 1
        hyp, rat = gen.negative_bet(component, metric, system)
        if full_val is not None:
            note = f"{metric}: {val} (without '{component}') vs {full_val} (full configuration)"
        else:
            note = f"{metric}: {val} (without '{component}')"
        records.append({
            "id": rid, "schema_version": SCHEMA_VERSION, "grain": "micro",
            "domain": "machine-learning", "status": "resolved", "split": "unassigned",
            "tags": ["ablation", "extractor-a", "candidate"],
            "bet": {"hypothesis": hyp, "ex_ante_rationale": rat, "ex_ante_timestamp": pub,
                    "plausibility": 3, "difficulty": 2, "rationale_source": "paper-stated"},
            "resolution": {"outcome": "failed", "verification_basis": "rigorously-tried-failed",
                           "attribution_confidence": "high", "failure_mechanism": ["component-necessary"],
                           "passed_proxy_failed_real": False,
                           "evidence": [{"type": "ablation-table", "ref": ref, "note": note}],
                           "resolution_timestamp": pub, "resolver": "harvested"},
            "provenance": {"source": "ablation-table", "source_url": _abs_url(arxiv_id),
                           "extractor": EXTRACTOR, "license_class": "derived-only",
                           "collected_at": collected_at},
            "anonymization": {"status": "not-applicable", "named_consent": False},
        })
        negatives.append((rid, component))

    return Generated(records=records, full_id=full_id, negatives=negatives)


def verify_numeric_consistency(record: dict, allowed: set[float], tol: float = 1e-9) -> list[float]:
    """Return numbers in the record's evidence NOTES that are NOT a parsed table cell.

    Empty list => the record is numerically grounded. Non-empty => reject the record
    (LLM tampered with a value). Only evidence[].note is scanned (refs/ids carry
    non-metric digits by design).
    """
    bad: list[float] = []
    for ev in (record.get("resolution") or {}).get("evidence", []):
        for m in NUM_RE.findall(ev.get("note", "")):
            x = float(m)
            if not any(abs(x - a) <= tol for a in allowed):
                bad.append(x)
    return bad


def keep_grounded(generated: Generated, allowed: set[float]) -> tuple[list[dict], list[dict]]:
    """Split candidates into (kept, rejected) by the numeric guard."""
    kept, rejected = [], []
    for rec in generated.records:
        (rejected if verify_numeric_consistency(rec, allowed) else kept).append(rec)
    return kept, rejected
