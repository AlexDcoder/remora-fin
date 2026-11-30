---
title: Budget
---

# Budget

`remora_fin.schemas.finops.Budget`

A monthly local spending target.

<div class="api-signature">

```python
class remora_fin.schemas.finops.Budget(id: str, scope: BudgetScope, target: str = '*', monthly_limit: Decimal, warning_percent: Decimal = Decimal('80'), currency: str = 'USD', enabled: bool = True)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `id` | `str` | `obrigatório` | Valor usado por esta API no campo `id`. Consulte as notas e os métodos abaixo. |
| `scope` | `BudgetScope` | `obrigatório` | Valor usado por esta API no campo `scope`. Consulte as notas e os métodos abaixo. |
| `target` | `str` | `'*'` | Valor usado por esta API no campo `target`. Consulte as notas e os métodos abaixo. |
| `monthly_limit` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `monthly_limit`. Consulte as notas e os métodos abaixo. |
| `warning_percent` | `Decimal` | `Decimal('80')` | Valor usado por esta API no campo `warning_percent`. Consulte as notas e os métodos abaixo. |
| `currency` | `str` | `'USD'` | Valor usado por esta API no campo `currency`. Consulte as notas e os métodos abaixo. |
| `enabled` | `bool` | `True` | Habilita ou desabilita o comportamento configurado. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.finops.Budget
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
