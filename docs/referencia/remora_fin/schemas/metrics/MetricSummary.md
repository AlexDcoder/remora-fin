---
title: MetricSummary
---

# MetricSummary

`remora_fin.schemas.metrics.MetricSummary`

Summary statistics for a metric over a period.

<div class="api-signature">

```python
class remora_fin.schemas.metrics.MetricSummary(metric_name: str, resource_id: str, unit: str, min: float = 0.0, max: float = 0.0, average: float = 0.0, total: float = 0.0, p95: float = 0.0, data_points: list[ResourceMetric] = factory: list)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `metric_name` | `str` | `obrigatório` | Valor usado por esta API no campo `metric_name`. Consulte as notas e os métodos abaixo. |
| `resource_id` | `str` | `obrigatório` | Valor usado por esta API no campo `resource_id`. Consulte as notas e os métodos abaixo. |
| `unit` | `str` | `obrigatório` | Valor usado por esta API no campo `unit`. Consulte as notas e os métodos abaixo. |
| `min` | `float` | `0.0` | Valor usado por esta API no campo `min`. Consulte as notas e os métodos abaixo. |
| `max` | `float` | `0.0` | Valor usado por esta API no campo `max`. Consulte as notas e os métodos abaixo. |
| `average` | `float` | `0.0` | Valor usado por esta API no campo `average`. Consulte as notas e os métodos abaixo. |
| `total` | `float` | `0.0` | Valor usado por esta API no campo `total`. Consulte as notas e os métodos abaixo. |
| `p95` | `float` | `0.0` | Valor usado por esta API no campo `p95`. Consulte as notas e os métodos abaixo. |
| `data_points` | `list[ResourceMetric]` | `factory: list` | Valor usado por esta API no campo `data_points`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.metrics.MetricSummary
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
