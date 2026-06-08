# Datasheet — The File Drawer

Following Gebru et al., *Datasheets for Datasets*. This is a living document; numbers refer
to the seed M0 release.

## Motivation

- **Purpose.** Provide the missing substrate for studying / training research taste in
  ML/AI: a structured record of *checked research judgments*, especially negative ones.
- **Why it doesn't exist already.** The file-drawer problem — failed directions are rarely
  published in a usable, outcome-linked, machine-readable form.

## Composition

- A unit is a **record** (a `bet`, optionally `resolved`) or a **pair** (one validated +
  one near-miss negative). Seed release: 4 records (3 resolved, 1 bet-only), 1 pair.
- `grain` ∈ {micro, meso, macro}; `domain` is locked to `machine-learning` (Fork A).
- Known **sampling bias**: only failures that surfaced in public artifacts are present;
  this is **not** a representative sample of all failures. Do not treat counts as base rates.

## Collection

- Sources: literature (manual seed); planned — ablation tables (micro), null-results /
  registered reports (meso), OpenReview + forward-resolution (meso). See `docs/`.
- Each record carries `provenance` (source, url, extractor, license_class, collected_at).
- Resolution follows a falsifiable rule (`docs/resolution_rule.md`), not annotator vibe.

## Preprocessing / labeling

- Controlled vocabularies in `schema/taxonomy/`. Negative outcomes require
  `verification_basis` + `attribution_confidence` + `failure_mechanism`.
- CI (`validation/ci_validate.py`) enforces schema, vocab, and integrity on every change.

## Uses

- Intended: the two benchmark tasks in `docs/benchmark_tasks.md`, reported per grain with a
  contamination audit.
- Out of scope / discouraged: ranking individual researchers; treating peer-rejection as
  ground truth; pooling grains into one headline number.

## Distribution & maintenance

- Code: Apache-2.0. Data: CC-BY-4.0 (proposed). Hosting: HuggingFace Datasets (planned).
- Test-set labels are withheld in private storage (`docs/data_architecture.md`).

## Limitations (read before citing)

- Macro layer is the thinnest and the only one that could support a "taste" claim — we do
  not lead with that claim (see `docs/positioning.md`).
- Forward-resolution depends on elapsed time; recent directions stay `bet-only` by design.
