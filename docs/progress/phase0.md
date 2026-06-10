# Progress — Phase 0 (+ Phase 3 intake, Phase 1 skeleton)

Batch date: 2026-06-10 · Execution Plan v1.0, 守则 4 deliverable.

## Delivered

| task | deliverable | DoD status |
|---|---|---|
| T0.1 | `LICENSE` (full Apache-2.0, replaces `LICENSE-code`); README two-layer license section + badges | pending GitHub render check after push (About area should show "Apache-2.0") |
| T0.2 | `CITATION.cff` (v0.1.0-dev, preferred-citation placeholder for the arXiv note) | pending "Cite this repository" button check after push |
| T0.3 | `.github/workflows/ci.yml` (validate → guards → compile `--dry-run`); `compile.py` grew `--dry-run` | workflow lands with this push; **branch protection is a manual step (Jiaqi, Settings → Branches)**; the deliberate-violation test PR is still to be filed |
| T0.4 | `DECISIONS.md` § Pending decisions: D-NEW-1 (git→HF threshold), D-NEW-2 (dedup embedding) | written, not executed — as specified |
| T3.1 | Issue forms `register-a-bet.yml` (label `bet-intake`) + `report-a-resolution.yml`; CONTRIBUTING links both paths | end-to-end test (issue → PR → merge) still to be run once templates are live |
| T3.3 | `validation/list_resolvable.py` (G3 calendar queue, N=3) | runs green; outputs "still in window" for the seed bet — empty candidate list is a pass at this stage |
| T1.1 | `ingestion/extractor_ablation/` skeleton: `fetch_corpus.py` (manifest, cache/resume, 3 s rate limit), stage README; `corpus/` gitignored | pilot fetch not yet run at scale; per-paper license resolution (OAI-PMH) is an explicit TODO gate before any full-text use |
| extra | `.github/PULL_REQUEST_TEMPLATE.md` (执行守则 checklist); `docs/templates/bet-only-template.yaml`; CI/license badges in README | — |

## Open items (carry to next batch)

1. **Jiaqi, this week:** enable branch protection on `main` (red CI = no merge).
2. **Jiaqi, weekly from now (T3.2):** ≥1 real bet-only record per week — start from
   `docs/templates/bet-only-template.yaml`; target ≥4 records by week 4.
3. File the deliberate-violation test PR to confirm CI blocks it (T0.3 DoD).
4. One end-to-end intake test: issue → converted YAML PR → merge (T3.1 DoD).
5. Next engineering batch: T1.2 LaTeX table parser (DoD: locate precision ≥ 0.9,
   cell accuracy ≥ 0.85 on 20 hand-labeled papers).
