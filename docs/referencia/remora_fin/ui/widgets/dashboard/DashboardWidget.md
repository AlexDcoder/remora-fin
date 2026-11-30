---
title: DashboardWidget
---

# DashboardWidget

`remora_fin.ui.widgets.dashboard.DashboardWidget`

Consolidated dashboard showing key FinOps metrics.

<div class="api-signature">

```python
class remora_fin.ui.widgets.dashboard.DashboardWidget(total_cost: str = '$0.00', daily_avg: str = '$0.00', anomaly_count: int = 0, forecast_trend: str = '—', default_days: int = 30, estimated_savings: str = '$0.00/mo', id: str | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `total_cost` | `str` | `'$0.00'` | Valor usado por esta API no campo `total_cost`. Consulte as notas e os métodos abaixo. |
| `daily_avg` | `str` | `'$0.00'` | Valor usado por esta API no campo `daily_avg`. Consulte as notas e os métodos abaixo. |
| `anomaly_count` | `int` | `0` | Valor usado por esta API no campo `anomaly_count`. Consulte as notas e os métodos abaixo. |
| `forecast_trend` | `str` | `'—'` | Valor usado por esta API no campo `forecast_trend`. Consulte as notas e os métodos abaixo. |
| `default_days` | `int` | `30` | Valor usado por esta API no campo `default_days`. Consulte as notas e os métodos abaixo. |
| `estimated_savings` | `str` | `'$0.00/mo'` | Valor usado por esta API no campo `estimated_savings`. Consulte as notas e os métodos abaixo. |
| `id` | `str \| None` | `None` | Valor usado por esta API no campo `id`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.ui.widgets.dashboard.DashboardWidget
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
