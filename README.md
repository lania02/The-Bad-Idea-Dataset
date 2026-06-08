# The File Drawer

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

## Status

M0 (spec freeze) + seed gold set. Build order, gates, and open decisions:
[`DECISIONS.md`](DECISIONS.md).

Code: Apache-2.0 · Data: CC-BY-4.0 (proposed, see DECISIONS #1).
