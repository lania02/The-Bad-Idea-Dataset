# Extractor A — ablation tables (Execution Plan Phase 1)

The micro-grain filling machine: arXiv papers → ablation tables → candidate
records + real-matched pairs. The only layer that scales fast, and the cleanest
pair source (best config in the same table = `member_positive`, G1).

## Pipeline stages

| stage | script | status |
|---|---|---|
| T1.1 corpus acquisition | `fetch_corpus.py` | **implemented (pilot-scale)** |
| T1.2 LaTeX table parser | `parse_tables.py` | **implemented** |
| T1.3 record generation + numeric guard | `generate_records.py` | **implemented (template generator; LLM pluggable)** |
| T1.4 pair construction | `build_pairs.py` | **implemented** |
| orchestrator (parse→generate→pairs→staging) | `run_extract.py` | **implemented** |
| offline tests (DoD fixture) | `tests/run_tests.py` | **implemented (17 checks, in CI)** |
| T1.5 human spot-check + merge | (protocol, not code) | not started |

## Usage

```bash
# 1) acquire corpus (cached + resumable; corpus/ is gitignored)
python ingestion/extractor_ablation/fetch_corpus.py --dry-run --max 10
python ingestion/extractor_ablation/fetch_corpus.py --max 25

# 2) extract candidate records + pairs into staging/ (also gitignored, pre-review)
#    a) from a fetched corpus dir:
python ingestion/extractor_ablation/run_extract.py --corpus ingestion/extractor_ablation/corpus
#    b) from a single .tex (paper meta via flags) — used by the tests:
python ingestion/extractor_ablation/run_extract.py \
    --input ingestion/extractor_ablation/tests/fixtures/sample_paper.tex \
    --arxiv-id 2301.00001 --published 2023-01-02 --system "our model"

# 3) offline tests (no network / LLM)
python ingestion/extractor_ablation/tests/run_tests.py
```

Output: per ablation table, the full configuration becomes one `validated` (positive)
record and each ablation row a `failed` (negative) record + a `real-matched` pair; every
candidate is schema-validated and numeric-guarded before landing in `staging/`. The
T1.5 spot-check promotes candidates into `data/records/`.

Scope (from the plan): cs.LG + cs.CL, 2022–2025, "ablation" in title/abstract.
Pilot 500 papers, then scale to 5,000. The parser targets well-formed `tabular` tables and
assumes higher-is-better for the implicit full-model fallback (explicit "Full"/"Ours"
labels are preferred; see the risk register's stop-loss).

## Hard rules (执行守则)

1. **Numeric fields are never LLM-generated** — every metric value must equal a
   parsed table cell exactly (post-hoc check rejects mismatches). T1.3 only
   reorganizes information.
2. **License posture is conservative (G5/D3):** `corpus/` is a local cache and is
   gitignored — full text is never committed or redistributed. Per-paper license
   must be resolved (arXiv OAI-PMH) before any full-text field enters a record;
   until then records carry derived fields + URL only.
3. `ex_ante_timestamp` for micro records = paper v1 submission date, and
   `rationale_source: paper-stated` — an honest approximation, not a true
   prospective timestamp (see SCHEMA.md micro-layer note).
4. Everything that lands in `data/records/` goes through CI; merges happen in
   batches with ≥5% human spot-checks (T1.5).
