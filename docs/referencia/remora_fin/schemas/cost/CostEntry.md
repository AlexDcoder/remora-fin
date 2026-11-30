---
title: CostEntry
---

# CostEntry

`remora_fin.schemas.cost.CostEntry`

A single cost entry from Cost Explorer.

<div class="api-signature">

```python
class remora_fin.schemas.cost.CostEntry(date: date, service: str, account: str, region: str | None = None, usage_type: str | None = None, resource_id: str | None = None, unblended_cost: Decimal = Decimal('0'), blended_cost: Decimal = Decimal('0'), amortized_cost: Decimal = Decimal('0'), usage_quantity: Decimal = Decimal('0'), currency: str = 'USD')
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `date` | `date` | `obrigatório` | Valor usado por esta API no campo `date`. Consulte as notas e os métodos abaixo. |
| `service` | `str` | `obrigatório` | Valor usado por esta API no campo `service`. Consulte as notas e os métodos abaixo. |
| `account` | `str` | `obrigatório` | Valor usado por esta API no campo `account`. Consulte as notas e os métodos abaixo. |
| `region` | `str \| None` | `None` | Região AWS usada como filtro. `None` não adiciona filtro regional. |
| `usage_type` | `str \| None` | `None` | Valor usado por esta API no campo `usage_type`. Consulte as notas e os métodos abaixo. |
| `resource_id` | `str \| None` | `None` | Valor usado por esta API no campo `resource_id`. Consulte as notas e os métodos abaixo. |
| `unblended_cost` | `Decimal` | `Decimal('0')` | Valor usado por esta API no campo `unblended_cost`. Consulte as notas e os métodos abaixo. |
| `blended_cost` | `Decimal` | `Decimal('0')` | Valor usado por esta API no campo `blended_cost`. Consulte as notas e os métodos abaixo. |
| `amortized_cost` | `Decimal` | `Decimal('0')` | Valor usado por esta API no campo `amortized_cost`. Consulte as notas e os métodos abaixo. |
| `usage_quantity` | `Decimal` | `Decimal('0')` | Valor usado por esta API no campo `usage_quantity`. Consulte as notas e os métodos abaixo. |
| `currency` | `str` | `'USD'` | Valor usado por esta API no campo `currency`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.cost.CostEntry
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
