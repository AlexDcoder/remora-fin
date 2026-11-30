"""Forecast schemas — wrapping AWS native get_cost_forecast + local enhancements."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import cast

from pydantic import BaseModel, ConfigDict, Field, computed_field

from remora_fin.schemas.common import DateRange


class ForecastMetric(StrEnum):
    """Cost Explorer metrics supported by the forecasting API.

    Cost metrics represent different treatments of discounts and commitments;
    usage metrics represent quantities and must not be interpreted as currency.
    """

    UNBLENDED_COST = "UnblendedCost"
    BLENDED_COST = "BlendedCost"
    NET_UNBLENDED_COST = "NetUnblendedCost"
    AMORTIZED_COST = "AmortizedCost"
    NET_AMORTIZED_COST = "NetAmortizedCost"
    USAGE_QUANTITY = "UsageQuantity"
    NORMALIZED_USAGE_AMOUNT = "NormalizedUsageAmount"


class ForecastModel(StrEnum):
    """Identifier for the strategy that produced a forecast.

    The value is metadata for interpretation and comparison; it does not cause
    :class:`ForecastResult` to execute a model by itself.
    """

    AWS_NATIVE_ARIMA = "AWS_NATIVE_ARIMA"
    LINEAR_REGRESSION = "LinearRegression"
    MOVING_AVERAGE = "MovingAverage"
    SEASONAL_DECOMPOSITION = "SeasonalDecomposition"
    EXPONENTIAL_SMOOTHING = "ExponentialSmoothing"


class ForecastPoint(BaseModel):
    """One observation in a forecast time series.

    Attributes:
        date: Date represented by the point.
        predicted_cost: Non-negative central cost estimate.
        predicted_usage: Optional non-negative usage estimate.
        lower_bound: Lower confidence bound, when supplied by the model.
        upper_bound: Upper confidence bound, when supplied by the model.
        confidence_level: Confidence expressed from 0 to 1, or ``None``.
        is_predicted: ``True`` for forecast data and ``False`` for actual data.
    """

    model_config = ConfigDict(frozen=True)
    date: date
    predicted_cost: Decimal = Field(ge=0)
    predicted_usage: Decimal | None = Field(default=None, ge=0)
    lower_bound: Decimal | None = None
    upper_bound: Decimal | None = None
    confidence_level: float | None = Field(default=None, ge=0, le=1)
    is_predicted: bool = True


class ForecastResult(BaseModel):
    """Forecast series plus the context required to interpret it.

    Attributes:
        forecast_period: Date range covered by ``predictions``.
        actual_period: Historical training/comparison period, if known.
        metric: Cost Explorer metric represented by the values.
        granularity: Usually ``DAILY`` or ``MONTHLY``.
        predictions: Ordered central estimates and optional confidence bounds.
        group_by_type: AWS grouping type, or ``None`` for an aggregate result.
        group_by_key: AWS grouping key, or ``None`` for an aggregate result.
        grouped_predictions: Per-group series when a grouping was requested.
        model_used: Strategy responsible for the predictions.
        accuracy_score: Optional normalized score from 0 to 1.
        total_predicted_cost: Sum of all central cost estimates.
        prediction_count: Number of points in the aggregate series.
    """

    model_config = ConfigDict(frozen=True)
    forecast_period: DateRange
    actual_period: DateRange | None = None
    metric: ForecastMetric = ForecastMetric.UNBLENDED_COST
    granularity: str = "DAILY"
    predictions: list[ForecastPoint]
    group_by_type: str | None = None
    group_by_key: str | None = None
    grouped_predictions: dict[str, list[ForecastPoint]] | None = None
    model_used: ForecastModel = ForecastModel.AWS_NATIVE_ARIMA
    accuracy_score: float | None = Field(default=None, ge=0, le=1)

    @computed_field
    def total_predicted_cost(self) -> Decimal:
        return sum((p.predicted_cost for p in self.predictions), Decimal("0"))

    @computed_field
    def prediction_count(self) -> int:
        return len(self.predictions)


class VarianceAnalysis(BaseModel):
    """Error metrics comparing a forecast with actual costs.

    Attributes:
        mean_absolute_error: Mean absolute monetary difference.
        mean_absolute_percentage_error: Mean absolute percentage difference.
        root_mean_square_error: Root mean square monetary error.
        overestimated_periods: Points where forecast exceeded actual cost.
        underestimated_periods: Points where forecast was below actual cost.
        bias: Signed average tendency; positive and negative meanings depend on
            the comparison convention used by the service.
    """

    model_config = ConfigDict(frozen=True)
    mean_absolute_error: Decimal = Field(default=Decimal("0"), ge=0)
    mean_absolute_percentage_error: float = Field(default=0.0, ge=0)
    root_mean_square_error: Decimal = Field(default=Decimal("0"), ge=0)
    overestimated_periods: int = Field(default=0, ge=0)
    underestimated_periods: int = Field(default=0, ge=0)
    bias: float = 0.0


class ForecastComparison(BaseModel):
    """Forecast and actual aggregate joined with error metrics.

    Attributes:
        forecast: Original forecast result being evaluated.
        actuals_total: Non-negative realized cost over the comparison window.
        variance_analysis: Detailed error and bias metrics.
        overall_variance_pct: Forecast-minus-actual variance as a percentage;
            returns zero when ``actuals_total`` is zero.
    """

    model_config = ConfigDict(frozen=True)
    forecast: ForecastResult
    actuals_total: Decimal = Field(default=Decimal("0"), ge=0)
    variance_analysis: VarianceAnalysis

    @computed_field
    def overall_variance_pct(self) -> float:
        if self.actuals_total == 0:
            return 0.0
        total = cast(Decimal, self.forecast.total_predicted_cost)
        return float((total - self.actuals_total) / self.actuals_total * 100)
