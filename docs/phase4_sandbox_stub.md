# Phase 4 — sandbox negative generation (STUB, planning only)

Not implemented. Recorded so the direction isn't lost.

## Idea

Attach a fast validator to a sandbox, let a model generate bold hypotheses, run them
through the validator, and record which fail → **synthetic negative examples**.

## Why it's the clean-signal quadrant

A simulator is the only place you get **clean attribution + high taste content at once**:
because you control the counterfactual, you know *why* a direction failed. Candidate
validators: an ABM / surrogate; a spectral stability condition ρ(J)<1 (HFJ) as a fast
structural invariant. Every such record is naturally a `passed_proxy_failed_real` source.

## Why it's a stub, not the headline (DECISIONS #5)

The v0.3 fork judged a **policy** sandbox domain-mismatched (policy ≠ ML research), so the
sandbox is repositioned as a *future* generator for the **ML wedge**, conditional on the
wedge proving out. It also, in principle, dissolves both barriers from the research note at
once (Robinson suppression of bold hypotheses + the file-drawer gap), but that claim is
deferred until there's a working ML-domain sandbox to demonstrate it.

## Gate

Do not start Phase 4 until M5 (benchmark) has shipped and the ML wedge result exists.
