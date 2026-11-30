---
title: remora_fin.services.forecast_service
---

# `remora_fin.services.forecast_service`

Forecast Service — AWS native forecast + local fallback strategies.

## Classes

- [`AWSCostExplorerNativeForecast`](AWSCostExplorerNativeForecast.md) — DEFAULT strategy: uses AWS native get_cost_forecast() API.
- [`ForecastService`](ForecastService.md) — Cost forecasting using AWS native API + local fallbacks.
- [`ForecastStrategy`](ForecastStrategy.md) — Base strategy for cost forecasting.
- [`MovingAverageForecast`](MovingAverageForecast.md) — FALLBACK: simple moving average.
