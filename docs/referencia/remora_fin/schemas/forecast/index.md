---
title: remora_fin.schemas.forecast
---

# `remora_fin.schemas.forecast`

Forecast schemas — wrapping AWS native get_cost_forecast + local enhancements.

## Classes

- [`ForecastComparison`](ForecastComparison.md) — Forecast and actual aggregate joined with error metrics.
- [`ForecastMetric`](ForecastMetric.md) — Cost Explorer metrics supported by the forecasting API.
- [`ForecastModel`](ForecastModel.md) — Identifier for the strategy that produced a forecast.
- [`ForecastPoint`](ForecastPoint.md) — One observation in a forecast time series.
- [`ForecastResult`](ForecastResult.md) — Forecast series plus the context required to interpret it.
- [`VarianceAnalysis`](VarianceAnalysis.md) — Error metrics comparing a forecast with actual costs.
