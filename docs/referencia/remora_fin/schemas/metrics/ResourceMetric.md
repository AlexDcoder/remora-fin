---
title: ResourceMetric
---

# ResourceMetric

`remora_fin.schemas.metrics.ResourceMetric`

A single metric data point.

<div class="api-signature">

```python
class remora_fin.schemas.metrics.ResourceMetric(timestamp: datetime, value: float, unit: str = 'Percent')
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `timestamp` | `datetime` | `obrigatório` | Valor usado por esta API no campo `timestamp`. Consulte as notas e os métodos abaixo. |
| `value` | `float` | `obrigatório` | Valor usado por esta API no campo `value`. Consulte as notas e os métodos abaixo. |
| `unit` | `str` | `'Percent'` | Valor usado por esta API no campo `unit`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.metrics.ResourceMetric
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
