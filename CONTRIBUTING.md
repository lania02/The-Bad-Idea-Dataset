# Contributing

The repo's value must hold with **zero external contributions** (P1) — harvested data +
the founder's gold set already make it complete. Contributions are upside. There are two
paths, matching the two record states.

## Path A — Register a bet (`bet-only`)

Register a research direction **before** its outcome is known, timestamped. This is the
prospective-registration path that, over time, accrues macro-grain data nobody else has.

1. Copy a `data/records/<domain>/*.yaml` example, keep only the `bet` block, set
   `status: bet-only`, `provenance.source: prospective`.
2. Open a PR. CI must be green.

## Path B — Report a resolved failure (`resolved`)

1. Add `bet` + `resolution` + `evidence` (≥1). For negative outcomes you must fill
   `verification_basis`, `attribution_confidence`, and `failure_mechanism`.
2. The resolution must satisfy [`docs/resolution_rule.md`](docs/resolution_rule.md)
   (N/M window, or a `passed_proxy_failed_real` event). Low citation count is not a failure.
3. Open a PR. CI must be green.

## Local checks before you PR

```bash
pip install -r requirements.txt
python validation/ci_validate.py   # must print OK
python validation/test_guards.py   # sanity: gates still bite
```

## Rules that will get a PR rejected

- New `failure_mechanism` / `domain` value not added to `schema/taxonomy/` first.
- A pair with `construction.method: llm-generated` (forbidden — real-matched only).
- Naming an individual without `named_consent: true`.
- `outcome: abandoned` without `verification_basis: self-reported-abandoned`.
- Out-of-scope `domain` (see `schema/taxonomy/domain.yaml`; the wedge is ML/AI only).

New `id`s: `fd-<year>-<6 digits>`; pick the next unused number in the target domain dir.
