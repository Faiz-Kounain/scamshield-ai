import re
from datetime import datetime
from itertools import product
from typing import Annotated, Literal, Self

from pydantic import Field, StrictBool, ValidationInfo, field_validator, model_validator

from scamshield.core.contracts import Contract, Message, RiskBand, Tactic, Version
from scamshield.core.cues import RULES_VERSION
from scamshield.core.masking import mask_text, unresolved_identifier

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
        if unresolved_identifier(masked):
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


class Intake(Contract):
    """Whole-file inventory, independent of which ingestion pass produced Gold."""

    inputs: Count
    rejected: Count
    replayed: Count


class GoldSnapshot(SyntheticManifest):
    schema_version: Literal["2"]
    classifier_mode: Literal["fixture", "production"]
    production_ready: StrictBool
    rules_version: Version
    selections: tuple[Selection, ...]
    # Earlier version 2 exports lack intake counts. Rebuild before serving them.
    intake: Intake | None = None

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
        if self.intake is not None:
            self.reconcile_inventory()
        return self

    def reconcile_inventory(self) -> None:
        rows = {(row.batch, row.band): row for row in self.selections}
        total = rows["all", "all"]
        if (
            self.intake is None
            or self.intake.inputs
            != (self.intake.rejected + self.intake.replayed + total.accepted)
            or total.distinct != total.new
        ):
            raise ValueError("Inconsistent inventory")
        for row in rows.values():
            if set(row.by_band) != set(RiskBand) or set(row.by_tactic) != set(Tactic):
                raise ValueError("Missing chart categories")
            if row.band == "all":
                self.check_categories(row, [rows[row.batch, band] for band in RiskBand])
            if row.batch == "all":
                self.check_categories(
                    row, [rows[batch, row.band] for batch in self.batches]
                )

    @staticmethod
    def check_categories(row: Selection, parts: list[Selection]) -> None:
        # Distinct templates can overlap across filters, unlike occurrence counts.
        if (
            not max(part.distinct for part in parts)
            <= row.distinct
            <= sum(part.distinct for part in parts)
        ):
            raise ValueError("Inconsistent template count")
        for category in ("by_tactic", "by_band"):
            for key, values in getattr(row, category).items():
                counts = [getattr(part, category)[key] for part in parts]
                if (
                    sum(c.new for c in counts) != values.new
                    or sum(c.repeats for c in counts) != values.repeats
                ):
                    raise ValueError("Inconsistent filtered chart")
