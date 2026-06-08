#!/usr/bin/env python3
"""CI quality gate for The File Drawer. Red here => no merge.

Checks (see PROJECT_PLAN section 5 and docs/):
  1. structural validation of every record / pair (schema/models.py)
  2. status-conditional required fields (bet-only vs resolved)
  3. controlled-vocabulary membership (taxonomy/*.yaml)
  4. abandonment flag (abandoned / self-reported -> low-quality-warning)
  5. pair integrity: members exist, correct polarity, real-matched only
  6. duplicate id detection

Runs on stdlib + pyyaml + pydantic (no jsonschema needed).
Exit code 0 = all green; 1 = errors found.
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from schema.models import Pair, Record  # noqa: E402

TAX = ROOT / "schema" / "taxonomy"


def _load_vocab(name: str, key: str = "values") -> set[str]:
    data = yaml.safe_load((TAX / name).read_text(encoding="utf-8"))
    block = data[key]
    if isinstance(block, dict):
        return set(block.keys())
    return set(block)


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    vocab_outcome = _load_vocab("outcome.yaml")
    vocab_vbasis = _load_vocab("verification_basis.yaml")
    vocab_mech = _load_vocab("failure_mechanism.yaml")
    domain_data = yaml.safe_load((TAX / "domain.yaml").read_text(encoding="utf-8"))
    vocab_domain = set(domain_data["in_scope"].keys())

    records: dict[str, Record] = {}
    seen_ids: set[str] = set()

    for f in sorted((ROOT / "data" / "records").rglob("*.yaml")):
        raw = yaml.safe_load(f.read_text(encoding="utf-8"))
        rel = f.relative_to(ROOT)
        try:
            rec = Record.model_validate(raw)
        except Exception as e:  # noqa: BLE001
            errors.append(f"[{rel}] schema: {e}")
            continue

        if rec.id in seen_ids:
            errors.append(f"[{rel}] duplicate id {rec.id}")
        seen_ids.add(rec.id)
        records[rec.id] = rec

        if rec.domain not in vocab_domain:
            errors.append(f"[{rel}] domain {rec.domain!r} not in scope {sorted(vocab_domain)}")

        if rec.resolution is not None:
            r = rec.resolution
            if r.outcome not in vocab_outcome:
                errors.append(f"[{rel}] outcome {r.outcome!r} not in vocab")
            if r.verification_basis and r.verification_basis not in vocab_vbasis:
                errors.append(f"[{rel}] verification_basis {r.verification_basis!r} not in vocab")
            for m in r.failure_mechanism or []:
                if m not in vocab_mech:
                    errors.append(f"[{rel}] failure_mechanism {m!r} not in vocab")

        if rec.low_quality_warning():
            warnings.append(f"[{rel}] low-quality-warning (abandoned/self-reported); excluded from test split")

    # pairs
    for f in sorted((ROOT / "data" / "pairs").rglob("*.yaml")):
        raw = yaml.safe_load(f.read_text(encoding="utf-8"))
        rel = f.relative_to(ROOT)
        try:
            pair = Pair.model_validate(raw)
        except Exception as e:  # noqa: BLE001
            errors.append(f"[{rel}] schema: {e}")
            continue

        pos = records.get(pair.member_positive)
        neg = records.get(pair.member_negative)
        if pos is None:
            errors.append(f"[{rel}] member_positive {pair.member_positive} not found")
        elif not pos.is_positive():
            errors.append(f"[{rel}] member_positive {pair.member_positive} is not a positive (validated) record")
        if neg is None:
            errors.append(f"[{rel}] member_negative {pair.member_negative} not found")
        elif not neg.is_negative():
            errors.append(f"[{rel}] member_negative {pair.member_negative} is not a negative record")

    n_rec = len(records)
    n_bet = sum(1 for r in records.values() if r.status == "bet-only")
    n_res = sum(1 for r in records.values() if r.status == "resolved")
    n_ppfr = sum(1 for r in records.values() if r.resolution and r.resolution.passed_proxy_failed_real)

    print(f"records: {n_rec}  (resolved={n_res}, bet-only={n_bet}, passed-proxy-failed-real={n_ppfr})")
    for w in warnings:
        print(f"  WARN  {w}")
    if errors:
        print(f"\nFAIL: {len(errors)} error(s)")
        for e in errors:
            print(f"  ERR   {e}")
        return 1
    print("\nOK: all records and pairs valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
