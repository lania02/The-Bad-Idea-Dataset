"""Runnable mirror of record.schema.json / pair.schema.json (pydantic v2).

The JSON Schema files are the authoritative declarative spec; this module is what
CI actually executes (jsonschema is an optional dep, pydantic is not). Keep the two
in sync — any field added here must be added there.

Cross-field rules encoded here (not expressible in plain JSON Schema):
  - status bet-only  => resolution MUST be absent
  - status resolved  => resolution MUST be present
  - negative outcome => verification_basis + attribution_confidence + failure_mechanism required
  - positive outcome => lightweight (evidence only); it is pair context, not the object of study
  - outcome abandoned => verification_basis must be self-reported-abandoned  (P4)
  - ex_ante_timestamp <= resolution_timestamp                                 (no hindsight inversion)
"""
from __future__ import annotations

import datetime as _dt
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

GRAINS = {"micro", "meso", "macro"}
STATUSES = {"bet-only", "resolved"}
SPLITS = {"train", "test", "unassigned"}
NEGATIVE_OUTCOMES = {"failed", "null-result", "superseded", "dead-end", "abandoned", "refuted"}
POSITIVE_OUTCOMES = {"validated"}
ALL_OUTCOMES = NEGATIVE_OUTCOMES | POSITIVE_OUTCOMES
RESOLVERS = {"harvested", "manual", "forward-linked", "community"}
SOURCES = {"literature", "openreview", "ablation-table", "null-results", "prospective", "community"}
LICENSE_CLASSES = {"full-text", "derived-only", "url-only"}
ANON_STATUSES = {"anonymized", "named-with-consent", "not-applicable"}
# Honest provenance of the ex-ante rationale. paper-stated = lifted from the paper's
# own motivation (micro/ablation layer) — an author's after-the-fact framing, NOT a true
# prospective record; independent-prospective = registered before the outcome was known
# (the only true ex-ante); reviewer-articulated = drawn from a peer review (meso).
RATIONALE_SOURCES = {"paper-stated", "independent-prospective", "reviewer-articulated"}

ID_RE = r"^fd-\d{4}-\d{6}$"
PAIR_RE = r"^pr-\d{4}-\d{6}$"


def _parse_date(s: str) -> _dt.date:
    return _dt.date.fromisoformat(s)


