---
title: ForecastComparison
---

# ForecastComparison

`remora_fin.schemas.forecast.ForecastComparison`

Forecast and actual aggregate joined with error metrics.

<div class="api-signature">

```python
class remora_fin.schemas.forecast.ForecastComparison(forecast: ForecastResult, actuals_total: Decimal = Decimal('0'), variance_analysis: VarianceAnalysis)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `forecast` | `ForecastResult` | `obrigatório` | Original forecast result being evaluated. |
| `actuals_total` | `Decimal` | `Decimal('0')` | Non-negative realized cost over the comparison window. |
| `variance_analysis` | `VarianceAnalysis` | `obrigatório` | Detailed error and bias metrics. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.forecast.ForecastComparison
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
