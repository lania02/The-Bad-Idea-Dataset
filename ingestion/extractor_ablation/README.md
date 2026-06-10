# Extractor A — ablation tables (Execution Plan Phase 1)

The micro-grain filling machine: arXiv papers → ablation tables → candidate
records + real-matched pairs. The only layer that scales fast, and the cleanest
pair source (best config in the same table = `member_positive`, G1).

## Pipeline stages

| stage | script | status |
|---|---|---|
| T1.1 corpus acquisition | `fetch_corpus.py` | **implemented (pilot-scale)** |
| T1.2 LaTeX table parser | `parse_tables.py` | not started |
| T1.3 LLM-assisted record generation | `generate_records.py` | not started |
| T1.4 pair construction | `build_pairs.py` | not started |
| T1.5 human spot-check + merge | (protocol, not code) | not started |

## Usage

```bash
# metadata-only dry run (no e-print downloads)
python ingestion/extractor_ablation/fetch_corpus.py --dry-run --max 10

# pilot fetch: 25 papers, cached + resumable
python ingestion/extractor_ablation/fetch_corpus.py --max 25
```

Scope (from the plan): cs.LG + cs.CL, 2022–2025, "ablation" in title/abstract.
Pilot 500 papers, then scale to 5,000.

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
