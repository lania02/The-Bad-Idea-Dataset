# The File Drawer

[![CI](https://github.com/lania02/The-Bad-Idea-Dataset/actions/workflows/ci.yml/badge.svg)](https://github.com/lania02/The-Bad-Idea-Dataset/actions/workflows/ci.yml)
[![Code: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey.svg)](LICENSE-data)

> A dataset of **checked research judgments** — the negative ones especially.
> codename: *The Bad Idea* · wedge domain: **machine learning / AI**

Most of what trains a researcher's *taste* is the record of what **didn't** work — which
bold directions panned out and which were dead ends. That record is systematically
missing from the literature (the file-drawer problem). This project collects it, with a
strict schema, for one field at a time.

## The one-line thesis

A domain supports autonomous discovery only when it has a fast **invariant** the
optimizer cannot redefine. Where that invariant *coincides with the target* it becomes a
**validator** (math, code). Where it doesn't (most real questions), human researchers
substitute **research taste** — a fast proxy validator distilled from decades of slow
feedback. Taste needs **negative examples** to train, and those are exactly what the
publishing system throws away. The File Drawer is the missing substrate.

Full argument: see the companion research note (*invariants → validators → taste →
negative example*), maintained separately.

## What a row is

One record = one **bet** (a research direction + the *ex-ante* reason it looked right,
timestamped to defeat hindsight) optionally joined to a **resolution** (what happened, how
we *know*, and whether the failure is attributable to the direction itself vs luck /
execution / timing). Bets and resolutions are **separate, independently timestamped blocks**
— a record can be `bet-only` or `resolved`.

The crown-jewel field is `passed_proxy_failed_real`: a direction that **passed a fast
proxy but failed the slow real target** — the invariant⊊validator gap turned into a datum.

See [`SCHEMA.md`](SCHEMA.md) and the worked examples in [`data/records/`](data/records).

## Layered honesty (read before citing)

Claims are scoped by `grain`. We do **not** call micro-level ablation deltas "research
taste." See [`docs/positioning.md`](docs/positioning.md).

| grain | source | may claim | must NOT claim |
|---|---|---|---|
| micro | ablation tables | component-level engineering negatives | research taste |
| meso | OpenReview + forward resolution | peer ex-ante judgment + downstream outcome | ground-truth direction merit |
| macro | prospective registration / curated | research-direction taste (the real target) | — |

## Quickstart

```bash
pip install -r requirements.txt
python validation/ci_validate.py     # quality gate (must be green to merge)
python validation/test_guards.py     # proves the gates reject bad data
python build/compile.py              # data/records/**.yaml -> dist/*.jsonl
```

## Register a bet

The macro layer accrues by calendar time — the clock starts when a direction is
registered, **before** its outcome is known. Two ways in:

- Open a [Register a bet](https://github.com/lania02/The-Bad-Idea-Dataset/issues/new?template=register-a-bet.yml)
  issue (the issue's creation time is the tamper-proof `ex_ante_timestamp`).
- Or PR a `bet-only` YAML directly — start from
  [`docs/templates/bet-only-template.yaml`](docs/templates/bet-only-template.yaml).

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for both paths.

## Status

M0 (spec freeze) + seed gold set; Phase 0 repo hygiene + prospective-registration
intake live. Build order, gates, and open decisions: [`DECISIONS.md`](DECISIONS.md).
Progress log: [`docs/progress/`](docs/progress).

## License

Two-layer structure:

- **Code** (`schema/`, `validation/`, `build/`, `ingestion/`): [Apache-2.0](LICENSE).
- **Data** (`data/`, compiled `dist/` artifacts): [CC-BY-4.0](LICENSE-data)
  (proposed, see DECISIONS #1).
