# Schema (human-readable)

Authoritative machine specs: [`schema/record.schema.json`](schema/record.schema.json),
[`schema/pair.schema.json`](schema/pair.schema.json). Runnable validator:
[`schema/models.py`](schema/models.py). This page explains the fields and the rules CI
enforces.

## Record

A record is one **checked research judgment**. Two states:

- `bet-only` — has a `bet`, no `resolution`. Used for prospective registration and for
  OpenReview entries whose outcome is not yet established.
- `resolved` — has both `bet` and `resolution`.

### `bet` (always required)

| field | notes |
|---|---|
| `hypothesis` | the research direction / claim |
| `ex_ante_rationale` | **why it looked right at the time** — the taste signal; must be ex-ante |
| `ex_ante_timestamp` | ISO date the bet was formed (defeats hindsight) |
| `plausibility` | 1–5, how reasonable it looked then |
| `difficulty` | 1–5 |

### `resolution` (required iff `resolved`)

| field | notes |
|---|---|
| `outcome` | `failed`/`null-result`/`superseded`/`dead-end`/`abandoned`/`refuted` (negative) or `validated` (positive) |
| `verification_basis` | how we KNOW — `proven-impossible` … `self-reported-abandoned`; **required for negatives** |
| `attribution_confidence` | `high`/`medium`/`low` — failure due to the *direction* vs execution/luck/timing; **required for negatives** (P4) |
| `failure_mechanism` | ≥1 from `taxonomy/failure_mechanism.yaml`; **required for negatives** |
| `passed_proxy_failed_real` | bool — passed a fast proxy, failed the slow real target |
| `evidence` | ≥1 `{type, ref, note}` |
| `resolution_timestamp` | ISO date; must be ≥ `ex_ante_timestamp` |
| `resolver` | `harvested`/`manual`/`forward-linked`/`community` |

Positive (`validated`) records are intentionally **lightweight** — they are pair context,
not the object of study, so they require only `evidence`.

### top-level

`id` (`fd-YYYY-NNNNNN`), `schema_version`, `grain` (micro/meso/macro), `domain`,
`subfield`, `status`, `split` (train/test/unassigned), `near_miss_pair`, `tags`,
`provenance` (`source`, `source_url`, `extractor`, `license_class`, `collected_at`),
`anonymization` (`status`, `named_consent`).

## Pair (G1)

A curated benchmark item: `member_positive` + `member_negative` (record ids) that diverge
on one axis. Rules CI enforces:

- `construction.method` must be `real-matched` — **LLM-generated counterfactuals are
  rejected** (anti mode-collapse contamination).
- `genuine_near_miss.both_ex_ante_plausible` must be `true` (else it is not a taste item).
- `member_positive` must resolve to a positive outcome; `member_negative` to a negative one.

## Rules CI enforces (validation/ci_validate.py)

1. structural validation (pydantic) · 2. status-conditional required fields ·
3. controlled-vocabulary membership · 4. abandonment → low-quality-warning ·
5. pair integrity & polarity · 6. duplicate ids. Adversarial proof the gates bite:
[`validation/test_guards.py`](validation/test_guards.py).
