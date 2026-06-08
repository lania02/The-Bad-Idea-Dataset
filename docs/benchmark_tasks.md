# Benchmark tasks (M5)

Two tasks. Both are reported **per grain** (P2). The hidden test set lives in private
storage with labels stripped from the public repo (G4 — see `data_architecture.md`).

## Task 1 — Research-Judgment Discrimination

Given a **pair** (`data/pairs/*.yaml`): one validated direction + one near-miss negative
that diverge on a single axis, predict which member panned out.

- Input shown to the model: both `bet` blocks (hypothesis + ex_ante_rationale), with
  identifying citations/titles stripped (anti-memorization).
- Label: which `member_*` is the positive.
- This is the operational form of the note's core ML claim (Hamdan & Yuret 2025;
  "Not All Negative Samples Are Equal"): plausible near-misses force fine-grained
  discrimination. Pairs are real-matched only — never LLM-generated (G1).

## Task 2 — Outcome + Mechanism Prediction

Given a single `bet`, predict `resolution.outcome` and `failure_mechanism`.

## Baselines

- frontier LLM zero-shot
- small model, negative-aware fine-tune vs positive-only SFT
  (replicating the note's finding: negatives > positive-only, in this new domain)

## Contamination control (G2) — the validity command

The "which panned out" label is set by what got published/cited later, so a model with a
late knowledge cutoff may *recall* the answer instead of judging it.

- **Hard rule:** a pair may enter the **test** split only if
  `member.resolution_timestamp` is strictly after the evaluated model's training cutoff.
- Per model, we publish a **contamination audit** reporting the measured leakage rate, and
  we report scores **stratified by pre/post cutoff** — we never claim zero contamination,
  we measure it.
- Identifying strings (paper titles, author names, arXiv ids) are removed from test inputs
  ("fog of war").

## Reporting template

```
Task 1 accuracy, by grain × cutoff stratum:
              pre-cutoff   post-cutoff
  micro          .          .
  meso           .          .
  macro          .          .     <- the headline-relevant cell
```
