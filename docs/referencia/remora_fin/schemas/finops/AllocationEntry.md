---
title: AllocationEntry
---

# AllocationEntry

`remora_fin.schemas.finops.AllocationEntry`

Cost assigned to a business owner or classification.

<div class="api-signature">

```python
class remora_fin.schemas.finops.AllocationEntry(key: str, cost: Decimal, percentage: Decimal, assigned: bool, source: str)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `key` | `str` | `obrigatório` | Valor usado por esta API no campo `key`. Consulte as notas e os métodos abaixo. |
| `cost` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `cost`. Consulte as notas e os métodos abaixo. |
| `percentage` | `Decimal` | `obrigatório` | Valor usado por esta API no campo `percentage`. Consulte as notas e os métodos abaixo. |
| `assigned` | `bool` | `obrigatório` | Valor usado por esta API no campo `assigned`. Consulte as notas e os métodos abaixo. |
| `source` | `str` | `obrigatório` | Valor usado por esta API no campo `source`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.finops.AllocationEntry
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
