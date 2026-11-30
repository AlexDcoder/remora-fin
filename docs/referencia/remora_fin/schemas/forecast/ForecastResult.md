---
title: ForecastResult
---

# ForecastResult

`remora_fin.schemas.forecast.ForecastResult`

Forecast series plus the context required to interpret it.

<div class="api-signature">

```python
class remora_fin.schemas.forecast.ForecastResult(forecast_period: DateRange, actual_period: DateRange | None = None, metric: ForecastMetric = ForecastMetric.UNBLENDED_COST, granularity: str = 'DAILY', predictions: list[ForecastPoint], group_by_type: str | None = None, group_by_key: str | None = None, grouped_predictions: dict[str, list[ForecastPoint]] | None = None, model_used: ForecastModel = ForecastModel.AWS_NATIVE_ARIMA, accuracy_score: float | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `forecast_period` | `DateRange` | `obrigatório` | Date range covered by ``predictions``. |
| `actual_period` | `DateRange \| None` | `None` | Historical training/comparison period, if known. |
| `metric` | `ForecastMetric` | `ForecastMetric.UNBLENDED_COST` | Cost Explorer metric represented by the values. |
| `granularity` | `str` | `'DAILY'` | Usually ``DAILY`` or ``MONTHLY``. |
| `predictions` | `list[ForecastPoint]` | `obrigatório` | Ordered central estimates and optional confidence bounds. |
| `group_by_type` | `str \| None` | `None` | AWS grouping type, or ``None`` for an aggregate result. |
| `group_by_key` | `str \| None` | `None` | AWS grouping key, or ``None`` for an aggregate result. |
| `grouped_predictions` | `dict[str, list[ForecastPoint]] \| None` | `None` | Per-group series when a grouping was requested. |
| `model_used` | `ForecastModel` | `ForecastModel.AWS_NATIVE_ARIMA` | Strategy responsible for the predictions. |
| `accuracy_score` | `float \| None` | `None` | Optional normalized score from 0 to 1. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.forecast.ForecastResult
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
