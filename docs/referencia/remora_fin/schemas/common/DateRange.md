---
title: DateRange
---

# DateRange

`remora_fin.schemas.common.DateRange`

A time period with start and end dates.

<div class="api-signature">

```python
class remora_fin.schemas.common.DateRange(start: date, end: date)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `start` | `date` | `obrigatório` | Data inicial inclusiva do período analisado. |
| `end` | `date` | `obrigatório` | Data final do período; nas APIs de custo, é exclusiva. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.common.DateRange
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
