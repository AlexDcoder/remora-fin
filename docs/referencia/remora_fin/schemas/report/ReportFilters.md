---
title: ReportFilters
---

# ReportFilters

`remora_fin.schemas.report.ReportFilters`

Filters to apply when generating reports.

<div class="api-signature">

```python
class remora_fin.schemas.report.ReportFilters(services: list[str] | None = None, accounts: list[str] | None = None, regions: list[str] | None = None, tags: dict[str, str] | None = None, min_cost: float | None = None, max_cost: float | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `services` | `list[str] \| None` | `None` | Serviços AWS selecionados. `None` representa todos os serviços suportados. |
| `accounts` | `list[str] \| None` | `None` | Valor usado por esta API no campo `accounts`. Consulte as notas e os métodos abaixo. |
| `regions` | `list[str] \| None` | `None` | Valor usado por esta API no campo `regions`. Consulte as notas e os métodos abaixo. |
| `tags` | `dict[str, str] \| None` | `None` | Valor usado por esta API no campo `tags`. Consulte as notas e os métodos abaixo. |
| `min_cost` | `float \| None` | `None` | Valor usado por esta API no campo `min_cost`. Consulte as notas e os métodos abaixo. |
| `max_cost` | `float \| None` | `None` | Valor usado por esta API no campo `max_cost`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.report.ReportFilters
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
