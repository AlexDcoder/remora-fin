---
title: DateRangeInput
---

# DateRangeInput

`remora_fin.schemas.common.DateRangeInput`

Flexible date range input — accepts explicit dates or day counts.

<div class="api-signature">

```python
class remora_fin.schemas.common.DateRangeInput(start: date | None = None, end: date | None = None, last_days: int | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `start` | `date \| None` | `None` | Data inicial inclusiva do período analisado. |
| `end` | `date \| None` | `None` | Data final do período; nas APIs de custo, é exclusiva. |
| `last_days` | `int \| None` | `None` | Valor usado por esta API no campo `last_days`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.common.DateRangeInput
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
