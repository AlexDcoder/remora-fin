---
title: VarianceAnalysis
---

# VarianceAnalysis

`remora_fin.schemas.forecast.VarianceAnalysis`

Error metrics comparing a forecast with actual costs.

<div class="api-signature">

```python
class remora_fin.schemas.forecast.VarianceAnalysis(mean_absolute_error: Decimal = Decimal('0'), mean_absolute_percentage_error: float = 0.0, root_mean_square_error: Decimal = Decimal('0'), overestimated_periods: int = 0, underestimated_periods: int = 0, bias: float = 0.0)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `mean_absolute_error` | `Decimal` | `Decimal('0')` | Mean absolute monetary difference. |
| `mean_absolute_percentage_error` | `float` | `0.0` | Mean absolute percentage difference. |
| `root_mean_square_error` | `Decimal` | `Decimal('0')` | Root mean square monetary error. |
| `overestimated_periods` | `int` | `0` | Points where forecast exceeded actual cost. |
| `underestimated_periods` | `int` | `0` | Points where forecast was below actual cost. |
| `bias` | `float` | `0.0` | Signed average tendency; positive and negative meanings depend on the comparison convention used by the service. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.forecast.VarianceAnalysis
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
