---
title: ForecastPoint
---

# ForecastPoint

`remora_fin.schemas.forecast.ForecastPoint`

One observation in a forecast time series.

<div class="api-signature">

```python
class remora_fin.schemas.forecast.ForecastPoint(date: date, predicted_cost: Decimal, predicted_usage: Decimal | None = None, lower_bound: Decimal | None = None, upper_bound: Decimal | None = None, confidence_level: float | None = None, is_predicted: bool = True)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `date` | `date` | `obrigatório` | Date represented by the point. |
| `predicted_cost` | `Decimal` | `obrigatório` | Non-negative central cost estimate. |
| `predicted_usage` | `Decimal \| None` | `None` | Optional non-negative usage estimate. |
| `lower_bound` | `Decimal \| None` | `None` | Lower confidence bound, when supplied by the model. |
| `upper_bound` | `Decimal \| None` | `None` | Upper confidence bound, when supplied by the model. |
| `confidence_level` | `float \| None` | `None` | Confidence expressed from 0 to 1, or ``None``. |
| `is_predicted` | `bool` | `True` | ``True`` for forecast data and ``False`` for actual data. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.forecast.ForecastPoint
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
