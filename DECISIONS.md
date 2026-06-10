# Decisions (human, not agent)

These are the v0.3 §6 calls. The scaffold is built on the **author-suggested defaults** so
work isn't blocked; each is cheap to override. Change the value here, then grep the repo for
the marked spots.

| # | Decision | Options | **Applied default** | Where it bites |
|---|---|---|---|---|
| 1 | Data license | CC-BY-4.0 / CC0 | **CC-BY-4.0** | `LICENSE-data`, `build/compile.py` croissant, README |
| 2 | Resolution params | N years, M works | **N=3, M=2** | `docs/resolution_rule.md`; enforced in M4 |
| 3 | Source-license posture | conservative / permissive | **conservative** (url-only when unsure) | `docs/license_matrix.md` |
| 4 | Headline | "taste trainable" / "resource + boundary" | **resource + boundary** | `docs/positioning.md`, the paper |
| 5 | Strategic fork | A (ML wedge) / B (policy + sandbox) | **A — ML wedge** | `schema/taxonomy/domain.yaml` (locked to ML) |
| 6 | Project name | The File Drawer / Dead Ends / NULL | **The File Drawer** (codename *The Bad Idea*) | repo name, README, croissant |
| 7 | Hidden-test host | private GitHub / HF private | **undecided** — pick before M5 | `docs/data_architecture.md` |

## Pending decisions (Execution Plan v1.0, T0.4 — written, not executed)

| # | Decision | Suggested default | Trigger / where it bites |
|---|---|---|---|
| D-NEW-1 | git→HF canonical-distribution migration threshold | migrate when records > 10k **or** CI wall-time > 10 min | until then git stays canonical; HF (T2.5) is a mirror cut from git tags |
| D-NEW-2 | semantic-dedup embedding + threshold | `sentence-transformers` all-MiniLM-L6-v2 (local), cosine ≥ 0.92 → human review queue; FAISS index for ANN; G6: pair members exempt | implemented in T2.4; DoD = zero pairs falsely killed on gold set + 1k micro |

## Boundary you must confirm

Your **policy / governance failure data is NOT in this public repo.** This repo is
field-level ML/AI. Your private policy-index data stays your private moat. Confirm this
boundary — it is assumed throughout (`domain.yaml` lists `policy` as not-yet-in-scope).

## On the Phase-4 sandbox (fork B residue)

The v0.3 doc judged a policy-sandbox macro solution **domain-mismatched** (policy ≠ ML
research) and kept Phase 4 as a stub only. The sandbox idea survives as a *future* clean-
signal generator for the ML wedge (`docs/phase4_sandbox_stub.md`), not as the headline.
