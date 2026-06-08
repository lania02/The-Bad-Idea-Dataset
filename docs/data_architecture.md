# Public bet / private label architecture (G4)

The benchmark needs a hidden test set, but the repo is open. Resolving that:

- **Public** (this repo, `data/records/`, `data/pairs/`): all `bet` blocks, and the full
  `resolution` for every record marked `split: train` or `split: unassigned`.
- **Private** (separate private store — private GitHub repo or HF private dataset,
  DECISIONS.md #6): the `resolution` labels for records marked `split: test`.

So "hidden test" does **not** mean the test *questions* are secret — they can be public
bets. It means the **answers (resolution labels) are withheld**. A model is scored by
submitting predictions; the private store holds ground truth.

## Mechanics (M5, build/make_splits.py — stubbed)

1. `compile.py` serializes all validated records as-is (no split logic).
2. `make_splits.py` (M5) partitions:
   - `low-quality-warning` records (abandoned / self-reported) never enter test.
   - test pairs must satisfy the contamination rule (`benchmark_tasks.md`).
   - for `split: test` records, the public artifact carries the `bet` but the
     `resolution` is redacted to a stub `{redacted: true}`; the full label is written only
     to the private store.
3. The leaderboard harness reads predictions, scores against the private labels, and
   publishes per-grain × per-cutoff numbers.

Until M5 lands, all seed records are `split: train` or `unassigned` and fully public.
