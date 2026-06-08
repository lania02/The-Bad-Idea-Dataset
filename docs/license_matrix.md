# Source license / redistribution matrix (G5)

`provenance.license_class` must be set per record. It is **not** a free-text boolean — it
is decided by this matrix, which says what may be redistributed from each source. Default
posture is **conservative** (DECISIONS.md #3): when unsure, `url-only`.

| `license_class` | what the dataset may contain | typical sources |
|---|---|---|
| `full-text` | verbatim source text may be redistributed | author's own prospective entries; CC-BY / CC0 / public-domain sources |
| `derived-only` | NO verbatim source text; only our paraphrased fields (hypothesis, rationale, mechanism) + a `source_url` | arXiv abstracts, papers under publisher copyright |
| `url-only` | only a `source_url` + structured labels; no source prose at all | sources whose ToS forbids redistribution of derived text |

## OpenReview (the case that forces this matrix)

Review text is **not** uniformly licensed. Before M4 we build a **venue × year** lookup:

| venue | years | review redistribution | resulting license_class |
|---|---|---|---|
| ICLR | 2018+ | open reviews, check per-venue CC tag | derived-only unless CC-BY confirmed |
| NeurIPS | (varies) | often not open / not redistributable | url-only |
| _..._ | | _populate before harvesting_ | |

Rule: **no OpenReview harvesting (M4) starts until this table is populated** for the venues
in scope. A record whose venue/year is absent from the table defaults to `url-only`.

## CI enforcement

`ci_validate.py` checks `license_class` is a known value. A future check (M4) will
cross-reference `provenance.source == openreview` against this matrix and reject records
whose venue/year is not whitelisted at the claimed class.
