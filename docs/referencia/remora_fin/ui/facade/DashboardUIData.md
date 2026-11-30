---
title: DashboardUIData
---

# DashboardUIData

`remora_fin.ui.facade.DashboardUIData`

UI-ready data for the dashboard.

<div class="api-signature">

```python
class remora_fin.ui.facade.DashboardUIData(total_cost: str, daily_avg: str, anomaly_count: int, inventory: str, status_title: str, status_subtitle: str, chart_data: list[tuple[str, float]], table_data: list[tuple[str, str, str]], recommendation_count: int = 0, estimated_savings: str = '$0.00/mo', recommendation_data: list[tuple[str, str, str, str]] = field(default_factory=list))
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `total_cost` | `str` | `obrigatório` | Valor usado por esta API no campo `total_cost`. Consulte as notas e os métodos abaixo. |
| `daily_avg` | `str` | `obrigatório` | Valor usado por esta API no campo `daily_avg`. Consulte as notas e os métodos abaixo. |
| `anomaly_count` | `int` | `obrigatório` | Valor usado por esta API no campo `anomaly_count`. Consulte as notas e os métodos abaixo. |
| `inventory` | `str` | `obrigatório` | Valor usado por esta API no campo `inventory`. Consulte as notas e os métodos abaixo. |
| `status_title` | `str` | `obrigatório` | Valor usado por esta API no campo `status_title`. Consulte as notas e os métodos abaixo. |
| `status_subtitle` | `str` | `obrigatório` | Valor usado por esta API no campo `status_subtitle`. Consulte as notas e os métodos abaixo. |
| `chart_data` | `list[tuple[str, float]]` | `obrigatório` | Valor usado por esta API no campo `chart_data`. Consulte as notas e os métodos abaixo. |
| `table_data` | `list[tuple[str, str, str]]` | `obrigatório` | Valor usado por esta API no campo `table_data`. Consulte as notas e os métodos abaixo. |
| `recommendation_count` | `int` | `0` | Valor usado por esta API no campo `recommendation_count`. Consulte as notas e os métodos abaixo. |
| `estimated_savings` | `str` | `'$0.00/mo'` | Valor usado por esta API no campo `estimated_savings`. Consulte as notas e os métodos abaixo. |
| `recommendation_data` | `list[tuple[str, str, str, str]]` | `field(default_factory=list)` | Valor usado por esta API no campo `recommendation_data`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.ui.facade.DashboardUIData
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
