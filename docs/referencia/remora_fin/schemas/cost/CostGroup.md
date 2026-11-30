---
title: CostGroup
---

# CostGroup

`remora_fin.schemas.cost.CostGroup`

A group within a cost breakdown (e.g. by service or account).

<div class="api-signature">

```python
class remora_fin.schemas.cost.CostGroup(key: str, label: str | None = None, cost: Decimal, percentage: float, usage_quantity: Decimal = Decimal('0'))
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `key` | `str` | `obrigatório` | Valor usado por esta API no campo `key`. Consulte as notas e os métodos abaixo. |
| `label` | `str \| None` | `None` | Valor usado por esta API no campo `label`. Consulte as notas e os métodos abaixo. |
| `cost` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `cost`. Consulte as notas e os métodos abaixo. |
| `percentage` | `float` | `obrigatório` | Valor usado por esta API no campo `percentage`. Consulte as notas e os métodos abaixo. |
| `usage_quantity` | `Decimal` | `Decimal('0')` | Valor usado por esta API no campo `usage_quantity`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.cost.CostGroup
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
