# Positioning & layered framing (P2 / G2)

This file is **binding on the README and any paper**: headline claims may not exceed what
the grain layer supports. Overclaiming "research taste" on micro data is the single fastest
way to lose the project's credibility, so it is forbidden in writing here.

## Claim ladder

| grain | data source | claim you MAY make | claim you may NOT make |
|---|---|---|---|
| micro | ablation tables (same-paper controlled comparisons) | "component-level engineering negatives; verified, plausible near-misses at scale" | ❌ "research taste" — these are local, not direction-level |
| meso | OpenReview rejected + forward resolution | "peer ex-ante judgment paired with a downstream resolution" | ❌ "ground-truth direction merit" — peer review is a noisy proxy validator, not an invariant |
| macro | prospective registration / curated dead-ends | "research-direction taste" — the project's actual target | — |

Benchmark results are **reported per grain** (never pooled into one headline number), so a
large micro layer cannot mask a thin macro layer.

## Headline reframe (DECISIONS.md #4)

Per the v0.3 strategic fork, the headline is **repositioned**:

- ❌ Do **not** lead with "we prove research taste is trainable." The macro layer is the
  only one that could support that, and it is the scarcest — claiming it on current volume
  invites a power objection we cannot answer.
- ✅ Lead with: **"we operationalize and release the first negative-research-example
  resource for ML, with calibrated boundaries on what each layer supports."**

This mirrors how durable dataset/benchmark papers land: the contribution is the *resource +
honest boundary*, with the capability result framed as a calibrated, layer-scoped finding
rather than the thesis. Trainability becomes an open invitation to the community, not a
claim the release has to carry.

## The unresolved bet to name up front

P2 (honesty) is in tension with a publishable capability claim: the layer that could
support "taste" (macro) is the hardest to scale in the near term. The reframe above is how
we resolve it — by not betting the release on that claim. If a future version does push the
macro capability claim, it must first pass a statistical-power check, not just a schema check.
