---
title: BudgetCheck
---

# BudgetCheck

`remora_fin.schemas.finops.BudgetCheck`

Evaluated state of a budget for a calendar month.

<div class="api-signature">

```python
class remora_fin.schemas.finops.BudgetCheck(budget: Budget, period: str, actual: Decimal, forecast: Decimal | None = None, status: BudgetStatus)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `budget` | `Budget` | `obrigatório` | Valor usado por esta API no campo `budget`. Consulte as notas e os métodos abaixo. |
| `period` | `str` | `obrigatório` | Valor usado por esta API no campo `period`. Consulte as notas e os métodos abaixo. |
| `actual` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `actual`. Consulte as notas e os métodos abaixo. |
| `forecast` | `Decimal \| None` | `None` | Valor usado por esta API no campo `forecast`. Consulte as notas e os métodos abaixo. |
| `status` | `BudgetStatus` | `obrigatório` | Valor usado por esta API no campo `status`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.finops.BudgetCheck
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
