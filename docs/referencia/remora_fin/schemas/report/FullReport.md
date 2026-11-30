---
title: FullReport
---

# FullReport

`remora_fin.schemas.report.FullReport`

A comprehensive report containing all analysis types.

<div class="api-signature">

```python
class remora_fin.schemas.report.FullReport(cost_breakdown: CostBreakdown | None = None, cost_trend: CostTrend | None = None, anomalies: AnomalyReport | None = None, forecast: ForecastResult | None = None, infrastructure_summary: dict[str, int] | None = None, governance: dict[str, Any] | None = None, unit_economics: dict[str, Any] | None = None, pricing_summary: dict[str, Any] | None = None, recommendations: RecommendationSummary | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `cost_breakdown` | `CostBreakdown \| None` | `None` | Valor usado por esta API no campo `cost_breakdown`. Consulte as notas e os métodos abaixo. |
| `cost_trend` | `CostTrend \| None` | `None` | Valor usado por esta API no campo `cost_trend`. Consulte as notas e os métodos abaixo. |
| `anomalies` | `AnomalyReport \| None` | `None` | Valor usado por esta API no campo `anomalies`. Consulte as notas e os métodos abaixo. |
| `forecast` | `ForecastResult \| None` | `None` | Valor usado por esta API no campo `forecast`. Consulte as notas e os métodos abaixo. |
| `infrastructure_summary` | `dict[str, int] \| None` | `None` | Valor usado por esta API no campo `infrastructure_summary`. Consulte as notas e os métodos abaixo. |
| `governance` | `dict[str, Any] \| None` | `None` | Valor usado por esta API no campo `governance`. Consulte as notas e os métodos abaixo. |
| `unit_economics` | `dict[str, Any] \| None` | `None` | Valor usado por esta API no campo `unit_economics`. Consulte as notas e os métodos abaixo. |
| `pricing_summary` | `dict[str, Any] \| None` | `None` | Valor usado por esta API no campo `pricing_summary`. Consulte as notas e os métodos abaixo. |
| `recommendations` | `RecommendationSummary \| None` | `None` | Valor usado por esta API no campo `recommendations`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.report.FullReport
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
