---
title: ReportConfig
---

# ReportConfig

`remora_fin.schemas.report.ReportConfig`

Configuration for report generation.

<div class="api-signature">

```python
class remora_fin.schemas.report.ReportConfig(format: ReportFormat = ReportFormat.PDF, include_charts: bool = True, chart_labels: bool = True, output_path: Path | None = None, filters: ReportFilters = factory: ReportFilters, currency: str = 'USD', group_by: str | None = None)
```

</div>

## Parâmetros

| Nome | Tipo | Padrão | Descrição |
|---|---|---|---|
| `format` | `ReportFormat` | `ReportFormat.PDF` | Valor usado por esta API no campo `format`. Consulte as notas e os métodos abaixo. |
| `include_charts` | `bool` | `True` | Valor usado por esta API no campo `include_charts`. Consulte as notas e os métodos abaixo. |
| `chart_labels` | `bool` | `True` | Valor usado por esta API no campo `chart_labels`. Consulte as notas e os métodos abaixo. |
| `output_path` | `Path \| None` | `None` | Valor usado por esta API no campo `output_path`. Consulte as notas e os métodos abaixo. |
| `filters` | `ReportFilters` | `factory: ReportFilters` | Valor usado por esta API no campo `filters`. Consulte as notas e os métodos abaixo. |
| `currency` | `str` | `'USD'` | Valor usado por esta API no campo `currency`. Consulte as notas e os métodos abaixo. |
| `group_by` | `str \| None` | `None` | Valor usado por esta API no campo `group_by`. Consulte as notas e os métodos abaixo. |

## Métodos, atributos e detalhes

::: remora_fin.schemas.report.ReportConfig
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_signature: true
      heading_level: 3
      filters:
        - "!^_"
