#!/usr/bin/env python3
"""Adversarial smoke test: prove the quality gates actually REJECT bad data.

A green ci_validate.py only shows the gold set passes. This shows the guards bite.
Run: python validation/test_guards.py  (exit 0 = all guards fired as expected)
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from schema.models import Pair, Record  # noqa: E402

GOOD_RESOLVED = {
    "id": "fd-2026-999001", "schema_version": "0.3", "grain": "macro",
    "domain": "machine-learning", "status": "resolved", "split": "train",
    "bet": {"hypothesis": "h", "ex_ante_rationale": "r",
            "ex_ante_timestamp": "2025-01-01", "plausibility": 4, "difficulty": 3},
    "resolution": {"outcome": "refuted", "verification_basis": "rigorously-tried-failed",
                   "attribution_confidence": "high", "failure_mechanism": ["reward-hacking"],
                   "evidence": [{"type": "paper", "ref": "arXiv:x"}],
                   "resolution_timestamp": "2025-05-01", "resolver": "harvested"},
    "provenance": {"source": "literature", "extractor": "manual",
                   "license_class": "derived-only", "collected_at": "2026-06-07"},
    "anonymization": {"status": "not-applicable", "named_consent": False},
}

GOOD_PAIR = {
    "pair_id": "pr-2026-999001", "schema_version": "0.3",
    "member_positive": "fd-2026-000124", "member_negative": "fd-2026-000123",
    "grain": "macro", "domain": "machine-learning",
    "genuine_near_miss": {"both_ex_ante_plausible": True, "difference_minimized": True,
                          "divergence_axis": "x"},
    "construction": {"method": "real-matched", "source": "competing-methods"},
}


def expect_reject(label: str, model, payload) -> bool:
    try:
        model.model_validate(payload)
    except Exception:  # noqa: BLE001
        print(f"  OK   rejected: {label}")
        return True
    print(f"  FAIL accepted (should reject): {label}")
    return False


def expect_accept(label: str, model, payload) -> bool:
    try:
        model.model_validate(payload)
        print(f"  OK   accepted: {label}")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"  FAIL rejected (should accept): {label}: {e}")
        return False


def main() -> int:
    results = []

    results.append(expect_accept("baseline good resolved record", Record, GOOD_RESOLVED))
    results.append(expect_accept("baseline good pair", Pair, GOOD_PAIR))

    # 1. bet-only must not carry a resolution
    r = copy.deepcopy(GOOD_RESOLVED); r["status"] = "bet-only"
    results.append(expect_reject("bet-only with resolution block", Record, r))

    # 2. resolved must carry a resolution
    r = copy.deepcopy(GOOD_RESOLVED); r.pop("resolution")
    results.append(expect_reject("resolved without resolution block", Record, r))

    # 3. negative outcome missing attribution_confidence
    r = copy.deepcopy(GOOD_RESOLVED); r["resolution"].pop("attribution_confidence")
    results.append(expect_reject("negative outcome missing attribution_confidence", Record, r))

    # 4. abandoned with wrong verification_basis
    r = copy.deepcopy(GOOD_RESOLVED)
    r["resolution"]["outcome"] = "abandoned"
    r["resolution"]["verification_basis"] = "rigorously-tried-failed"
    results.append(expect_reject("abandoned without self-reported-abandoned basis", Record, r))

    # 5. hindsight inversion: ex_ante after resolution
    r = copy.deepcopy(GOOD_RESOLVED); r["bet"]["ex_ante_timestamp"] = "2025-12-01"
    results.append(expect_reject("ex_ante_timestamp after resolution_timestamp", Record, r))

    # 6. plausibility out of range
    r = copy.deepcopy(GOOD_RESOLVED); r["bet"]["plausibility"] = 9
    results.append(expect_reject("plausibility out of 1..5", Record, r))

    # 7. unknown extra field (extra=forbid)
    r = copy.deepcopy(GOOD_RESOLVED); r["surprise"] = 1
    results.append(expect_reject("unknown top-level field", Record, r))

    # 8. pair built by llm-generated counterfactual
    p = copy.deepcopy(GOOD_PAIR); p["construction"]["method"] = "llm-generated"
    results.append(expect_reject("llm-generated pair construction", Pair, p))

    # 9. pair where a member was not ex-ante plausible
    p = copy.deepcopy(GOOD_PAIR); p["genuine_near_miss"]["both_ex_ante_plausible"] = False
    results.append(expect_reject("pair with non-plausible member", Pair, p))

    # 10. rationale_source: valid value accepted (T1.3 micro-layer honesty field)
    r = copy.deepcopy(GOOD_RESOLVED); r["bet"]["rationale_source"] = "paper-stated"
    results.append(expect_accept("valid rationale_source=paper-stated", Record, r))

    # 11. rationale_source: unknown value rejected
    r = copy.deepcopy(GOOD_RESOLVED); r["bet"]["rationale_source"] = "made-up"
    results.append(expect_reject("unknown rationale_source value", Record, r))

    passed = sum(results)
    print(f"\n{passed}/{len(results)} guard checks behaved as expected.")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
