---
title: CostBreakdown
---

# CostBreakdown

`remora_fin.schemas.cost.CostBreakdown`

Full cost breakdown with period and granularity.

<div class="api-signature">

```python
class remora_fin.schemas.cost.CostBreakdown(period: DateRange, granularity: str, metric: str = 'UnblendedCost', entries: list[CostEntry] = factory: list, groups: list[CostGroup] = factory: list, summary: CostSummary | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `period` | `DateRange` | `obrigatório` | Valor usado por esta API no campo `period`. Consulte as notas e os métodos abaixo. |
| `granularity` | `str` | `obrigatório` | Granularidade temporal da série, normalmente `DAILY` ou `MONTHLY`. |
| `metric` | `str` | `'UnblendedCost'` | Métrica usada na consulta ou no cálculo. |
| `entries` | `list[CostEntry]` | `factory: list` | Valor usado por esta API no campo `entries`. Consulte as notas e os métodos abaixo. |
| `groups` | `list[CostGroup]` | `factory: list` | Valor usado por esta API no campo `groups`. Consulte as notas e os métodos abaixo. |
| `summary` | `CostSummary \| None` | `None` | Valor usado por esta API no campo `summary`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.cost.CostBreakdown
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