class Bet(BaseModel):
    model_config = ConfigDict(extra="forbid")
    hypothesis: str
    ex_ante_rationale: str
    ex_ante_timestamp: str
    plausibility: int
    difficulty: int
    rationale_source: Optional[str] = None  # paper-stated | independent-prospective | reviewer-articulated

    @field_validator("plausibility", "difficulty")
    @classmethod
    def _one_to_five(cls, v: int) -> int:
        if not 1 <= v <= 5:
            raise ValueError("must be in 1..5")
        return v

    @field_validator("ex_ante_timestamp")
    @classmethod
    def _iso(cls, v: str) -> str:
        _parse_date(v)
        return v

    @field_validator("rationale_source")
    @classmethod
    def _rationale_source(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in RATIONALE_SOURCES:
            raise ValueError(f"rationale_source must be one of {sorted(RATIONALE_SOURCES)}")
        return v


class Evidence(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: str
    ref: str
    note: Optional[str] = None


class Resolution(BaseModel):
    model_config = ConfigDict(extra="forbid")
    outcome: str
    verification_basis: Optional[str] = None
    attribution_confidence: Optional[str] = None
    failure_mechanism: Optional[List[str]] = None
    passed_proxy_failed_real: bool = False
    evidence: List[Evidence]
    resolution_timestamp: str
    resolver: str

    @field_validator("outcome")
    @classmethod
    def _outcome_known(cls, v: str) -> str:
        if v not in ALL_OUTCOMES:
            raise ValueError(f"unknown outcome {v!r}")
        return v

    @field_validator("resolver")
    @classmethod
    def _resolver_known(cls, v: str) -> str:
        if v not in RESOLVERS:
            raise ValueError(f"unknown resolver {v!r}")
        return v

    @field_validator("resolution_timestamp")
    @classmethod
    def _iso(cls, v: str) -> str:
        _parse_date(v)
        return v

    @model_validator(mode="after")
    def _polarity_rules(self) -> "Resolution":
        if self.outcome in NEGATIVE_OUTCOMES:
            missing = [
                f for f in ("verification_basis", "attribution_confidence", "failure_mechanism")
                if getattr(self, f) in (None, [])
            ]
            if missing:
                raise ValueError(f"negative outcome requires {missing}")
            if self.attribution_confidence not in {"high", "medium", "low"}:
                raise ValueError("attribution_confidence must be high|medium|low")
        if self.outcome == "abandoned" and self.verification_basis != "self-reported-abandoned":
            raise ValueError("outcome=abandoned requires verification_basis=self-reported-abandoned")
        return self


class Provenance(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source: str
    source_url: Optional[str] = None
    extractor: str
    license_class: str
    collected_at: str

    @field_validator("source")
    @classmethod
    def _source_known(cls, v: str) -> str:
        if v not in SOURCES:
            raise ValueError(f"unknown source {v!r}")
        return v

    @field_validator("license_class")
    @classmethod
    def _lic_known(cls, v: str) -> str:
        if v not in LICENSE_CLASSES:
            raise ValueError(f"unknown license_class {v!r}")
        return v


class Anonymization(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: str
    named_consent: bool

    @field_validator("status")
    @classmethod
    def _anon_known(cls, v: str) -> str:
        if v not in ANON_STATUSES:
            raise ValueError(f"unknown anonymization status {v!r}")
        return v


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    schema_version: str
    grain: str
    domain: str
    subfield: Optional[str] = None
    status: str
    split: str = "unassigned"
    near_miss_pair: Optional[str] = None
    tags: Optional[List[str]] = None
    bet: Bet
    resolution: Optional[Resolution] = None
    provenance: Provenance
    anonymization: Anonymization

    @field_validator("id")
    @classmethod
    def _id_fmt(cls, v: str) -> str:
        import re
        if not re.match(ID_RE, v):
            raise ValueError(f"id must match {ID_RE}")
        return v

    @field_validator("grain")
    @classmethod
    def _grain(cls, v: str) -> str:
        if v not in GRAINS:
            raise ValueError(f"grain must be one of {sorted(GRAINS)}")
        return v

    @field_validator("status")
    @classmethod
    def _status(cls, v: str) -> str:
        if v not in STATUSES:
            raise ValueError(f"status must be one of {sorted(STATUSES)}")
        return v

    @field_validator("split")
    @classmethod
    def _split(cls, v: str) -> str:
        if v not in SPLITS:
            raise ValueError(f"split must be one of {sorted(SPLITS)}")
        return v

    @model_validator(mode="after")
    def _status_rules(self) -> "Record":
        if self.status == "bet-only" and self.resolution is not None:
            raise ValueError("status=bet-only must not carry a resolution block")
        if self.status == "resolved" and self.resolution is None:
            raise ValueError("status=resolved must carry a resolution block")
        if self.resolution is not None:
            if _parse_date(self.bet.ex_ante_timestamp) > _parse_date(self.resolution.resolution_timestamp):
                raise ValueError("ex_ante_timestamp must be <= resolution_timestamp")
        return self

    def is_negative(self) -> bool:
        return self.resolution is not None and self.resolution.outcome in NEGATIVE_OUTCOMES

    def is_positive(self) -> bool:
        return self.resolution is not None and self.resolution.outcome in POSITIVE_OUTCOMES

    def low_quality_warning(self) -> bool:
        """abandoned / self-reported is kept but flagged (build can isolate from test)."""
        if self.resolution is None:
            return False
        return (
            self.resolution.outcome == "abandoned"
            or self.resolution.verification_basis == "self-reported-abandoned"
        )


class GenuineNearMiss(BaseModel):
    model_config = ConfigDict(extra="forbid")
    both_ex_ante_plausible: bool
    difference_minimized: bool
    divergence_axis: str

    @field_validator("both_ex_ante_plausible")
    @classmethod
    def _must_be_true(cls, v: bool) -> bool:
        if v is not True:
            raise ValueError("both members must be ex-ante plausible, else it is not a taste item")
        return v


class Construction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    method: str
    source: str
    provenance_url: Optional[str] = None

    @field_validator("method")
    @classmethod
    def _real_matched_only(cls, v: str) -> str:
        if v != "real-matched":
            raise ValueError("construction.method must be 'real-matched' (llm-generated forbidden)")
        return v

    @field_validator("source")
    @classmethod
    def _source(cls, v: str) -> str:
        ok = {"ablation-table", "competing-methods", "sandbox", "null-results"}
        if v not in ok:
            raise ValueError(f"construction.source must be one of {sorted(ok)}")
        return v


class Pair(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pair_id: str
    schema_version: str
    member_positive: str
    member_negative: str
    grain: str
    domain: str
    genuine_near_miss: GenuineNearMiss
    construction: Construction

    @field_validator("pair_id")
    @classmethod
    def _pid(cls, v: str) -> str:
        import re
        if not re.match(PAIR_RE, v):
            raise ValueError(f"pair_id must match {PAIR_RE}")
        return v

    @field_validator("member_positive", "member_negative")
    @classmethod
    def _member_fmt(cls, v: str) -> str:
        import re
        if not re.match(ID_RE, v):
            raise ValueError(f"member id must match {ID_RE}")
        return v
