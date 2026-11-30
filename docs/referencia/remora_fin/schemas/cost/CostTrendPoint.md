---
title: CostTrendPoint
---

# CostTrendPoint

`remora_fin.schemas.cost.CostTrendPoint`

A single point in a cost trend time series.

<div class="api-signature">

```python
class remora_fin.schemas.cost.CostTrendPoint(date: date, cost: Decimal, usage: Decimal = Decimal('0'))
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `date` | `date` | `obrigatório` | Valor usado por esta API no campo `date`. Consulte as notas e os métodos abaixo. |
| `cost` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `cost`. Consulte as notas e os métodos abaixo. |
| `usage` | `Decimal` | `Decimal('0')` | Valor usado por esta API no campo `usage`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.cost.CostTrendPoint
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
