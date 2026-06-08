# Ethics (P6)

This dataset records research **failures**. Attaching failure to people is reputationally
sensitive, so:

## Attribution & anonymization

- Default `anonymization.status` is `anonymized` or `not-applicable`. A record may name an
  individual only with `named_consent: true` (`named-with-consent`).
- Micro/meso records derived from **public artifacts** (published papers, open reviews)
  describe the *direction*, not a person's competence. We frame failures as properties of
  ideas, not researchers.
- Macro records that would attribute a dead-end to a specific named person require **opt-in**.

## Sources & licensing

- We respect arXiv and OpenReview terms; redistribution is governed by
  [`docs/license_matrix.md`](docs/license_matrix.md). When unsure: `url-only`.

## Survivorship bias (stated, not hidden)

Published failures are **not** a representative sample of all failures (file-drawer bias
operates even on the failures we can see). The datasheet states this; we never claim the
corpus is representative.

## What this dataset is not for

Not a tool for ranking or evaluating individual researchers, hiring, or any
person-level judgment. It is a substrate for studying which *ideas* pan out.
