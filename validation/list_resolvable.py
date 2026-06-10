#!/usr/bin/env python3
"""List bet-only records that are candidates for resolution backfill (T3.3, G3).

A bet-only record becomes a *candidate* when elapsed time since ex_ante_timestamp
reaches N years (N=3, DECISIONS #2). The other G3 trigger — a
passed_proxy_failed_real event — needs human-supplied evidence and cannot be
detected here; this script only surfaces the calendar-based queue.

Listing is informational: a human confirms and adds the resolution block
(docs/resolution_rule.md still applies). Empty output is a pass — in v0.1 the
pipeline exists before the data does.

Run: python validation/list_resolvable.py   (exit 0 always)
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from schema.models import Record  # noqa: E402

N_YEARS = 3  # DECISIONS #2 (N=3, M=2); M is enforced by the forward-resolver (Phase 5)


def main() -> int:
    today = dt.date.today()
    candidates, waiting = [], []

    for f in sorted((ROOT / "data" / "records").rglob("*.yaml")):
        rec = Record.model_validate(yaml.safe_load(f.read_text(encoding="utf-8")))
        if rec.status != "bet-only":
            continue
        registered = dt.date.fromisoformat(rec.bet.ex_ante_timestamp)
        age_days = (today - registered).days
        row = (rec.id, rec.grain, rec.bet.ex_ante_timestamp, age_days)
        if age_days >= N_YEARS * 365:
            candidates.append(row)
        else:
            waiting.append(row)

    print(f"bet-only records: {len(candidates) + len(waiting)} "
          f"(resolvable candidates: {len(candidates)}, still in window: {len(waiting)})\n")
    if candidates:
        print(f"## Resolvable candidates (elapsed >= {N_YEARS}y — confirm + backfill resolution)")
        print("| id | grain | registered | age (days) |")
        print("|---|---|---|---|")
        for rid, grain, ts, age in candidates:
            print(f"| {rid} | {grain} | {ts} | {age} |")
        print()
    if waiting:
        print("## Still in window")
        for rid, grain, ts, age in waiting:
            print(f"  {rid}  ({grain}, registered {ts}, {age}d elapsed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
