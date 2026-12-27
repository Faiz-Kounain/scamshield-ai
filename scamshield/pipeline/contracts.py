import re
from datetime import datetime
from itertools import product
from typing import Annotated, Literal, Self

from pydantic import Field, StrictBool, ValidationInfo, field_validator, model_validator

from scamshield.core.contracts import Contract, Message, RiskBand, Tactic, Version
from scamshield.core.cues import RULES_VERSION
from scamshield.core.masking import mask_text

BatchId = Annotated[str, Field(pattern=r"^demo-[0-9]{2}$")]
SourceId = Annotated[str, Field(pattern=r"^syn-[0-9]{3,8}$")]
Count = Annotated[int, Field(strict=True, ge=0)]


class SyntheticManifest(Contract):
    synthetic: StrictBool
    batches: tuple[BatchId, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_manifest(self) -> Self:
        if not self.synthetic or len(set(self.batches)) != len(self.batches):
            raise ValueError("Expected unique synthetic batches")
        return self


class SyntheticRecord(Contract):
    source_id: SourceId
    batch_id: BatchId
    event_at: datetime
    text: Message = Field(repr=False)

    @field_validator("batch_id")
    @classmethod
    def match_batch(cls, value: str, info: ValidationInfo) -> str:
        if not info.context or value != info.context.get("batch_id"):
            raise ValueError("Expected batch from manifest")
        return value

    @field_validator("event_at", mode="before")
    @classmethod
    def utc_only(cls, value: object) -> datetime:
        if not isinstance(value, str) or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|\+00:00)",
            value,
        ):
            raise ValueError("Expected UTC timestamp")
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            raise ValueError("Invalid timestamp") from None

    @field_validator("text")
    @classmethod
    def mask_before_storage(cls, value: str) -> str:
        masked = mask_text(value)
        if re.search(r"@|\d{4,}", masked):
            raise ValueError("Unresolved identifier")
        return masked


class Occurrences(Contract):
    new: Count
    repeats: Count


class Selection(Occurrences):
    batch: BatchId | Literal["all"]
    band: RiskBand | Literal["all"]
    accepted: Count
    distinct: Count
    by_tactic: dict[Tactic, Occurrences]
    by_band: dict[RiskBand, Occurrences]

    @model_validator(mode="after")
    def reconcile(self) -> Self:
        if (
            self.accepted != self.new + self.repeats
            or not self.new <= self.distinct <= self.accepted
        ):
            raise ValueError("Invalid selection totals")
        if bool(self.accepted) != bool(self.distinct):
            raise ValueError("Invalid distinct count")
        for chart in (self.by_band, self.by_tactic):
            if (
                sum(v.new for v in chart.values()) != self.new
                or sum(v.repeats for v in chart.values()) != self.repeats
            ):
                raise ValueError("Chart totals differ")
        if self.band != "all" and any(
            key != self.band and (v.new or v.repeats) for key, v in self.by_band.items()
        ):
            raise ValueError("Unexpected risk band")
        return self


class GoldSnapshot(SyntheticManifest):
    schema_version: Literal["2"]
    classifier_mode: Literal["fixture", "production"]
    production_ready: StrictBool
    rules_version: Version
    selections: tuple[Selection, ...]

    @model_validator(mode="after")
    def complete_filters(self) -> Self:
        production = self.classifier_mode == "production"
        if production != self.production_ready or production != (
            self.rules_version == RULES_VERSION
        ):
            raise ValueError("Incompatible classifier and snapshot")
        expected = set(product(("all", *self.batches), ("all", *RiskBand)))
        keys = {(row.batch, row.band) for row in self.selections}
        if keys != expected or len(keys) != len(self.selections):
            raise ValueError("Expected one summary per filter combination")
        return self
