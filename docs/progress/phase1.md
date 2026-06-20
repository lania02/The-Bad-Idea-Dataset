# Progress — Phase 1 core (ablation filling machine) + learnability design

Batch date: 2026-06-10 · Execution Plan v1.0, 守则 4 deliverable.

## Delivered

| task | deliverable | DoD status |
|---|---|---|
| T1.2 | `ingestion/extractor_ablation/parse_tables.py` — LaTeX `tabular`+caption parser, ablation detection, full-model row id, `.eprint` tar loader | green on fixture: 2 tables parsed, ablation flagged with precision (main-results table not flagged), columns/cells correct. Scale DoD (≥0.9 precision / ≥0.85 cell acc on 20 hand-labeled papers) pending a real pilot run |
| T1.3 | `generate_records.py` — full row → `validated` record, each ablation row → `failed` (`component-necessary`) record; **`verify_numeric_consistency` numeric guard** (执行守则 2); template generator (LLM pluggable) | green: 3 records/fixture pass schema; tampered value (99.9) rejected by guard. `rationale_source: paper-stated` + ex_ante=v1-date honesty applied |
| T1.4 | `build_pairs.py` — full=member_positive, each ablation=member_negative, `real-matched`/`ablation-table`, divergence = ablated component (G1) | green: 2 pairs/fixture validate; `test_guards` already rejects `llm-generated` construction |
| orchestrator | `run_extract.py` — parse→generate→guard→pairs→`staging/` (gitignored, pre-review); reads corpus manifest or single `.tex` | green end-to-end on fixture: 3 records + 2 pairs, 0 rejected |
| tests | `ingestion/extractor_ablation/tests/` (fixture + 17-check runner) wired into `ci.yml` | green (17/17), runs offline in CI |
| schema | `bet.rationale_source` field (+ guard tests); `component-necessary` failure mechanism; SCHEMA.md micro-layer note | green: `test_guards` 13/13 (was 11), gold set still valid |
| improvement | `docs/learnability_experiment.md` — sharpening-vs-acquisition 3-arm design + sample-efficiency headline (pre-registered) | written |

## Verification (all local, green)

```
extractor tests        17/17
test_guards            13/13
ci_validate            4 records valid
compile --dry-run      OK
```

## Open items (carry to next batch)

1. **Real pilot run (needs network + optional LLM key):** `fetch_corpus.py --max 500`
   then `run_extract.py --corpus ...`; measure T1.2 DoD on 20 hand-labeled papers; spot-check
   5% (T1.5) before promoting `staging/` → `data/records/`. Target ≥1,000 micro + ≥200 pairs.
2. **Parser hardening** before scale: PDF fallback stays out of scope (DECISIONS); on
   precision miss, apply the risk-register stop-loss (restrict to camera-ready tables).
   Per-metric direction (higher/lower better) is currently assumed higher-better.
3. **Jiaqi (carried from Phase 0):** branch protection on `main`; weekly ≥1 bet (T3.2).
4. Next: Phase 2 (T2.1 compile hardening → T2.2 splits + contamination report → T2.5 HF v0.1).
