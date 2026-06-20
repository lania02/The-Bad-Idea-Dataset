# Can taste be learned from a corpus? — the discriminating experiment

> Status: experiment design (pre-registration of our own headline claim). Not yet run;
> depends on Phase 6 harness + the rolling post-cutoff test set.

This is the project's deepest open question (research note §5; the Sakana correspondence's
uncertainty #3): **is research taste learnable from negative examples, or is a model
information-theoretically bounded to *sharpening* what is already latent?** Most "self-
improving LLM" gains are sharpening — re-eliciting latent ability — which is upper-bounded
by what the model already contains. Genuine *acquisition* of a discriminative signal would
be a stronger result, and it is the only thing that would justify the corpus existing.

We refuse to assert the answer. We design an experiment that can be **wrong**.

## The instrument: one mechanism resolves uncertainties #2 and #3 at once

Contamination (#2) and learnability (#3) are the same problem viewed twice:

- If a model's pre-training already contains the historical outcomes, a benchmark asking
  "which past direction panned out" measures **memory**, not judgment — an overfit
  backtest capturing noise, not edge.
- The *only* clean signal of genuine acquisition is improvement on items the model
  **could not have memorized** — i.e. resolved strictly **after its knowledge cutoff**.

So the **rolling post-cutoff test set is simultaneously the contamination fix and the
learnability instrument.** And it has a natural feeder: Path A prospective registration
(`CONTRIBUTING.md`) — bets registered today resolve later, so they are post-cutoff *by
construction*. The registry is not just a moat; it is the measuring device.

## The confound a naive test misses

"Fine-tune on the corpus, test on post-cutoff pairs, observe a gain" is **not** evidence of
acquisition. Fine-tuning also teaches the *task format* (how to express a taste judgment in
the output schema) — that is sharpening of a latent ability, not new discriminative signal.
A real design must separate the two.

## Design (three arms, one held-out post-cutoff test set)

Test set `T_post`: pairs whose `resolution_timestamp` is strictly after every evaluated
model's cutoff (`docs/benchmark_tasks.md` contamination rule; labels in the private store).

| arm | training | isolates |
|---|---|---|
| **A. baseline** | none (zero-shot) | latent ability already in the model |
| **B. format control** | fine-tune on a **label-permuted** corpus (same pairs, scrambled which-side-won) | gain attributable to learning the *task format* only (sharpening) |
| **C. real** | fine-tune on the real File Drawer corpus | total gain |

Read-out on `T_post`:

- `C > B > A` → **genuine acquisition**: the real labels carried discriminative signal
  beyond format adaptation. The corpus teaches taste.
- `C ≈ B (> A)` → the gain is **format/sharpening**, not acquisition. Uncertainty #3 leans
  toward "bounded". We report this honestly — it is still a publishable, calibrated finding.

Reported **per grain** (P2): the micro layer may show acquisition of *engineering* negatives
while the macro layer — the only one that is research *taste* — stays at baseline. That
stratification is the result, not a footnote.

## Headline metric: sample efficiency, not accuracy

Per the Sakana thesis (progress from structured lessons-from-failure; ALE-Agent's win is a
**sample-efficiency** result), the headline is not raw accuracy but **marginal
discrimination gain per negative example**:

- learning curve: `T_post` accuracy vs number of training negatives, for arms B and C;
- the **plausible-near-miss premium**: slope on real ablation/competing-method pairs (G1)
  vs randomly-paired negatives — testing whether plausible near-misses carry more signal
  per sample in *this* domain (Hamdan & Yuret 2025; "Not All Negative Samples Are Equal").

A steeper C-curve than B-curve *is* the acquisition result, expressed as sample efficiency.

## Pre-registration discipline

This file is committed **before** the result, timestamped by git — the same ex-ante logic
the dataset itself enforces. We do not move these arms or the read-out rule after seeing
`T_post`. If we revise the design, the diff is part of the record.
