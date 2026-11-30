---
title: CostTrend
---

# CostTrend

`remora_fin.schemas.cost.CostTrend`

Time series cost trend.

<div class="api-signature">

```python
class remora_fin.schemas.cost.CostTrend(period: DateRange, granularity: str, metric: str, points: list[CostTrendPoint])
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `period` | `DateRange` | `obrigatório` | Valor usado por esta API no campo `period`. Consulte as notas e os métodos abaixo. |
| `granularity` | `str` | `obrigatório` | Granularidade temporal da série, normalmente `DAILY` ou `MONTHLY`. |
| `metric` | `str` | `obrigatório` | Métrica usada na consulta ou no cálculo. |
| `points` | `list[CostTrendPoint]` | `obrigatório` | Valor usado por esta API no campo `points`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.cost.CostTrend
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
