"""Anomaly schemas — mapping to AWS Cost Explorer anomaly detection API."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator


class AnomalySeverity(StrEnum):
    """Operational severity derived from an anomaly's impact percentage.

    Values progress from ``low`` to ``critical``. Use
    :meth:`from_percentage` to apply the project's standard thresholds.
    """

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

    @classmethod
    def from_percentage(cls, pct: float) -> AnomalySeverity:
        if pct < 10:
            return cls.LOW
        if pct < 25:
            return cls.MEDIUM
        if pct < 50:
            return cls.HIGH
        return cls.CRITICAL


class AnomalyType(StrEnum):
    """Classification describing the observed cost behavior.

    ``UNKNOWN`` is used when the available AWS evidence is insufficient to
    distinguish a spike, a new service, or a seasonal event.
    """

    SPIKE = "spike"
    NEW_SERVICE = "new_service"
    SEASONAL = "seasonal"
    UNKNOWN = "unknown"


class AnomalyFeedback(StrEnum):
    """Feedback values accepted by AWS Cost Anomaly Detection.

    ``YES`` confirms an anomaly, ``NO`` rejects it, and
    ``PLANNED_ACTIVITY`` identifies an expected business event.
    """

    YES = "YES"
    NO = "NO"
    PLANNED_ACTIVITY = "PLANNED_ACTIVITY"


class AnomalyRootCause(BaseModel):
    """One AWS dimension contributing to an anomaly.

    Attributes:
        service: AWS display name of the contributing service.
        region: AWS region when returned by Cost Explorer; otherwise ``None``.
        linked_account: Payer-linked account identifier, if available.
        linked_account_name: Friendly linked-account name, if available.
        usage_type: AWS usage type associated with the contribution.
        contribution: Monetary contribution attributed to this cause.
    """

    model_config = ConfigDict(frozen=True)
    service: str
    region: str | None = None
    linked_account: str | None = None
    linked_account_name: str | None = None
    usage_type: str | None = None
    contribution: Decimal = Field(default=Decimal("0"))


class AnomalyScore(BaseModel):
    """AWS anomaly scores for the event.

    Attributes:
        max_score: Highest score reached during the anomaly window.
        current_score: Score in the most recent observation.
    """

    model_config = ConfigDict(frozen=True)
    max_score: float
    current_score: float


class AnomalyImpact(BaseModel):
    """Observed and expected financial values for an anomaly.

    Attributes:
        max_impact: Highest impact observed in a single interval.
        total_impact: Accumulated impact reported by AWS.
        total_actual_spend: Actual spend during the anomaly window.
        total_expected_spend: Baseline spend expected by the AWS model.
        total_impact_percentage: Non-negative percentage impact reported by AWS.
    """

    model_config = ConfigDict(frozen=True)
    max_impact: Decimal = Field(default=Decimal("0"))
    total_impact: Decimal = Field(default=Decimal("0"))
    total_actual_spend: Decimal = Field(default=Decimal("0"))
    total_expected_spend: Decimal = Field(default=Decimal("0"))
    total_impact_percentage: float = Field(default=0.0, ge=0)


class Anomaly(BaseModel):
    """Normalized Cost Explorer anomaly with evidence and classification.

    Attributes:
        id: Non-empty AWS anomaly identifier.
        monitor_arn: ARN of the Cost Anomaly monitor that detected the event.
        start_date: First date in the anomaly window.
        end_date: Last known date, or ``None`` while the event is open.
        dimension_value: Primary dimension value reported by AWS.
        root_causes: Ranked evidence dimensions; may be empty.
        score: Current and maximum AWS anomaly scores.
        impact: Actual, expected, and impact amounts.
        feedback: Operator feedback sent to AWS, if any.
        severity: Operational severity used by Remora-Fin.
        anomaly_type: Behavioral classification; defaults to ``UNKNOWN``.
        is_recurring: Whether equivalent evidence was observed repeatedly.
        variance_percentage: Actual-versus-expected difference in percent.
        top_root_cause: Service with the greatest contribution, or ``None``.
    """

    model_config = ConfigDict(frozen=True)
    id: str
    monitor_arn: str
    start_date: date
    end_date: date | None = None
    dimension_value: str
    root_causes: list[AnomalyRootCause] = Field(default_factory=list)
    score: AnomalyScore
    impact: AnomalyImpact
    feedback: AnomalyFeedback | None = None
    severity: AnomalySeverity
    anomaly_type: AnomalyType = AnomalyType.UNKNOWN
    is_recurring: bool = False

    @computed_field
    def variance_percentage(self) -> float:
        if self.impact.total_expected_spend == 0:
            return 0.0
        return float(
            (self.impact.total_actual_spend - self.impact.total_expected_spend) / self.impact.total_expected_spend * 100
        )

    @computed_field
    def top_root_cause(self) -> str | None:
        if not self.root_causes:
            return None
        return max(self.root_causes, key=lambda rc: rc.contribution).service

    @field_validator("id")
    @classmethod
    def _validate_id(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Anomaly ID cannot be empty")
        return v


class AnomalyReport(BaseModel):
    """Aggregated anomaly result for one analysis window.

    Attributes:
        total_anomalies: Number of events in ``anomalies``.
        by_severity: Counts grouped by :class:`AnomalySeverity`.
        by_type: Counts grouped by :class:`AnomalyType`.
        total_actual_impact: Aggregated actual financial impact.
        total_expected_without_anomalies: Aggregated baseline without anomalies.
        anomalies: Individual normalized events.
        generated_at: Local timestamp at which the report was assembled.
        net_financial_impact: Difference between actual and expected totals.
    """

    model_config = ConfigDict(frozen=True)
    total_anomalies: int = Field(ge=0)
    by_severity: dict[AnomalySeverity, int] = Field(default_factory=dict)
    by_type: dict[AnomalyType, int] = Field(default_factory=dict)
    total_actual_impact: Decimal = Field(default=Decimal("0"))
    total_expected_without_anomalies: Decimal = Field(default=Decimal("0"))
    anomalies: list[Anomaly] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.now)

    @computed_field
    def net_financial_impact(self) -> Decimal:
        return self.total_actual_impact - self.total_expected_without_anomalies
