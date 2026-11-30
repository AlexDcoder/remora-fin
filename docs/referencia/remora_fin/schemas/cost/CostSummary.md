---
title: CostSummary
---

# CostSummary

`remora_fin.schemas.cost.CostSummary`

Aggregated cost summary.

<div class="api-signature">

```python
class remora_fin.schemas.cost.CostSummary(total_cost: Decimal, daily_average: Decimal, max_daily_cost: Decimal, min_daily_cost: Decimal, top_service: str, top_account: str | None = None, num_services: int, num_accounts: int)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `total_cost` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `total_cost`. Consulte as notas e os métodos abaixo. |
| `daily_average` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `daily_average`. Consulte as notas e os métodos abaixo. |
| `max_daily_cost` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `max_daily_cost`. Consulte as notas e os métodos abaixo. |
| `min_daily_cost` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `min_daily_cost`. Consulte as notas e os métodos abaixo. |
| `top_service` | `str` | `obrigatório` | Valor usado por esta API no campo `top_service`. Consulte as notas e os métodos abaixo. |
| `top_account` | `str \| None` | `None` | Valor usado por esta API no campo `top_account`. Consulte as notas e os métodos abaixo. |
| `num_services` | `int` | `obrigatório` | Valor usado por esta API no campo `num_services`. Consulte as notas e os métodos abaixo. |
| `num_accounts` | `int` | `obrigatório` | Valor usado por esta API no campo `num_accounts`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.cost.CostSummary
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
